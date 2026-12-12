"""Messaggi — mail scritte a un contatto dalla piattaforma, risposte pronte («frammenti») e coda delle cose da fare a mano
(telefonate, messaggi WhatsApp). Solo per il team.

Scelte fatte qui:
- la posta parte con la casella collegata in «Integrazioni» (moduli.integrazioni.manda_posta): solo testo, mai HTML;
- la posta in arrivo non si legge: le risposte arrivano nella casella della sede;
- chi si è disiscritto dalle mail (moduli.campagne.disiscritto) non riceve nemmeno queste: la mail non parte e resta in
  cronologia come «non inviata» con il motivo; restano la telefonata e WhatsApp;
- i segnaposto si riempiono al momento dell'invio: {{contatto.nome}}, {{contatto.cognome}} e, se quei moduli ci sono, i campi
  personalizzati (moduli.campi.sostituisci) e i link tracciati (moduli.link.sostituisci). Se nel testo resta un segnaposto
  che nessuno conosce, la mail non parte: meglio un errore che «Gentile {{contatto.nome}}» nella posta di una persona;
- per WhatsApp la piattaforma non manda niente: prepara soltanto il link https://wa.me/… che apre WhatsApp con il testo pronto;
- le mail mandate da un'automazione scrivono l'evento messaggio_inviato in cronologia ma non fanno ripartire altre automazioni
  (niente catene di mail).
"""
import re
from datetime import date, timedelta
from urllib.parse import quote

from flask import Blueprint, g, jsonify, request

import nucleo
from nucleo import schema, db, righe, una, ora, oggi, testo, errore, solo_team, evento, innesco, azione

bp = Blueprint("messaggi", __name__)
schema("""
create table if not exists messaggi_posta(id integer primary key, contatto_id int not null, a text not null default '', oggetto text not null,
  testo text not null, esito text not null, motivo text not null default '', quando text not null, chi_id int, chi text not null default '',
  origine text not null default 'mano', frammento_id int);
create index if not exists messaggi_posta_contatto on messaggi_posta(contatto_id, id);
create table if not exists messaggi_stelle(contatto_id integer primary key, quando text not null);
create table if not exists messaggi_cartelle(id integer primary key, nome text not null);
create table if not exists messaggi_frammenti(id integer primary key, nome text not null, testo text not null, cartella_id int,
  creato text not null, aggiornato text not null);
create table if not exists messaggi_azioni(id integer primary key, contatto_id int not null, tipo text not null, testo text not null default '',
  assegnato_id int, stato text not null default 'da fare', entro text, creata text not null, creata_da text not null default '',
  chiusa text, chiusa_da text, nota text not null default '', origine text not null default 'mano');
create index if not exists messaggi_azioni_contatto on messaggi_azioni(contatto_id, stato);
""")
innesco("messaggio_inviato", "Una mail è stata mandata a un contatto da «Messaggi»", ["origine"])

EMAIL = re.compile(r"[^@\s<>,;]+@[^@\s<>,;]+\.[A-Za-z]{2,}")
SEGNAPOSTO = re.compile(r"\{\{[^{}\n]{0,80}\}\}")
TIPI = {"telefonata": "Telefonata", "whatsapp": "Messaggio WhatsApp"}
STATI = {"da fare": "Da fare", "fatta": "Fatta", "annullata": "Annullata"}
OGGETTO_MAX, TESTO_MAX = 200, 8000


# ---------------------------------------------------------------- attrezzi

def _pulito(t, n):
    """Testo su più righe: a capo uniformi, niente caratteri di controllo, niente righe vuote in fila oltre due."""
    t = str(t or "").replace("\r\n", "\n").replace("\r", "\n")
    t = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", t)
    return re.sub(r"\n{4,}", "\n\n\n", t).strip()[:n]


def _contatto(cid):
    return una("select id, nome, cognome, email, telefono, stato from contatti where id=?", (cid,)) if cid else None


def _nome(c):
    return " ".join(x for x in (c.get("nome"), c.get("cognome")) if x) or c.get("email") or f"Contatto {c['id']}"


def _disiscritto(email):
    """Come fa l'azione «Manda una mail al contatto» di Integrazioni: se il modulo Campagne non c'è, nessuno è disiscritto."""
    try:
        from moduli.campagne import disiscritto
    except ImportError:
        return False
    return bool(email) and bool(disiscritto(email))


def _posta_pronta():
    """True/False se si capisce, None se il modulo Integrazioni non lo dice."""
    try:
        from moduli import integrazioni as I
        return bool(I._val("posta", "host") and I._val("posta", "mittente"))
    except Exception:
        return None


def numero_whatsapp(telefono):
    """Dal telefono scritto in scheda al numero per wa.me: solo cifre, con il prefisso 39 se manca. '' se non è un numero usabile."""
    t = str(telefono or "").strip()
    cifre = re.sub(r"\D", "", t)
    if t.startswith("+"):
        n = cifre
    elif cifre.startswith("00"):
        n = cifre[2:]
    elif cifre.startswith("39") and len(cifre) >= 11:
        n = cifre
    else:
        n = "39" + cifre if cifre else ""
    return n if 9 <= len(n) <= 15 else ""


def link_whatsapp(telefono, testo_=""):
    n = numero_whatsapp(telefono)
    if not n:
        return ""
    return f"https://wa.me/{n}" + (f"?text={quote(testo_, safe='')}" if testo_ else "")


def riempi(t, c):
    """Mette i dati del contatto al posto dei segnaposto. -> (testo, [segnaposto rimasti che nessuno conosce])"""
    t = str(t or "")
    t = re.sub(r"\{\{\s*contatto\.nome\s*\}\}", lambda _m: c.get("nome") or "", t)
    t = re.sub(r"\{\{\s*contatto\.cognome\s*\}\}", lambda _m: c.get("cognome") or "", t)
    for modulo in ("campi", "link"):       # moduli che possono non esserci: si provano al momento, senza pretenderli
        try:
            f = getattr(__import__("moduli." + modulo, fromlist=["sostituisci"]), "sostituisci")
        except (ImportError, AttributeError):
            continue
        try:
            nuovo = f(t, c["id"])
            if isinstance(nuovo, str):
                t = nuovo
        except Exception:
            pass
    return t, sorted(set(SEGNAPOSTO.findall(t)))


def _segnaposto_noti():
    out = [dict(codice="{{contatto.nome}}", etichetta="Nome"), dict(codice="{{contatto.cognome}}", etichetta="Cognome")]
    try:
        for l in righe("select codice, nome from link_link where attivo=1 order by id desc limit 30"):
            out.append(dict(codice="{{link." + l["codice"] + "}}", etichetta="Link: " + l["nome"]))
    except Exception:      # il modulo dei link non c'è: nessun segnaposto in più
        pass
    return out


def _spedisci(a, oggetto, corpo):
    """La sola porta verso la posta. -> '' se è partita, altrimenti la frase che dice perché no."""
    try:
        from moduli import integrazioni as I
    except ImportError:
        return "Il modulo «Integrazioni» non c'è: senza quello la posta non parte."
    try:
        I.manda_posta(a, oggetto, corpo)
        return ""
    except I.Errore as e:
        return str(e)[:300]
    except Exception as e:      # mai il dettaglio tecnico (potrebbe contenere dati del server di posta)
        return f"La mail non è partita per un errore imprevisto ({type(e).__name__}). Riprova; se continua, controlla «Integrazioni»."


def _scrivi_posta(c, a, oggetto, corpo, esito, motivo, origine, frammento_id=None):
    u = g.get("utente") or {}
    cur = db().execute("insert into messaggi_posta(contatto_id, a, oggetto, testo, esito, motivo, quando, chi_id, chi, origine, frammento_id) "
                       "values(?,?,?,?,?,?,?,?,?,?,?)", (c["id"], a, oggetto, corpo, esito, motivo, ora(), u.get("id"),
                                                         u.get("nome") or "automazione", origine, frammento_id))
    db().commit()
    return cur.lastrowid


def manda(contatto_id, oggetto, corpo, origine="mano", frammento_id=None):
    """Manda una mail di solo testo al contatto e la scrive in cronologia. -> dict(ok, esito, motivo, id).
    Non parte (e resta scritto perché) se: manca la mail, la persona è disiscritta, resta un segnaposto sconosciuto, la posta dà errore."""
    c = _contatto(contatto_id)
    if not c:
        return dict(ok=False, esito="non inviata", motivo="Questo contatto non c'è più.", id=None)
    oggetto_, s1 = riempi(" ".join(str(oggetto or "").split())[:OGGETTO_MAX], c)
    corpo_, s2 = riempi(_pulito(corpo, TESTO_MAX), c)
    oggetto_ = " ".join(oggetto_.split())[:OGGETTO_MAX]
    a = (c["email"] or "").strip()
    motivo = ""
    if not oggetto_ or not corpo_.strip():
        return dict(ok=False, esito="non inviata", motivo="Servono sia l'oggetto sia il testo della mail.", id=None)
    if s1 or s2:
        return dict(ok=False, esito="non inviata", id=None,
                    motivo="Nel testo c'è un segnaposto che non conosco: " + ", ".join(sorted(set(s1 + s2))[:5]) + ". Correggilo o toglilo.")
    if not EMAIL.fullmatch(a):
        motivo = "Il contatto non ha una mail valida: aggiungila nella sua scheda."
    elif _disiscritto(a):
        motivo = "La persona si è disiscritta dalle mail: non le si scrive più per posta. Puoi telefonarle o scriverle su WhatsApp."
    else:
        motivo = _spedisci(a, oggetto_, corpo_)
    esito = "non inviata" if motivo else "inviata"
    mid = _scrivi_posta(c, a, oggetto_, corpo_, esito, motivo, origine, frammento_id)
    if not motivo:
        if origine == "automazione":       # si scrive in cronologia, ma una mail automatica non ne fa partire altre
            prima = g.get("_in_automazione", 0)
            g._in_automazione = max(prima, 3)
            try:
                evento("messaggio_inviato", c["id"], oggetto=oggetto_, origine=origine)
            finally:
                g._in_automazione = prima
        else:
            evento("messaggio_inviato", c["id"], oggetto=oggetto_, origine=origine)
    return dict(ok=not motivo, esito=esito, motivo=motivo, id=mid)


def _team():
    return righe("select id, nome from utenti where ruolo in ('admin','team') and attivo=1 order by nome")


def _assegnato(v):
    return int(v) if str(v or "").isdigit() and una("select 1 from utenti where id=? and ruolo in ('admin','team') and attivo=1", (int(v),)) else None


def _data(v):
    try:
        return date.fromisoformat(str(v or "")[:10]).isoformat()
    except ValueError:
        return None


def crea_azione(contatto_id, tipo, testo_="", assegnato_id=None, entro=None, origine="mano"):
    """Mette in coda una cosa da fare a mano per un contatto. -> id"""
    u = g.get("utente") or {}
    cur = db().execute("insert into messaggi_azioni(contatto_id, tipo, testo, assegnato_id, entro, creata, creata_da, origine) values(?,?,?,?,?,?,?,?)",
                       (contatto_id, tipo, _pulito(testo_, 1500), assegnato_id, entro, ora(), u.get("nome") or "automazione", origine))
    db().commit()
    return cur.lastrowid


def _azioni(dove="", par=()):
    aa = righe("select a.*, c.nome cnome, c.cognome ccognome, c.email cemail, c.telefono ctelefono, u.nome assegnato from messaggi_azioni a "
               "join contatti c on c.id=a.contatto_id left join utenti u on u.id=a.assegnato_id " + dove +
               " order by a.stato<>'da fare', coalesce(a.entro,'9999'), a.id desc limit 300", par)
    for a in aa:
        c = dict(id=a["contatto_id"], nome=a.pop("cnome"), cognome=a.pop("ccognome"), email=a.pop("cemail"))
        tel = a.pop("ctelefono") or ""
        a.update(contatto=_nome(c), telefono=tel, tipo_nome=TIPI.get(a["tipo"], a["tipo"]),
                 in_ritardo=bool(a["stato"] == "da fare" and a["entro"] and a["entro"] < oggi()))
        a["testo_pronto"] = riempi(a["testo"], c)[0]      # con i dati della persona, com'è da dire o da mandare
        if a["tipo"] == "whatsapp":
            a["wa"] = link_whatsapp(tel, a["testo_pronto"])
    return aa


def _aperte():
    return una("select count(*) n from messaggi_azioni where stato='da fare'")["n"]


# ---------------------------------------------------------------- conversazioni

def _conversazioni(scheda, q):
    """Una riga per contatto con cui c'è stato qualcosa: mail scritte o cose da fare a mano."""
    dove, par = ["1=1"], []
    for p in testo({"q": q}, "q", 60).split()[:4]:
        p = "%" + p.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        dove.append("(c.nome like ? escape '\\' or c.cognome like ? escape '\\' or c.email like ? escape '\\')")
        par += [p, p, p]
    if scheda == "recenti":
        dove.append("x.ultimo>=?")
        par.append((date.today() - timedelta(days=7)).isoformat())
    elif scheda == "stella":
        dove.append("s.contatto_id is not null")
    elif scheda == "dafare":
        dove.append("x.aperte>0")
    cc = righe(f"""
        select c.id, c.nome, c.cognome, c.email, c.telefono, x.ultimo, x.mail, x.aperte, s.contatto_id is not null stella
        from (select contatto_id, max(quando) ultimo, sum(mail) mail, sum(aperta) aperte from (
                select contatto_id, quando, 1 mail, 0 aperta from messaggi_posta
                union all select contatto_id, creata, 0, stato='da fare' from messaggi_azioni
                union all select contatto_id, quando, 0, 0 from messaggi_stelle) group by contatto_id) x
        join contatti c on c.id=x.contatto_id left join messaggi_stelle s on s.contatto_id=c.id
        where {' and '.join(dove)} order by x.ultimo desc limit 200""", par)
    for c in cc:
        u = una("select oggetto, esito, quando from messaggi_posta where contatto_id=? order by id desc limit 1", (c["id"],))
        c.update(nome_intero=_nome(c), ultima=u, stella=bool(c["stella"]), aperte=c["aperte"] or 0, mail=c["mail"] or 0)
    return cc


@bp.route("/api/messaggi")
@solo_team
def api_elenco():
    scheda = request.args.get("scheda") if request.args.get("scheda") in ("recenti", "stella", "dafare") else "tutte"
    return jsonify(conversazioni=_conversazioni(scheda, request.args.get("q", "")), scheda=scheda, posta=_posta_pronta(), aperte=_aperte())


@bp.route("/api/messaggi/conto")
@solo_team
def api_conto():
    return jsonify(conto=_aperte())


@bp.route("/api/messaggi/contatti")
@solo_team
def api_contatti():
    """Ricerca veloce di un contatto a cui scrivere."""
    parole = testo(request.args, "q", 60).split()[:4]
    if not parole:
        return jsonify(contatti=[])
    dove, par = [], []
    for p in parole:
        p = "%" + p.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        dove.append("(nome like ? escape '\\' or cognome like ? escape '\\' or email like ? escape '\\' or telefono like ? escape '\\')")
        par += [p, p, p, p]
    cc = righe(f"select id, nome, cognome, email, telefono from contatti where {' and '.join(dove)} order by cognome, nome limit 8", par)
    return jsonify(contatti=[dict(id=c["id"], nome=_nome(c), email=c["email"] or "", telefono=c["telefono"] or "") for c in cc])


def _scheda(c):
    a = (c["email"] or "").strip()
    return dict(contatto=dict(id=c["id"], nome=c["nome"], cognome=c["cognome"], nome_intero=_nome(c), email=a, telefono=c["telefono"] or "",
                              mail_valida=bool(EMAIL.fullmatch(a)), disiscritto=_disiscritto(a), wa=link_whatsapp(c["telefono"]),
                              stella=bool(una("select 1 from messaggi_stelle where contatto_id=?", (c["id"],)))),
                posta=righe("select id, a, oggetto, testo, esito, motivo, quando, chi, origine from messaggi_posta where contatto_id=? order by id desc limit 200", (c["id"],)),
                azioni=_azioni("where a.contatto_id=?", (c["id"],)), squadra=_team(), posta_pronta=_posta_pronta(),
                frammenti=_frammenti(), segnaposto=_segnaposto_noti(), tipi=TIPI, io=g.utente["id"])


@bp.route("/api/messaggi/contatto/<int:cid>")
@solo_team
def api_contatto(cid):
    c = _contatto(cid)
    if not c:
        return errore("Questo contatto non c'è più: torna all'elenco.", 404)
    return jsonify(**_scheda(c))


@bp.route("/api/messaggi/contatto/<int:cid>/stella", methods=["POST"])
@solo_team
def api_stella(cid):
    if not _contatto(cid):
        return errore("Questo contatto non c'è più: torna all'elenco.", 404)
    if (request.get_json(silent=True) or {}).get("stella"):
        db().execute("insert or ignore into messaggi_stelle values(?,?)", (cid, ora()))
    else:
        db().execute("delete from messaggi_stelle where contatto_id=?", (cid,))
    db().commit()
    return jsonify(ok=True, stella=bool(una("select 1 from messaggi_stelle where contatto_id=?", (cid,))))


@bp.route("/api/messaggi/anteprima", methods=["POST"])
@solo_team
def api_anteprima():
    """Come arriverà la mail a questa persona, con i segnaposto riempiti. Non manda niente."""
    j = request.get_json(silent=True) or {}
    c = _contatto(j.get("contatto_id") if str(j.get("contatto_id") or "").isdigit() else None)
    if not c:
        return errore("Scegli prima a chi scrivere.", 404)
    oggetto, s1 = riempi(" ".join(str(j.get("oggetto") or "").split())[:OGGETTO_MAX], c)
    corpo, s2 = riempi(_pulito(j.get("testo"), TESTO_MAX), c)
    return jsonify(oggetto=oggetto, testo=corpo, sconosciuti=sorted(set(s1 + s2)))


@bp.route("/api/messaggi/invia", methods=["POST"])
@solo_team
def api_invia():
    j = request.get_json(silent=True) or {}
    cid = j.get("contatto_id")
    c = _contatto(cid if str(cid or "").isdigit() else None)
    if not c:
        return errore("Scegli a chi scrivere: questo contatto non c'è.", 404)
    if not " ".join(str(j.get("oggetto") or "").split()):
        return errore("Scrivi l'oggetto della mail.")
    if not _pulito(j.get("testo"), TESTO_MAX):
        return errore("Scrivi il testo della mail.")
    if len(str(j.get("testo") or "")) > TESTO_MAX:
        return errore(f"Il testo è troppo lungo: al massimo {TESTO_MAX} caratteri.")
    r = manda(c["id"], j.get("oggetto"), j.get("testo"), "mano")
    if r["id"] is None:               # non è nemmeno finita in cronologia: c'è da correggere il testo
        return errore(r["motivo"])
    if not r["ok"]:
        return jsonify(errore="Mail non inviata. " + r["motivo"], esito=r["esito"], **_scheda(c)), 409
    return jsonify(ok=True, esito=r["esito"], **_scheda(c))


# ---------------------------------------------------------------- frammenti

def _frammenti():
    return dict(cartelle=righe("select id, nome from messaggi_cartelle order by nome collate nocase"),
                frammenti=righe("select id, nome, testo, cartella_id, aggiornato from messaggi_frammenti order by nome collate nocase"))


def _cartella(v):
    return int(v) if str(v or "").isdigit() and una("select 1 from messaggi_cartelle where id=?", (int(v),)) else None


@bp.route("/api/messaggi/frammenti")
@solo_team
def api_frammenti():
    return jsonify(segnaposto=_segnaposto_noti(), **_frammenti())


def _leggi_frammento(j):
    nome, corpo = testo(j, "nome", 80), _pulito(j.get("testo"), 4000)
    if len(nome) < 2:
        return None, "Dai un nome al frammento: serve a ritrovarlo mentre scrivi."
    if not corpo:
        return None, "Scrivi il testo del frammento."
    return dict(nome=nome, testo=corpo, cartella_id=_cartella(j.get("cartella_id"))), None


@bp.route("/api/messaggi/frammenti", methods=["POST"])
@solo_team
def api_frammento_crea():
    v, err = _leggi_frammento(request.get_json(silent=True) or {})
    if err:
        return errore(err)
    cur = db().execute("insert into messaggi_frammenti(nome, testo, cartella_id, creato, aggiornato) values(?,?,?,?,?)",
                       (v["nome"], v["testo"], v["cartella_id"], ora(), ora()))
    db().commit()
    return jsonify(ok=True, id=cur.lastrowid, **_frammenti())


@bp.route("/api/messaggi/frammenti/<int:fid>", methods=["POST"])
@solo_team
def api_frammento_modifica(fid):
    if not una("select 1 from messaggi_frammenti where id=?", (fid,)):
        return errore("Questo frammento non c'è più: aggiorna la pagina.", 404)
    v, err = _leggi_frammento(request.get_json(silent=True) or {})
    if err:
        return errore(err)
    db().execute("update messaggi_frammenti set nome=?, testo=?, cartella_id=?, aggiornato=? where id=?", (v["nome"], v["testo"], v["cartella_id"], ora(), fid))
    db().commit()
    return jsonify(ok=True, id=fid, **_frammenti())


@bp.route("/api/messaggi/frammenti/<int:fid>", methods=["DELETE"])
@solo_team
def api_frammento_elimina(fid):
    if not db().execute("delete from messaggi_frammenti where id=?", (fid,)).rowcount:
        return errore("Questo frammento non c'è più: aggiorna la pagina.", 404)
    db().commit()
    return jsonify(ok=True, **_frammenti())


@bp.route("/api/messaggi/cartelle", methods=["POST"])
@solo_team
def api_cartella_crea():
    nome = testo(request.get_json(silent=True) or {}, "nome", 60)
    if len(nome) < 2:
        return errore("Scrivi il nome della cartella.")
    if una("select 1 from messaggi_cartelle where lower(nome)=lower(?)", (nome,)):
        return errore("Una cartella con questo nome c'è già.", 409)
    cur = db().execute("insert into messaggi_cartelle(nome) values(?)", (nome,))
    db().commit()
    return jsonify(ok=True, id=cur.lastrowid, **_frammenti())


@bp.route("/api/messaggi/cartelle/<int:cid>", methods=["DELETE"])
@solo_team
def api_cartella_elimina(cid):
    """Toglie la cartella; i frammenti che conteneva restano, senza cartella."""
    d = db()
    if not d.execute("delete from messaggi_cartelle where id=?", (cid,)).rowcount:
        return errore("Questa cartella non c'è più: aggiorna la pagina.", 404)
    d.execute("update messaggi_frammenti set cartella_id=null where cartella_id=?", (cid,))
    d.commit()
    return jsonify(ok=True, **_frammenti())


# ---------------------------------------------------------------- azioni manuali

@bp.route("/api/messaggi/azioni")
@solo_team
def api_azioni():
    a = request.args
    dove, par = [], []
    if a.get("stato") in STATI:
        dove.append("a.stato=?")
        par.append(a.get("stato"))
    if a.get("mie"):
        dove.append("a.assegnato_id=?")
        par.append(g.utente["id"])
    return jsonify(azioni=_azioni(("where " + " and ".join(dove)) if dove else "", par), squadra=_team(), tipi=TIPI, aperte=_aperte(), io=g.utente["id"])


@bp.route("/api/messaggi/azioni", methods=["POST"])
@solo_team
def api_azione_crea():
    j = request.get_json(silent=True) or {}
    c = _contatto(j.get("contatto_id") if str(j.get("contatto_id") or "").isdigit() else None)
    if not c:
        return errore("Scegli per quale contatto è la cosa da fare.", 404)
    if j.get("tipo") not in TIPI:
        return errore("Scegli se è una telefonata o un messaggio WhatsApp.")
    if j.get("entro") and not _data(j.get("entro")):
        return errore("La data «entro il» non è valida.")
    if j.get("tipo") == "whatsapp" and not _pulito(j.get("testo"), 1500):
        return errore("Scrivi il testo del messaggio WhatsApp da mandare.")
    aid = crea_azione(c["id"], j["tipo"], j.get("testo"), _assegnato(j.get("assegnato_id")), _data(j.get("entro")))
    return jsonify(ok=True, id=aid, aperte=_aperte(), azioni=_azioni("where a.contatto_id=?", (c["id"],)))


@bp.route("/api/messaggi/azioni/<int:aid>", methods=["POST"])
@solo_team
def api_azione_modifica(aid):
    a = una("select * from messaggi_azioni where id=?", (aid,))
    if not a:
        return errore("Questa cosa da fare non c'è più: aggiorna la pagina.", 404)
    j = request.get_json(silent=True) or {}
    v = {}
    if "stato" in j:
        if j["stato"] not in STATI:
            return errore("Lo stato può essere: da fare, fatta, annullata.")
        v["stato"] = j["stato"]
        v["chiusa"], v["chiusa_da"] = (None, None) if j["stato"] == "da fare" else (ora(), g.utente["nome"])
    if "assegnato_id" in j:
        v["assegnato_id"] = _assegnato(j["assegnato_id"])
    if "entro" in j:
        if j["entro"] and not _data(j["entro"]):
            return errore("La data «entro il» non è valida.")
        v["entro"] = _data(j["entro"])
    if "testo" in j:
        v["testo"] = _pulito(j["testo"], 1500)
    if "nota" in j:
        v["nota"] = _pulito(j["nota"], 500)
    if v:
        db().execute(f"update messaggi_azioni set {', '.join(k + '=?' for k in v)} where id=?", list(v.values()) + [aid])
        db().commit()
    return jsonify(ok=True, aperte=_aperte(), azioni=_azioni("where a.contatto_id=?", (a["contatto_id"],)))


@bp.route("/api/messaggi/azioni/<int:aid>", methods=["DELETE"])
@solo_team
def api_azione_elimina(aid):
    a = una("select contatto_id from messaggi_azioni where id=?", (aid,))
    if not a:
        return errore("Questa cosa da fare non c'è più: aggiorna la pagina.", 404)
    db().execute("delete from messaggi_azioni where id=?", (aid,))
    db().commit()
    return jsonify(ok=True, aperte=_aperte(), azioni=_azioni("where a.contatto_id=?", (a["contatto_id"],)))


# ---------------------------------------------------------------- per le automazioni

def _scelte_team():
    return [("", "Tutto il team (nessuno in particolare)")] + [(str(u["id"]), u["nome"]) for u in _team()]


def _scelte_frammenti():
    return [(str(f["id"]), f["nome"]) for f in righe("select id, nome from messaggi_frammenti order by nome collate nocase")]


@azione("messaggi_coda", "Metti in coda una telefonata o un messaggio da fare a mano", [
    dict(nome="tipo", etichetta="Che cosa c'è da fare", tipo="scelta", scelte=list(TIPI.items())),
    dict(nome="testo", etichetta="Appunto per chi telefona, oppure testo del messaggio WhatsApp (puoi usare {{contatto.nome}})", tipo="lungo", facoltativo=True),
    dict(nome="assegnato", etichetta="Assegnata a", tipo="scelta", scelte=_scelte_team),
    dict(nome="giorni", etichetta="Entro quanti giorni (vuoto = 2)", tipo="testo", facoltativo=True)])
def _az_coda(contatto_id, p, _dati):
    if not _contatto(contatto_id):
        return "niente da fare: l'evento non riguarda un contatto"
    tipo = p.get("tipo") if p.get("tipo") in TIPI else "telefonata"
    try:
        giorni = min(365, max(0, int(str(p.get("giorni") or "").strip() or 2)))
    except ValueError:
        giorni = 2
    crea_azione(contatto_id, tipo, p.get("testo"), _assegnato(p.get("assegnato")), (date.today() + timedelta(days=giorni)).isoformat(), "automazione")
    return f"{TIPI[tipo].lower()} messa in coda"


@azione("messaggi_frammento", "Manda una mail da un frammento", [
    dict(nome="frammento", etichetta="Frammento da mandare", tipo="scelta", scelte=_scelte_frammenti),
    dict(nome="oggetto", etichetta="Oggetto della mail (puoi usare {{contatto.nome}})", tipo="testo")])
def _az_frammento(contatto_id, p, _dati):
    f = una("select * from messaggi_frammenti where id=?", (p.get("frammento"),)) if str(p.get("frammento") or "").isdigit() else None
    if not f:
        return "mail non mandata: il frammento scelto non c'è più"
    if not _contatto(contatto_id):
        return "mail non mandata: l'evento non riguarda un contatto"
    r = manda(contatto_id, p.get("oggetto") or f["nome"], f["testo"], "automazione", f["id"])
    return "mail inviata" if r["ok"] else "mail non mandata: " + r["motivo"]
