"""Notifiche dentro la piattaforma: la campanella.

Nascono in tre modi:
- dagli eventi degli altri moduli (@nucleo.ascolta): registrazioni, post, commenti, voti, corsi finiti, sportello…;
- da una «passata» che guarda che cosa è stato appena pubblicato (corsi, sondaggi, assemblee) o segnalato nella
  community: questi fatti non generano eventi, quindi si confronta ciò che c'è con ciò che è già stato annunciato;
- a mano, dall'azione «notifica» delle automazioni o dalla funzione notifica() che gli altri moduli possono importare.

Regole: nessuno riceve una notifica per una cosa che non può aprire (aree del livello, risorse riservate, corsi a
iscrizione, eventi di un'altra unità operativa); chi fa una cosa non viene avvisato della sua stessa azione; ogni
diffusione è una sola INSERT … SELECT, con un tetto di 5.000 persone; a ognuno restano le ultime 200.
"""
import json
import time

from flask import Blueprint, g, jsonify, request

import nucleo
from nucleo import accesso, azione, db, errore, oggi, ora, righe, schema, testo, una

bp = Blueprint("notifiche", __name__)

schema("""
create table if not exists notifiche(id integer primary key, utente_id int not null, tipo text not null default 'avviso',
  titolo text not null, testo text not null default '', vista text not null default '', creata text not null, letta text);
create index if not exists notifiche_utente on notifiche(utente_id, id);
create index if not exists notifiche_da_leggere on notifiche(utente_id, letta);
create table if not exists notifiche_spente(utente_id int not null, tipo text not null, primary key(utente_id, tipo));
create table if not exists notifiche_annunci(tipo text not null, risorsa_id int not null, quando text not null,
  primary key(tipo, risorsa_id));
""")

TETTO = 5000       # persone raggiunte al massimo da una diffusione
TENUTE = 200       # notifiche che restano a ogni persona
PAGINA = 30
SOGLIE = (5, 10, 25, 50, 100, 150, 200, 300, 500, 750, 1000)   # voti a cui il team viene avvisato

# tipo -> (etichetta nelle preferenze, chi lo riceve: "team" | "soci" | "tutti", si può spegnere)
TIPI = {
    "registrazione": ("Una persona si registra sulla piattaforma", "team", True),
    "segnalazione": ("Un post o un commento viene segnalato", "team", True),
    "voti": ("Un sondaggio raggiunge un buon numero di voti", "team", True),
    "corso_finito": ("Qualcuno completa un corso", "team", True),
    "sportello_richiesta": ("Arriva una richiesta allo sportello", "team", True),
    "prenotazione": ("Qualcuno prenota un appuntamento", "team", True),
    "modulo": ("Viene compilato un modulo online", "team", True),
    "post": ("Un nuovo post nella community", "soci", True),
    "risposta": ("Qualcuno risponde a un mio post", "tutti", True),
    "corso": ("Esce un nuovo corso", "soci", True),
    "sondaggio": ("Si apre un nuovo sondaggio", "soci", True),
    "assemblea": ("Viene convocata un'assemblea o un incontro", "soci", True),
    "sportello_risposta": ("La sede risponde a una mia richiesta", "soci", True),
    "appuntamento": ("Un mio appuntamento viene confermato o annullato", "soci", True),
    "traguardo": ("Ottengo un traguardo", "soci", True),
    "avviso": ("Avvisi mandati dalla sede", "tutti", False),
}


# ---------------------------------------------------------------- scrivere

def _corto(t, n=160):
    t = " ".join(str(t or "").split())
    return t if len(t) <= n else t[:n - 1].rstrip() + "…"


def _io():
    return (g.get("utente") or {}).get("id") or 0


def _pota(utente_id):
    db().execute("delete from notifiche where utente_id=? and id not in "
                 "(select id from notifiche where utente_id=? order by id desc limit ?)", (utente_id, utente_id, TENUTE))


def _pota_tutti():
    """Una passata sola per tutti: toglie a ognuno le notifiche oltre le ultime TENUTE."""
    db().execute("delete from notifiche where id in (select id from (select id, row_number() over "
                 "(partition by utente_id order by id desc) n from notifiche) where n>?)", (TENUTE,))


def notifica(utente_id, titolo, testo="", vista="", tipo="avviso"):
    """Manda una notifica a una persona. Gli altri moduli la importano quando serve:
    `from moduli.notifiche import notifica`. -> True se è stata scritta."""
    titolo = _corto(titolo, 120)
    if not utente_id or not titolo or tipo not in TIPI:
        return False
    d = db()
    if not d.execute("select 1 from utenti where id=? and attivo=1", (utente_id,)).fetchone():
        return False
    if TIPI[tipo][2] and d.execute("select 1 from notifiche_spente where utente_id=? and tipo=?", (utente_id, tipo)).fetchone():
        return False
    d.execute("insert into notifiche(utente_id, tipo, titolo, testo, vista, creata) values(?,?,?,?,?,?)",
              (utente_id, tipo, titolo, _corto(testo, 300), str(vista or "")[:120], ora()))
    _pota(utente_id)
    d.commit()
    return True


def _al_team(tipo, titolo, testo="", vista="", escluso=0):
    """Una riga per ogni persona del team che non ha spento questo tipo. -> quante"""
    d = db()
    n = d.execute(
        "insert into notifiche(utente_id, tipo, titolo, testo, vista, creata) select u.id, ?, ?, ?, ?, ? from utenti u "
        "where u.attivo=1 and u.ruolo in ('admin','team') and u.id<>? "
        "and not exists(select 1 from notifiche_spente s where s.utente_id=u.id and s.tipo=?) limit ?",
        (tipo, _corto(titolo, 120), _corto(testo, 300), vista, ora(), escluso or 0, tipo, TETTO)).rowcount
    d.commit()
    return n


def _livelli_ammessi(area=None, risorsa=None):
    """Id dei livelli che hanno l'area e, se la risorsa è riservata, che sono fra quelli scelti."""
    ammessi = []
    for l in righe("select id, aree from livelli"):
        try:
            aree = json.loads(l["aree"] or "[]")
        except ValueError:
            aree = []
        if area is None or area not in nucleo.AREE or area in aree:
            ammessi.append(l["id"])
    if risorsa:
        riservata = nucleo.livelli_di(*risorsa)
        if riservata:
            ammessi = [i for i in ammessi if i in riservata]
    return ammessi


def _ai_soci(tipo, titolo, testo="", vista="", area=None, risorsa=None, escluso=0, e_anche="", par=()):
    """Una riga per ogni persona non del team che può aprire la cosa. `e_anche` è un pezzo di where in più
    (con i suoi parametri) per i casi particolari: corsi a iscrizione, eventi di un'unità operativa. -> quante"""
    ammessi = _livelli_ammessi(area, risorsa)
    if not ammessi:
        return 0
    base = una("select id from livelli order by predefinito desc, ordine, id limit 1")
    d = db()
    n = d.execute(
        "insert into notifiche(utente_id, tipo, titolo, testo, vista, creata) select u.id, ?, ?, ?, ?, ? from utenti u "
        "where u.attivo=1 and u.ruolo not in ('admin','team') and u.id<>? "
        f"and coalesce((select l.id from livelli l where l.id=u.livello_id), ?) in ({','.join('?' * len(ammessi))}) "
        "and not exists(select 1 from notifiche_spente s where s.utente_id=u.id and s.tipo=?) "
        f"{e_anche} limit ?",
        [tipo, _corto(titolo, 120), _corto(testo, 300), vista, ora(), escluso or 0, base["id"] if base else 0]
        + ammessi + [tipo] + list(par) + [TETTO]).rowcount
    d.commit()
    return n


def _utente_del_contatto(contatto_id):
    return contatto_id and una("select id, nome, ruolo, livello_id from utenti where contatto_id=? and attivo=1 order by id limit 1",
                               (contatto_id,))


def _vede(u, area=None, risorsa=None):
    """True se questa persona (riga di utenti) può aprire l'area e la risorsa."""
    if not u:
        return False
    if u["ruolo"] in nucleo.RUOLI_TEAM:
        return True
    l = nucleo.livello(u)
    return bool(l and l["id"] in _livelli_ammessi(area, risorsa))


def _nome_contatto(contatto_id):
    c = contatto_id and una("select trim(nome || ' ' || cognome) n from contatti where id=?", (contatto_id,))
    return (c and c["n"]) or (g.get("utente") or {}).get("nome") or "Una persona"


# ---------------------------------------------------------------- dagli eventi degli altri moduli

def _primo(dati, *chiavi, altrimenti=""):
    for k in chiavi:
        if dati.get(k) not in (None, ""):
            return dati[k]
    return altrimenti


def _ev_registrato(cid, dati):
    chi, liv = _nome_contatto(cid), dati.get("livello")
    _al_team("registrazione", "Nuova registrazione", f"{chi} ha creato il suo profilo" + (f" (livello {liv})." if liv else "."),
             f"contatti/{cid}" if cid else "contatti", _io())


def _ev_post(cid, dati):
    pid, sid = dati.get("post_id"), dati.get("spazio_id")
    p = pid and una("select testo, utente_id from community_post where id=?", (pid,))
    if not p or not sid:
        return
    autore = (una("select nome from utenti where id=?", (p["utente_id"],)) or {}).get("nome") or nucleo.imp("nome_sede")
    _ai_soci("post", f"Nuovo post in {dati.get('spazio') or 'Community'}", f"{autore}: {_corto(p['testo'], 180) or 'ha pubblicato una foto'}",
             f"community/p{pid}", area="community", risorsa=("spazio", sid), escluso=p["utente_id"] or _io())


def _ev_commento(cid, dati):
    pid = dati.get("post_id")
    p = pid and una("select utente_id, spazio_id from community_post where id=?", (pid,))
    if not p or not p["utente_id"] or p["utente_id"] == _io():
        return
    u = una("select id, nome, ruolo, livello_id from utenti where id=? and attivo=1", (p["utente_id"],))
    if not _vede(u, "community", ("spazio", p["spazio_id"])):
        return
    c = dati.get("commento_id") and una("select testo from community_commenti where id=?", (dati["commento_id"],))
    chi = (g.get("utente") or {}).get("nome") or "Qualcuno"
    notifica(u["id"], "Hanno risposto al tuo post", f"{chi}: {_corto((c or {}).get('testo'), 180)}", f"community/p{pid}", "risposta")


def _ev_voto(cid, dati):
    sid = dati.get("sondaggio_id")
    n = sid and una("select count(*) n from sondaggi_votanti where sondaggio_id=?", (sid,))["n"]
    if not n or not (n in SOGLIE or (n > SOGLIE[-1] and n % 500 == 0)):
        return
    _al_team("voti", f"{n} voti al sondaggio", f"«{dati.get('sondaggio') or 'Sondaggio'}» ha raggiunto {n} voti.", f"sondaggi/{sid}")


def _ev_corso_finito(cid, dati):
    kid = dati.get("corso_id")
    _al_team("corso_finito", "Corso completato", f"{_nome_contatto(cid)} ha completato «{dati.get('corso') or 'un corso'}».",
             f"corsi/c/{kid}/andamento" if kid else "corsi", _io())


def _ev_sportello_richiesta(cid, dati):
    _al_team("sportello_richiesta", "Nuova richiesta allo sportello",
             f"{_nome_contatto(cid)}: {_corto(_primo(dati, 'oggetto', 'titolo', 'testo', altrimenti='ha scritto alla sede'), 160)}",
             str(_primo(dati, "vista", altrimenti="sportello")), _io())


def _ev_prenotazione(cid, dati):
    quando = " ".join(str(x) for x in (_primo(dati, "data", "giorno", "quando"), _primo(dati, "ora", "ora_inizio")) if x)
    _al_team("prenotazione", "Nuovo appuntamento prenotato", f"{_nome_contatto(cid)} ha prenotato" + (f" per il {quando}." if quando else "."),
             str(_primo(dati, "vista", altrimenti="appuntamenti")), _io())


def _ev_modulo(cid, dati):
    _al_team("modulo", "Modulo compilato", f"{_nome_contatto(cid)} ha compilato «{_primo(dati, 'modulo', 'titolo', 'nome', altrimenti='un modulo online')}».",
             str(_primo(dati, "vista", altrimenti="raccolta")), _io())


def _alla_persona(cid, dati, tipo, titolo, testo_, vista, area, anche_a_se=False):
    u = (dati.get("utente_id") and una("select id, nome, ruolo, livello_id from utenti where id=? and attivo=1", (dati["utente_id"],))) \
        or _utente_del_contatto(cid)
    if not u or (u["id"] == _io() and not anche_a_se) or not _vede(u, area):
        return
    notifica(u["id"], titolo, testo_, vista, tipo)


def _ev_sportello_risposta(cid, dati):
    _alla_persona(cid, dati, "sportello_risposta", "La sede ti ha risposto",
                  _corto(_primo(dati, "oggetto", "titolo", "testo", altrimenti="C'è una risposta alla tua richiesta."), 180),
                  str(_primo(dati, "vista", altrimenti="sportello")), "sportello")


def _ev_appuntamento(nome):
    def f(cid, dati):
        quando = " ".join(str(x) for x in (_primo(dati, "data", "giorno", "quando"), _primo(dati, "ora", "ora_inizio")) if x)
        ok = nome == "appuntamento_confermato"
        _alla_persona(cid, dati, "appuntamento", "Appuntamento confermato" if ok else "Appuntamento annullato",
                      (f"Il tuo appuntamento{' del ' + quando if quando else ''} è confermato." if ok else
                       f"Il tuo appuntamento{' del ' + quando if quando else ''} è stato annullato: puoi prenotarne un altro."),
                      str(_primo(dati, "vista", altrimenti="appuntamenti")), "appuntamenti")
    return f


def _ev_traguardo(cid, dati):
    # il traguardo arriva quasi sempre da un'azione della persona stessa: qui la si avvisa comunque
    _alla_persona(cid, dati, "traguardo", "Hai ottenuto un traguardo",
                  f"«{_primo(dati, 'traguardo', 'nome', 'titolo', altrimenti='Nuovo traguardo')}» è tuo. Complimenti!",
                  str(_primo(dati, "vista", altrimenti="traguardi")), "traguardi", anche_a_se=True)


EVENTI = {
    "socio_registrato": _ev_registrato, "post_pubblicato": _ev_post, "commento_pubblicato": _ev_commento,
    "sondaggio_votato": _ev_voto, "corso_completato": _ev_corso_finito, "sportello_richiesta": _ev_sportello_richiesta,
    "appuntamento_prenotato": _ev_prenotazione, "modulo_compilato": _ev_modulo, "sportello_risposta": _ev_sportello_risposta,
    "appuntamento_confermato": _ev_appuntamento("appuntamento_confermato"),
    "appuntamento_annullato": _ev_appuntamento("appuntamento_annullato"),
    "appuntamento_cancellato": _ev_appuntamento("appuntamento_annullato"),
    "traguardo_ottenuto": _ev_traguardo,
}


@nucleo.ascolta
def _ascolto(nome, contatto_id, dati):
    f = EVENTI.get(nome)
    if f:
        f(contatto_id, dati if isinstance(dati, dict) else {})


# ---------------------------------------------------------------- la passata: ciò che è appena stato pubblicato

_ULTIMA = {"passata": 0.0, "potatura": 0.0}


def _nuovi(tipo, sql, par=()):
    """Righe di `sql` (con colonna id) non ancora annunciate; le segna subito, così due passate insieme non raddoppiano."""
    d, fuori = db(), []
    try:
        trovate = righe(sql, par)
    except Exception:
        return []
    for r in trovate:
        if d.execute("insert or ignore into notifiche_annunci values(?,?,?)", (tipo, r["id"], ora())).rowcount:
            fuori.append(r)
    d.commit()
    return fuori


def _passata(annuncia=True):
    corsi = _nuovi("corso", "select c.id, c.titolo, c.accesso from corsi c where c.stato='pubblicato' and not exists("
                            "select 1 from notifiche_annunci a where a.tipo='corso' and a.risorsa_id=c.id)")
    sondaggi = _nuovi("sondaggio", "select s.id, s.titolo from sondaggi s where s.stato='aperto' and not exists("
                                   "select 1 from notifiche_annunci a where a.tipo='sondaggio' and a.risorsa_id=s.id)")
    eventi = _nuovi("assemblea", "select e.id, e.titolo, e.tipo, e.data, e.ora_inizio, e.uo from assemblee_eventi e "
                                 "where e.stato='pubblicata' and e.data>=? and not exists("
                                 "select 1 from notifiche_annunci a where a.tipo='assemblea' and a.risorsa_id=e.id)", (oggi(),))
    segnalati = _nuovi("segnalazione", "select s.id, s.tipo, s.utente_id from community_segnalazioni s where s.stato='aperta' and not exists("
                                       "select 1 from notifiche_annunci a where a.tipo='segnalazione' and a.risorsa_id=s.id)")
    if not annuncia:
        return
    for c in corsi:
        solo_iscritti = c["accesso"] == "iscritti"
        _ai_soci("corso", "Nuovo corso", f"«{c['titolo']}» è pronto: aprilo quando vuoi.", f"corsi/c/{c['id']}", area="corsi",
                 risorsa=("corso", c["id"]),
                 e_anche="and u.contatto_id in (select i.contatto_id from corsi_iscrizioni i where i.corso_id=?)" if solo_iscritti else "",
                 par=(c["id"],) if solo_iscritti else ())
    for s in sondaggi:
        _ai_soci("sondaggio", "Nuovo sondaggio", f"«{s['titolo']}»: la sede chiede il tuo parere.", f"sondaggi/{s['id']}", area="sondaggi")
    for e in eventi:
        g_, m_, a_ = e["data"][8:10], e["data"][5:7], e["data"][:4]
        uo = (e["uo"] or "").strip().lower()
        _ai_soci("assemblea", "Nuova convocazione", f"«{e['titolo']}» il {g_}/{m_}/{a_} alle {e['ora_inizio']}. Di' se ci sarai.", "assemblee",
                 area="assemblee",
                 e_anche=("and (lower(trim(coalesce((select c.uo from contatti c where c.id=u.contatto_id),'')))=? "
                          "or u.contatto_id in (select i.contatto_id from assemblee_inviti i where i.evento_id=?))") if uo else "",
                 par=(uo, e["id"]) if uo else ())
    for s in segnalati:
        _al_team("segnalazione", "Nuova segnalazione nella community",
                 f"Un {'post' if s['tipo'] == 'post' else 'commento'} è stato segnalato: guardalo quando puoi.", "community/segnalazioni",
                 s["utente_id"])


def _spazza(forza=False):
    """Fa la passata, al massimo una ogni 20 secondi se non è forzata. La prima volta in assoluto segna tutto come
    già annunciato: chi installa le notifiche su una sede avviata non riceve una pioggia di avvisi vecchi."""
    adesso = time.time()
    if not forza and adesso - _ULTIMA["passata"] < 20:
        return
    _ULTIMA["passata"] = adesso
    if not nucleo.imp("notifiche_avvio"):
        _passata(annuncia=False)
        nucleo.metti_imp("notifiche_avvio", ora())
        return
    _passata()
    if adesso - _ULTIMA["potatura"] > 3600:
        _ULTIMA["potatura"] = adesso
        _pota_tutti()
        db().commit()


GUARDATE = ("/api/corsi", "/api/sondaggi", "/api/assemblee/eventi", "/api/community/segnala")


@bp.before_app_request
def _prima():
    # alla prima richiesta dopo l'installazione si fissa il punto di partenza (vedi _spazza)
    if not _ULTIMA["passata"] and request.path.startswith("/api/"):
        try:
            _spazza(True)
        except Exception:
            pass


@bp.after_app_request
def _dopo(risposta):
    """Dopo ogni salvataggio riuscito in una delle sezioni che pubblicano: guarda se c'è qualcosa di nuovo da annunciare."""
    if request.method == "POST" and risposta.status_code < 300 and request.path.startswith(GUARDATE):
        try:
            _spazza(True)
        except Exception:
            pass
    return risposta


# ---------------------------------------------------------------- rotte: ognuno vede e tocca solo le sue

def _non_lette():
    return una("select count(*) n from notifiche where utente_id=? and letta is null", (g.utente["id"],))["n"]


def _per_me(tipo):
    chi = TIPI[tipo][1]
    return chi == "tutti" or (chi == "team") == bool(g.team)


@bp.route("/api/notifiche")
@accesso
def api_elenco():
    a = request.args
    dove, par = ["utente_id=?"], [g.utente["id"]]
    if a.get("prima", "").isdigit():
        dove.append("id<?")
        par.append(int(a["prima"]))
    if a.get("solo") == "nuove":
        dove.append("letta is null")
    limite = min(int(a["limite"]), 60) if a.get("limite", "").isdigit() and int(a["limite"]) else PAGINA
    lista = righe(f"select id, tipo, titolo, testo, vista, creata, letta from notifiche where {' and '.join(dove)} "
                  f"order by id desc limit ?", par + [limite + 1])
    return jsonify(notifiche=lista[:limite], altre=len(lista) > limite, non_lette=_non_lette(), adesso=ora())


@bp.route("/api/notifiche/conto")
@accesso
def api_conto():
    try:
        _spazza()
    except Exception:
        pass
    return jsonify(n=_non_lette())


@bp.route("/api/notifiche/lette", methods=["POST"])
@accesso
def api_lette():
    j = request.get_json(silent=True) or {}
    d = db()
    if j.get("tutte"):
        d.execute("update notifiche set letta=? where utente_id=? and letta is null", (ora(), g.utente["id"]))
    else:
        try:
            nid = int(j.get("id") or 0)
        except (TypeError, ValueError):
            nid = 0
        fatto = d.execute("update notifiche set letta=coalesce(letta, ?) where id=? and utente_id=?", (ora(), nid, g.utente["id"])).rowcount
        if not fatto:
            return errore("Questa notifica non c'è più.", 404)
    d.commit()
    return jsonify(ok=True, non_lette=_non_lette())


@bp.route("/api/notifiche/<int:nid>", methods=["DELETE"])
@accesso
def api_togli(nid):
    fatto = db().execute("delete from notifiche where id=? and utente_id=?", (nid, g.utente["id"])).rowcount
    db().commit()
    if not fatto:
        return errore("Questa notifica non c'è più.", 404)
    return jsonify(ok=True, non_lette=_non_lette())


def _preferenze():
    spente = {r["tipo"] for r in righe("select tipo from notifiche_spente where utente_id=?", (g.utente["id"],))}
    return [dict(tipo=k, etichetta=v[0], attiva=k not in spente, fissa=not v[2]) for k, v in TIPI.items() if _per_me(k)]


@bp.route("/api/notifiche/preferenze", methods=["GET", "POST"])
@accesso
def api_preferenze():
    if request.method == "POST":
        j = request.get_json(silent=True) or {}
        tipo = testo(j, "tipo", 40)
        if tipo not in TIPI or not _per_me(tipo):
            return errore("Questo tipo di notifica non esiste.")
        if not TIPI[tipo][2]:
            return errore("Gli avvisi della sede arrivano sempre: non si possono spegnere.")
        d = db()
        if j.get("attiva") in (True, 1, "1"):
            d.execute("delete from notifiche_spente where utente_id=? and tipo=?", (g.utente["id"], tipo))
        else:
            d.execute("insert or ignore into notifiche_spente values(?,?)", (g.utente["id"], tipo))
        d.commit()
    return jsonify(preferenze=_preferenze())


# ---------------------------------------------------------------- azione per le automazioni

@azione("notifica", "Manda una notifica nella piattaforma alla persona", [
    dict(nome="titolo", etichetta="Titolo", tipo="testo"),
    dict(nome="testo", etichetta="Testo (puoi scrivere {nome})", tipo="lungo")])
def _az_notifica(contatto_id, p, _dati):
    u = _utente_del_contatto(contatto_id)
    if not u:
        return "la persona non ha un profilo sulla piattaforma"
    c = una("select nome from contatti where id=?", (contatto_id,)) or {}
    nome = (c.get("nome") or u["nome"].split(" ")[0]).strip()
    titolo = str(p.get("titolo") or "").replace("{nome}", nome).strip()
    if not titolo:
        return "manca il titolo"
    ok = notifica(u["id"], titolo, str(p.get("testo") or "").replace("{nome}", nome))
    return f"inviata a {u['nome']}" if ok else "non inviata"
