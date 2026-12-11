"""Sportello — un socio scrive alla sede per un problema di lavoro e segue la risposta.

Sono dati delicati (conflitti, salute, disciplina): il testo, i messaggi e gli allegati li vedono solo chi ha scritto
e il team. Negli eventi e nel registro non finisce mai il contenuto: solo numero della richiesta, categoria ed esito.
Le note interne del team non escono mai verso il socio. Il quadro d'insieme mostra solo conteggi, e nasconde quelli piccoli.
"""
import csv
import io
import os
import re
import secrets
from datetime import date, datetime, timedelta

from flask import Blueprint, Response, g, jsonify, request, send_file

import nucleo
from nucleo import (FILE, accesso, db, errore, evento, imp, innesco, metti_imp, registro, righe, riquadro, schema, solo_team,
                    testo, una)

bp = Blueprint("sportello", __name__)
nucleo.area("sportello", "Sportello")

CARTELLA = os.path.join(FILE, "sportello")
STATI = {"ricevuta": "Ricevuta", "in_carico": "Presa in carico", "attesa": "In attesa di tue informazioni",
         "risolta": "Risolta", "chiusa": "Chiusa"}
APERTI = ("ricevuta", "in_carico", "attesa")
ESITI = {"risolta": "Risolta", "non_risolvibile": "Non risolvibile", "inoltrata": "Inoltrata ad altri"}
CATEGORIE = ["Turni e orario", "Ferie e permessi", "Busta paga", "Mobilità e trasferimenti", "Disciplinare",
             "Salute e sicurezza", "Contratto", "Altro"]
PRONTE = [("Presa in carico", "Ciao, abbiamo letto la tua richiesta e la stiamo guardando. Ti rispondiamo qui appena abbiamo una risposta precisa."),
          ("Servono documenti", "Per poterti rispondere con precisione ci serve qualche documento: puoi allegare qui la busta paga o la comunicazione che hai ricevuto?"),
          ("Meglio parlarne a voce", "Questa è una situazione che conviene guardare insieme con calma. Prenota un appuntamento dalla sezione «Appuntamenti» oppure chiamaci in sede.")]
MAX_FILE = 10 * 1024 * 1024
MAX_ALLEGATI = 5          # per ogni invio: la richiesta iniziale o un singolo messaggio
MAX_APERTE = 10           # richieste aperte insieme per una persona
SOGLIA = 3                # nel quadro d'insieme non si mostrano conteggi sotto questo numero
GIORNI_SENZA_RISPOSTA = 3
TITOLO_RISPOSTA = "Hai una risposta dallo sportello"

schema("""
create table if not exists sportello_categorie(id integer primary key, nome text unique not null, ordine int not null default 0,
  attiva int not null default 1);
create table if not exists sportello_pronte(id integer primary key, titolo text not null, testo text not null, ordine int not null default 0);
create table if not exists sportello_richieste(id integer primary key, utente_id int not null, contatto_id int, categoria text not null,
  uo text not null default '', testo text not null, data_dal text, data_al text, urgente int not null default 0,
  stato text not null default 'ricevuta', assegnata_a int, esito text, nota_chiusura text not null default '',
  creata text not null, aggiornata text not null, chiusa_il text, prima_risposta_il text,
  aspetta_team int not null default 1, aspetta_dal text, da_leggere int not null default 0, attivita_il text);
create index if not exists sportello_richieste_utente on sportello_richieste(utente_id);
create index if not exists sportello_richieste_stato on sportello_richieste(stato, aspetta_team);
create table if not exists sportello_messaggi(id integer primary key, richiesta_id int not null references sportello_richieste(id) on delete cascade,
  autore_id int, autore text not null default '', da_team int not null default 0, interna int not null default 0,
  testo text not null, creato text not null);
create index if not exists sportello_messaggi_richiesta on sportello_messaggi(richiesta_id);
create table if not exists sportello_allegati(id integer primary key, richiesta_id int not null references sportello_richieste(id) on delete cascade,
  messaggio_id int, nome text not null, disco text not null, tipo text not null, dimensione int not null, caricato_da int, creato text not null);
create index if not exists sportello_allegati_richiesta on sportello_allegati(richiesta_id);
""")

innesco("sportello_richiesta", "Nuova richiesta allo sportello", ["categoria", "urgente"])
innesco("sportello_risposta", "Il team ha risposto a una richiesta dello sportello")
innesco("sportello_chiusa", "Una richiesta dello sportello è stata chiusa", ["esito"])


# ---------------------------------------------------------------- attrezzi

def _adesso():
    """L'ora di Roma, senza fuso: un punto solo, che le prove possono sostituire."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Europe/Rome")).replace(tzinfo=None, microsecond=0)
    except Exception:
        return datetime.now().replace(microsecond=0)


def _ora():
    return _adesso().isoformat(timespec="seconds")


def _json():
    j = request.get_json(silent=True)
    if isinstance(j, dict):
        return j
    return request.form.to_dict() if request.form else {}


def _lungo(j, campo, n):
    """Testo su più righe: si tengono gli a capo, si tolgono i caratteri di controllo."""
    t = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str((j or {}).get(campo) or "")).replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"\n{4,}", "\n\n\n", t).strip()[:n]


def _vero(v):
    return v in (True, 1, "1", "true", "on", "si", "sì")


def _data(j, campo):
    """-> (data ISO o None, ok)"""
    s = testo(j, campo, 10)
    if not s:
        return None, True
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
            raise ValueError
        date.fromisoformat(s)
        return s, True
    except ValueError:
        return None, False


def _semina():
    d = db()
    if not d.execute("select 1 from sportello_categorie").fetchone():
        for i, n in enumerate(CATEGORIE):
            d.execute("insert or ignore into sportello_categorie(nome, ordine) values(?,?)", (n, i))
        if not d.execute("select 1 from sportello_pronte").fetchone():
            for i, (t, x) in enumerate(PRONTE):
                d.execute("insert into sportello_pronte(titolo, testo, ordine) values(?,?,?)", (t, x, i))
        d.commit()


def categorie(tutte=False):
    """Le categorie in uso, nell'ordine scelto dal team. La usa anche il modulo Appuntamenti, se c'è."""
    _semina()
    rr = righe("select id, nome, attiva from sportello_categorie order by ordine, id")
    return rr if tutte else [r["nome"] for r in rr if r["attiva"]]


def _team():
    return righe("select id, nome from utenti where ruolo in ('admin','team') and attivo=1 order by nome collate nocase")


def _richiesta(rid):
    return una("select * from sportello_richieste where id=?", (rid,))


def _mia(rid):
    """La richiesta, se chi è entrato può leggerla: chi l'ha scritta oppure il team. Per tutti gli altri non esiste."""
    r = _richiesta(rid)
    if not r or (not g.team and r["utente_id"] != g.utente["id"]):
        return None
    return r


NON_C_E = "Questa richiesta non c'è: forse è stata eliminata."


def _ha_contatti():
    """True se il modulo Contatti è installato e offre le attività del team."""
    try:
        import moduli.contatti  # noqa: F401
        return "attivita" in nucleo.AZIONI
    except Exception:
        return False


def _nome_breve(n):
    return (n or "").strip().split(" ")[0]


# ---------------------------------------------------------------- allegati

def _tipo_file(dati):
    """Il tipo si legge dal contenuto, non dal nome: -> 'pdf' | 'jpg' | 'png' | None."""
    if dati[:5] == b"%PDF-":
        return "pdf" if b"%%EOF" in dati[-2048:] else None
    if dati[:3] == b"\xff\xd8\xff" or dati[:8] == b"\x89PNG\r\n\x1a\n":
        try:
            from PIL import Image
            im = Image.open(io.BytesIO(dati))
            formato = im.format
            im.verify()
            return {"JPEG": "jpg", "PNG": "png"}.get(formato)
        except Exception:
            return None
    return None


def _controlla_file(f):
    """-> (dict(nome, tipo, dati), None) oppure (None, frase)."""
    nome = re.sub(r"[^\w .()\-]", "_", os.path.basename((f.filename or "").replace("\\", "/")))[:80].strip(" .") or "allegato"
    dati = f.read(MAX_FILE + 1)
    if not dati:
        return None, f"«{nome}» è vuoto: scegli di nuovo il file."
    if len(dati) > MAX_FILE:
        return None, f"«{nome}» supera i 10 MB. Se è una foto, rifalla a risoluzione più bassa; se è un PDF lungo, manda solo le pagine che servono."
    tipo = _tipo_file(dati)
    if not tipo:
        return None, f"«{nome}» non è un PDF, un JPG o un PNG leggibile. Una foto va salvata come JPG o PNG, un documento come PDF."
    base = nome.rsplit(".", 1)[0] if "." in nome else nome
    return dict(nome=f"{base or 'allegato'}.{tipo}", tipo=tipo, dati=dati), None


def _controlla_tutti(rid, mid):
    """Controlla i file dell'invio prima di scrivere qualcosa. -> (lista, None) oppure (None, frase)."""
    ff = [f for f in request.files.getlist("file") if f and f.filename]
    if not ff:
        return [], None
    gia = 0
    if rid:
        gia = una("select count(*) n from sportello_allegati where richiesta_id=? and messaggio_id is ?", (rid, mid))["n"]
    if gia + len(ff) > MAX_ALLEGATI:
        return None, f"Si possono allegare al massimo {MAX_ALLEGATI} file per volta: togline qualcuno."
    out = []
    for f in ff:
        x, err = _controlla_file(f)
        if err:
            return None, err
        out.append(x)
    return out, None


def _salva_file(rid, mid, x):
    os.makedirs(CARTELLA, exist_ok=True)
    disco = f"{secrets.token_hex(16)}.{x['tipo']}"
    with open(os.path.join(CARTELLA, disco), "wb") as fh:
        fh.write(x["dati"])
    return db().execute("insert into sportello_allegati(richiesta_id, messaggio_id, nome, disco, tipo, dimensione, caricato_da, creato) "
                        "values(?,?,?,?,?,?,?,?)", (rid, mid, x["nome"], disco, x["tipo"], len(x["dati"]), g.utente["id"], _ora())).lastrowid


def _cancella_file(dischi):
    for n in dischi:
        try:
            os.remove(os.path.join(CARTELLA, os.path.basename(n)))
        except OSError:
            pass


def _allegati(rid, interni):
    return righe("select a.id, a.messaggio_id, a.nome, a.tipo, a.dimensione from sportello_allegati a "
                 "left join sportello_messaggi m on m.id=a.messaggio_id where a.richiesta_id=? and (?=1 or coalesce(m.interna,0)=0) order by a.id",
                 (rid, 1 if interni else 0))


# ---------------------------------------------------------------- cosa vede chi

PER_SOCIO = ("id", "categoria", "uo", "testo", "data_dal", "data_al", "urgente", "stato", "esito", "nota_chiusura", "creata",
             "aggiornata", "chiusa_il")


def _dettaglio(r, team):
    """Per il socio: solo i campi dell'elenco PER_SOCIO, i messaggi non interni e i loro allegati."""
    mm = righe("select id, autore, da_team, interna, testo, creato from sportello_messaggi where richiesta_id=? "
               + ("" if team else "and interna=0 ") + "order by id", (r["id"],))
    al = _allegati(r["id"], team)
    for m in mm:
        m["allegati"] = [a for a in al if a["messaggio_id"] == m["id"]]
        if not team:
            m.pop("interna")
            m["autore"] = _nome_breve(m["autore"]) if m["da_team"] else "Tu"
    presa = r["assegnata_a"] and una("select nome from utenti where id=?", (r["assegnata_a"],))
    out = {k: r[k] for k in PER_SOCIO}
    out.update(allegati=[a for a in al if a["messaggio_id"] is None], messaggi=mm, aperta=r["stato"] in APERTI,
               presa_da=_nome_breve(presa["nome"]) if presa else "")
    if not team:
        return dict(richiesta=out, stati=STATI, esiti=ESITI, max_allegati=MAX_ALLEGATI, telefono=imp("sportello_telefono"))
    u = una("select id, nome, email, contatto_id from utenti where id=?", (r["utente_id"],)) or {}
    c = r["contatto_id"] and una("select id, nome, cognome, email, telefono, uo, matricola from contatti where id=?", (r["contatto_id"],))
    out.update(utente=dict(nome=u.get("nome", "Profilo eliminato"), email=u.get("email", "")), contatto=c or None,
               assegnata_a=r["assegnata_a"], aspetta_team=r["aspetta_team"], aspetta_dal=r["aspetta_dal"],
               prima_risposta_il=r["prima_risposta_il"], attivita_il=r["attivita_il"])
    return dict(richiesta=out, stati=STATI, esiti=ESITI, team=_team(), categorie=categorie(), max_allegati=MAX_ALLEGATI,
                pronte=righe("select id, titolo, testo from sportello_pronte order by ordine, id"), contatti=_ha_contatti(), io=g.utente["id"])


def _conto():
    if g.team:
        return una("select count(*) n from sportello_richieste where aspetta_team=1 and stato in ('ricevuta','in_carico')")["n"]
    return una("select count(*) n from sportello_richieste where utente_id=? and da_leggere>0", (g.utente["id"],))["n"]


# ---------------------------------------------------------------- elenco

def _filtri(a):
    """Dai filtri della casella del team alla clausola where. -> (sql, parametri)"""
    dove, par = [], []
    stato = testo(a, "stato", 20) or "aperte"
    if stato == "aperte":
        dove.append("r.stato in ('ricevuta','in_carico','attesa')")
    elif stato == "chiuse":
        dove.append("r.stato in ('risolta','chiusa')")
    elif stato in STATI:
        dove.append("r.stato=?")
        par.append(stato)
    cat = testo(a, "categoria", 60)
    if cat:
        dove.append("r.categoria=?")
        par.append(cat)
    ass = testo(a, "assegnata", 12)
    if ass == "io":
        dove.append("r.assegnata_a=?")
        par.append(g.utente["id"])
    elif ass == "nessuno":
        dove.append("r.assegnata_a is null")
    elif ass.isdigit():
        dove.append("r.assegnata_a=?")
        par.append(int(ass))
    if _vero(a.get("urgente")):
        dove.append("r.urgente=1")
    giorni = testo(a, "giorni", 4)
    if giorni.isdigit() and int(giorni) > 0:
        dove.append("r.aspetta_team=1 and r.stato in ('ricevuta','in_carico') and r.aspetta_dal<=?")
        par.append((_adesso() - timedelta(days=int(giorni))).isoformat(timespec="seconds"))
    for parola in testo(a, "q", 60).split()[:5]:
        p = "%" + parola.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        dove.append("(u.nome like ? escape '\\' or r.uo like ? escape '\\' or r.categoria like ? escape '\\' or cast(r.id as text)=?)")
        par += [p, p, p, parola.lstrip("#")]
    return (" where " + " and ".join(dove) if dove else ""), par


DA = ("from sportello_richieste r left join utenti u on u.id=r.utente_id left join utenti t on t.id=r.assegnata_a")


def _giorni_da(quando, adesso):
    try:
        return max(0, (adesso - datetime.fromisoformat(quando)).days)
    except (TypeError, ValueError):
        return 0


def _per_team(a):
    dove, par = _filtri(a)
    adesso = _adesso()
    rr = righe("select r.id, r.categoria, r.uo, r.urgente, r.stato, r.esito, r.creata, r.aggiornata, r.aspetta_team, r.aspetta_dal, "
               "r.assegnata_a, t.nome assegnata_nome, coalesce(u.nome, 'Profilo eliminato') chi, substr(r.testo, 1, 160) anteprima, "
               "(select count(*) from sportello_messaggi m where m.richiesta_id=r.id and m.interna=0) messaggi "
               f"{DA}{dove} order by (r.aspetta_team=1 and r.stato in ('ricevuta','in_carico')) desc, "
               "case when r.aspetta_team=1 then r.urgente else 0 end desc, case when r.aspetta_team=1 then r.aspetta_dal end, r.aggiornata desc limit 300", par)
    for r in rr:
        r["aspetta"] = bool(r["aspetta_team"] and r["stato"] in ("ricevuta", "in_carico"))
        r["giorni"] = _giorni_da(r["aspetta_dal"], adesso) if r["aspetta"] else 0
    limite = (adesso - timedelta(days=GIORNI_SENZA_RISPOSTA)).isoformat(timespec="seconds")
    conti = una("select coalesce(sum(stato in ('ricevuta','in_carico','attesa')),0) aperte, "
                "coalesce(sum(aspetta_team=1 and stato in ('ricevuta','in_carico')),0) da_rispondere, "
                "coalesce(sum(aspetta_team=1 and stato in ('ricevuta','in_carico') and aspetta_dal<=?),0) ferme, "
                "coalesce(sum(urgente=1 and stato in ('ricevuta','in_carico','attesa')),0) urgenti, count(*) tutte from sportello_richieste", (limite,))
    return dict(richieste=rr, conti=conti, stati=STATI, esiti=ESITI, categorie=categorie(), team=_team(), io=g.utente["id"],
                giorni_soglia=GIORNI_SENZA_RISPOSTA, n=_conto())


def _per_socio():
    rr = righe("select id, categoria, uo, urgente, stato, esito, creata, aggiornata, da_leggere, substr(testo, 1, 160) anteprima "
               "from sportello_richieste where utente_id=? order by (stato in ('ricevuta','in_carico','attesa')) desc, aggiornata desc", (g.utente["id"],))
    c = g.utente.get("contatto_id") and una("select uo from contatti where id=?", (g.utente["contatto_id"],))
    return dict(richieste=rr, categorie=categorie(), stati=STATI, esiti=ESITI, uo=(c or {}).get("uo") or "", n=_conto(),
                telefono=imp("sportello_telefono"), orari=imp("sportello_orari"), max_allegati=MAX_ALLEGATI, max_mb=MAX_FILE // (1024 * 1024))


@bp.route("/api/sportello")
@accesso
def api_elenco():
    return jsonify(_per_team(request.args) if g.team else _per_socio())


@bp.route("/api/sportello/avvio")
@accesso
def api_avvio():
    return jsonify(n=_conto())


# ---------------------------------------------------------------- il socio scrive

@bp.route("/api/sportello/richieste", methods=["POST"])
@accesso
def api_nuova():
    if g.team:
        return errore("Le richieste le scrivono i soci dal loro profilo. Il team risponde dalla casella dello sportello.", 403)
    j = _json()
    cat, corpo = testo(j, "categoria", 60), _lungo(j, "testo", 6000)
    if cat not in categorie():
        return errore("Scegli una categoria dall'elenco.")
    if len(corpo) < 10:
        return errore("Racconta che cosa è successo con qualche parola in più (almeno 10 lettere).")
    dal, ok1 = _data(j, "data_dal")
    al, ok2 = _data(j, "data_al")
    if not (ok1 and ok2):
        return errore("Una delle due date non è valida: scrivila di nuovo o lasciala vuota.")
    if dal and al and al < dal:
        return errore("La data di fine viene prima di quella di inizio.")
    if una("select count(*) n from sportello_richieste where utente_id=? and stato in ('ricevuta','in_carico','attesa')",
           (g.utente["id"],))["n"] >= MAX_APERTE:
        return errore("Hai già molte richieste aperte: scrivi dentro una di quelle, oppure chiama la sede.", 429)
    file_, err = _controlla_tutti(None, None)
    if err:
        return errore(err)
    adesso, urgente = _ora(), 1 if _vero(j.get("urgente")) else 0
    d = db()
    rid = d.execute("insert into sportello_richieste(utente_id, contatto_id, categoria, uo, testo, data_dal, data_al, urgente, creata, "
                    "aggiornata, aspetta_dal) values(?,?,?,?,?,?,?,?,?,?,?)",
                    (g.utente["id"], g.utente.get("contatto_id"), cat, testo(j, "uo", 80), corpo, dal, al, urgente, adesso, adesso, adesso)).lastrowid
    for x in file_:
        _salva_file(rid, None, x)
    d.commit()
    evento("sportello_richiesta", g.utente.get("contatto_id"), richiesta_id=rid, categoria=cat, urgente="si" if urgente else "no",
           vista=f"sportello/{rid}")
    return jsonify(ok=True, id=rid, n=_conto())


@bp.route("/api/sportello/richieste/<int:rid>")
@accesso
def api_richiesta(rid):
    r = _mia(rid)
    if not r:
        return errore(NON_C_E, 404)
    if not g.team and r["da_leggere"]:
        db().execute("update sportello_richieste set da_leggere=0 where id=?", (rid,))
        db().commit()
    return jsonify(n=_conto(), **_dettaglio(r, g.team))


@bp.route("/api/sportello/richieste/<int:rid>/messaggi", methods=["POST"])
@accesso
def api_messaggio(rid):
    """Il socio risponde nella sua richiesta; il team risponde al socio oppure lascia una nota interna."""
    r = _mia(rid)
    if not r:
        return errore(NON_C_E, 404)
    j = _json()
    corpo, interna = _lungo(j, "testo", 6000), bool(g.team and _vero(j.get("interna")))
    file_, err = _controlla_tutti(None, None)
    if err:
        return errore(err)
    if not corpo and not file_:
        return errore("Il messaggio è vuoto: scrivi qualcosa prima di inviare.")
    if not g.team and r["stato"] not in APERTI:
        return errore("Questa richiesta è chiusa. Se il problema continua, aprine una nuova: la sede la collega a questa.", 409)
    adesso, d = _ora(), db()
    mid = d.execute("insert into sportello_messaggi(richiesta_id, autore_id, autore, da_team, interna, testo, creato) values(?,?,?,?,?,?,?)",
                    (rid, g.utente["id"], g.utente["nome"], 1 if g.team else 0, 1 if interna else 0, corpo or "(allegato)", adesso)).lastrowid
    for x in file_:
        _salva_file(rid, mid, x)
    if not g.team:
        d.execute("update sportello_richieste set aggiornata=?, stato=case when stato='attesa' then 'in_carico' else stato end, "
                  "aspetta_dal=case when aspetta_team=1 then aspetta_dal else ? end, aspetta_team=1 where id=?", (adesso, adesso, rid))
    elif not interna:
        stato = "attesa" if _vero(j.get("attendo")) and r["stato"] in APERTI else "in_carico" if r["stato"] == "ricevuta" else r["stato"]
        d.execute("update sportello_richieste set aggiornata=?, stato=?, aspetta_team=0, da_leggere=da_leggere+1, "
                  "prima_risposta_il=coalesce(prima_risposta_il, ?), assegnata_a=coalesce(assegnata_a, ?) where id=?",
                  (adesso, stato, adesso, g.utente["id"], rid))
    d.commit()
    if g.team and not interna:
        # nell'evento solo il titolo fisso: il testo della risposta resta nello sportello
        evento("sportello_risposta", r["contatto_id"], richiesta_id=rid, titolo=TITOLO_RISPOSTA, utente_id=r["utente_id"], vista=f"sportello/{rid}")
    return jsonify(ok=True, id=mid, n=_conto(), **_dettaglio(_richiesta(rid), g.team))


@bp.route("/api/sportello/richieste/<int:rid>/allegati", methods=["POST"])
@accesso
def api_allega(rid):
    """Un file per volta, dopo aver creato la richiesta o il messaggio (così anche cinque file grandi passano)."""
    r = _mia(rid)
    if not r:
        return errore(NON_C_E, 404)
    mid = testo(request.form, "messaggio_id", 12)
    mid = int(mid) if mid.isdigit() else None
    if mid is not None:
        m = una("select * from sportello_messaggi where id=? and richiesta_id=?", (mid, rid))
        if not m or m["autore_id"] != g.utente["id"]:
            return errore("Il messaggio a cui allegare il file non c'è.", 404)
    elif g.team or r["utente_id"] != g.utente["id"]:
        return errore("Alla richiesta iniziale può allegare solo chi l'ha scritta.", 403)
    if not g.team and r["stato"] not in APERTI:
        return errore("Questa richiesta è chiusa: non si possono aggiungere allegati.", 409)
    file_, err = _controlla_tutti(rid, mid)
    if err:
        return errore(err)
    if not file_:
        return errore("Scegli un file da allegare.")
    ids = [_salva_file(rid, mid, x) for x in file_]
    db().commit()
    return jsonify(ok=True, ids=ids)


@bp.route("/api/sportello/allegati/<int:aid>")
@accesso
def api_allegato(aid):
    a = una("select a.*, coalesce(m.interna,0) interna from sportello_allegati a left join sportello_messaggi m on m.id=a.messaggio_id where a.id=?", (aid,))
    r = a and _mia(a["richiesta_id"])
    percorso = a and os.path.join(CARTELLA, os.path.basename(a["disco"]))
    if not r or (a["interna"] and not g.team) or not os.path.isfile(percorso):
        return errore("Questo allegato non c'è.", 404)
    tipi = {"pdf": "application/pdf", "jpg": "image/jpeg", "png": "image/png"}
    return send_file(percorso, mimetype=tipi.get(a["tipo"], "application/octet-stream"), download_name=a["nome"],
                     as_attachment=request.args.get("scarica") == "1", max_age=0)


def _giorno(t):
    return f"{t[8:10]}/{t[5:7]}/{t[0:4]}" + (f" ore {t[11:16]}" if len(t or "") > 10 else "") if t else ""


@bp.route("/api/sportello/richieste/<int:rid>/testo")
@accesso
def api_testo(rid):
    """La richiesta come file di testo: quello che ha scritto il socio e le risposte ricevute. Mai le note interne."""
    r = _mia(rid)
    if not r:
        return errore(NON_C_E, 404)
    d = _dettaglio(r, False)["richiesta"]
    chi = (una("select nome from utenti where id=?", (r["utente_id"],)) or {}).get("nome", "")
    L = [f"{imp('nome_sede')} — Sportello", f"Richiesta n. {r['id']} di {chi}", "",
         f"Categoria: {r['categoria']}", f"Scritta il: {_giorno(r['creata'])}", f"Stato: {STATI.get(r['stato'], r['stato'])}"]
    if r["uo"]:
        L.append(f"Unità operativa: {r['uo']}")
    if r["data_dal"] or r["data_al"]:
        L.append("Periodo: " + " – ".join(_giorno(x) for x in (r["data_dal"], r["data_al"]) if x))
    if r["urgente"]:
        L.append("Segnata come urgente")
    L += ["", "CHE COSA È SUCCESSO", r["testo"], ""]
    if d["allegati"]:
        L += ["Allegati: " + ", ".join(a["nome"] for a in d["allegati"]), ""]
    for m in d["messaggi"]:
        L += [f"--- {m['autore'] if m['da_team'] else chi}{' (sede)' if m['da_team'] else ''}, {_giorno(m['creato'])}", m["testo"]]
        if m["allegati"]:
            L.append("Allegati: " + ", ".join(a["nome"] for a in m["allegati"]))
        L.append("")
    if r["stato"] not in APERTI:
        L += [f"CHIUSA il {_giorno(r['chiusa_il'] or '')}: {ESITI.get(r['esito'], '')}", r["nota_chiusura"] or ""]
    return Response("\r\n".join(L).replace("\n", "\r\n").replace("\r\r\n", "\r\n"), mimetype="text/plain; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="richiesta-sportello-{r["id"]}.txt"'})


# ---------------------------------------------------------------- il team gestisce

@bp.route("/api/sportello/richieste/<int:rid>/gestione", methods=["POST"])
@solo_team
def api_gestione(rid):
    """Stato, assegnazione, urgenza, categoria e scheda contatto collegata: si manda solo quello che cambia."""
    r, j = _richiesta(rid), _json()
    if not r:
        return errore(NON_C_E, 404)
    v, adesso, novita = {}, _ora(), False
    if "stato" in j:
        s = j.get("stato")
        if s not in APERTI:
            return errore("Per chiudere una richiesta usa «Chiudi», che chiede l'esito. Qui si sceglie fra ricevuta, presa in carico e in attesa.")
        if s != r["stato"]:
            v["stato"], novita = s, True
            if r["stato"] not in APERTI:      # riapertura
                v.update(esito=None, chiusa_il=None, aspetta_team=1, aspetta_dal=adesso)
            elif s == "attesa":
                v["aspetta_team"] = 0
            if s == "in_carico" and not r["assegnata_a"] and "assegnata_a" not in j:
                v["assegnata_a"] = g.utente["id"]
    if "assegnata_a" in j:
        a = j.get("assegnata_a")
        if a in ("", None, 0, "0"):
            v["assegnata_a"] = None
        elif str(a).isdigit() and una("select 1 from utenti where id=? and ruolo in ('admin','team') and attivo=1", (int(a),)):
            v["assegnata_a"] = int(a)
        else:
            return errore("Una richiesta si assegna solo a una persona del team.")
    if "urgente" in j:
        v["urgente"] = 1 if _vero(j.get("urgente")) else 0
    if "categoria" in j:
        if testo(j, "categoria", 60) not in categorie():
            return errore("Scegli una categoria dall'elenco.")
        v["categoria"] = testo(j, "categoria", 60)
    if "contatto_id" in j:
        c = j.get("contatto_id")
        if c in ("", None, 0, "0"):
            v["contatto_id"] = None
        elif str(c).isdigit() and una("select 1 from contatti where id=?", (int(c),)):
            v["contatto_id"] = int(c)
        else:
            return errore("La scheda contatto scelta non esiste più: cercala di nuovo.")
    if v:
        v["aggiornata"] = adesso
        sql = ", ".join(k + "=?" for k in v) + (", da_leggere=da_leggere+1" if novita else "")
        db().execute(f"update sportello_richieste set {sql} where id=?", list(v.values()) + [rid])
        db().commit()
        if "contatto_id" in v and v["contatto_id"] != r["contatto_id"]:
            # la cronologia segue la scheda: gli eventi di questa richiesta passano alla scheda nuova (o restano senza)
            db().execute("update eventi set contatto_id=? where nome like 'sportello\\_%' escape '\\' and json_extract(dati,'$.richiesta_id')=?",
                         (v["contatto_id"], rid))
            db().commit()
    return jsonify(ok=True, n=_conto(), **_dettaglio(_richiesta(rid), True))


@bp.route("/api/sportello/richieste/<int:rid>/chiudi", methods=["POST"])
@solo_team
def api_chiudi(rid):
    r, j = _richiesta(rid), _json()
    if not r:
        return errore(NON_C_E, 404)
    esito, nota = j.get("esito"), _lungo(j, "nota", 600)
    if esito not in ESITI:
        return errore("Scegli com'è finita: risolta, non risolvibile oppure inoltrata.")
    if r["stato"] not in APERTI:
        return errore("Questa richiesta è già chiusa.", 409)
    adesso = _ora()
    db().execute("update sportello_richieste set stato=?, esito=?, nota_chiusura=?, chiusa_il=?, aggiornata=?, aspetta_team=0, "
                 "da_leggere=da_leggere+1, assegnata_a=coalesce(assegnata_a, ?) where id=?",
                 ("risolta" if esito == "risolta" else "chiusa", esito, nota, adesso, adesso, g.utente["id"], rid))
    db().commit()
    evento("sportello_chiusa", r["contatto_id"], richiesta_id=rid, esito=esito, categoria=r["categoria"], utente_id=r["utente_id"],
           vista=f"sportello/{rid}")
    return jsonify(ok=True, n=_conto(), **_dettaglio(_richiesta(rid), True))


@bp.route("/api/sportello/richieste/<int:rid>/attivita", methods=["POST"])
@solo_team
def api_attivita(rid):
    """Trasforma la richiesta in un'attività del team (modulo Contatti). Nel titolo non entra il testo della richiesta."""
    r, j = _richiesta(rid), _json()
    if not r:
        return errore(NON_C_E, 404)
    if not _ha_contatti():
        return errore("Le attività del team stanno nel modulo Contatti, che qui non è installato.", 409)
    titolo = testo(j, "titolo", 160) or f"Sportello: seguire la richiesta n. {rid} ({r['categoria']})"
    try:
        esito = nucleo.AZIONI["attivita"]["f"](r["contatto_id"], dict(titolo=titolo, giorni=testo(j, "giorni", 3) or "3",
                                                                    assegnata_a=str(j.get("assegnata_a") or r["assegnata_a"] or g.utente["id"])), {})
    except Exception:
        return errore("L'attività non è stata creata: riprova, oppure creala a mano dalla sezione Attività.", 500)
    db().execute("update sportello_richieste set attivita_il=? where id=?", (_ora(), rid))
    db().commit()
    return jsonify(ok=True, esito=esito, **_dettaglio(_richiesta(rid), True))


@bp.route("/api/sportello/richieste/<int:rid>", methods=["DELETE"])
@solo_team
def api_elimina(rid):
    """Cancellazione definitiva, su richiesta del socio: via la richiesta, i messaggi, i file dal disco e le righe di cronologia."""
    r = _richiesta(rid)
    if not r:
        return errore(NON_C_E, 404)
    d = db()
    dischi = [a["disco"] for a in righe("select disco from sportello_allegati where richiesta_id=?", (rid,))]
    d.execute("delete from sportello_allegati where richiesta_id=?", (rid,))
    d.execute("delete from sportello_messaggi where richiesta_id=?", (rid,))
    d.execute("delete from sportello_richieste where id=?", (rid,))
    d.execute("delete from eventi where nome like 'sportello\\_%' escape '\\' and json_extract(dati,'$.richiesta_id')=?", (rid,))
    d.commit()
    _cancella_file(dischi)
    registro("sportello: eliminata definitivamente una richiesta", f"n. {rid}, {len(dischi)} allegati")
    return jsonify(ok=True, n=_conto())


@bp.route("/api/sportello/contatti")
@solo_team
def api_contatti():
    """Ricerca veloce per collegare la richiesta a una scheda contatto."""
    q = testo(request.args, "q", 60).lower()
    if len(q) < 2:
        return jsonify(contatti=[])
    like = f"%{q}%"
    return jsonify(contatti=righe(
        "select id, nome, cognome, uo, email from contatti where lower(nome || ' ' || cognome) like ? or lower(cognome || ' ' || nome) like ? "
        "or lower(coalesce(email,'')) like ? or lower(coalesce(matricola,'')) like ? order by cognome, nome limit 10", (like, like, like, like)))


# ---------------------------------------------------------------- impostazioni: categorie, risposte pronte, telefono

def _impostazioni():
    return dict(categorie=categorie(tutte=True), pronte=righe("select id, titolo, testo from sportello_pronte order by ordine, id"),
                telefono=imp("sportello_telefono"), orari=imp("sportello_orari"))


@bp.route("/api/sportello/impostazioni", methods=["GET", "POST"])
@solo_team
def api_impostazioni():
    if request.method == "POST":
        j, d = _json(), db()
        if "telefono" in j:
            metti_imp("sportello_telefono", testo(j, "telefono", 40))
        if "orari" in j:
            metti_imp("sportello_orari", testo(j, "orari", 160))
        if isinstance(j.get("categorie"), list):
            visti, pulite = set(), []
            for c in j["categorie"][:40]:
                nome = testo(c, "nome", 60) if isinstance(c, dict) else ""
                if not nome or nome.lower() in visti:
                    continue
                visti.add(nome.lower())
                pulite.append((c.get("id") if str(c.get("id") or "").isdigit() else None, nome, 0 if c.get("attiva") in (False, 0, "0") else 1))
            if not any(a for _, _, a in pulite):
                return errore("Serve almeno una categoria attiva, altrimenti i soci non possono scrivere.")
            _semina()
            vecchie = {r["id"]: r["nome"] for r in righe("select id, nome from sportello_categorie")}
            # prima si liberano i nomi (sono unici), poi si riscrive l'elenco nell'ordine ricevuto
            d.execute("update sportello_categorie set nome='~' || id")
            tenute, rinominate = set(), []
            for i, (cid, nome, attiva) in enumerate(pulite):
                if cid and int(cid) in vecchie:
                    d.execute("update sportello_categorie set nome=?, ordine=?, attiva=? where id=?", (nome, i, attiva, int(cid)))
                    tenute.add(int(cid))
                    if vecchie[int(cid)] != nome:
                        rinominate.append((int(cid), vecchie[int(cid)], nome))
                else:
                    tenute.add(d.execute("insert into sportello_categorie(nome, ordine, attiva) values(?,?,?)", (nome, i, attiva)).lastrowid)
            # le richieste già scritte seguono il nome nuovo; in due passi, così anche uno scambio di nomi va a posto
            for cid, vecchio, _nuovo in rinominate:
                d.execute("update sportello_richieste set categoria=? where categoria=?", (f"~{cid}~", vecchio))
            for cid, _vecchio, nuovo in rinominate:
                d.execute("update sportello_richieste set categoria=? where categoria=?", (nuovo, f"~{cid}~"))
            d.execute(f"delete from sportello_categorie where id not in ({','.join('?' * len(tenute))})", list(tenute))
            d.commit()
        if isinstance(j.get("pronta"), dict):
            p = j["pronta"]
            titolo, corpo = testo(p, "titolo", 80), _lungo(p, "testo", 2000)
            if p.get("elimina") and str(p.get("id") or "").isdigit():
                d.execute("delete from sportello_pronte where id=?", (int(p["id"]),))
            elif not titolo or not corpo:
                return errore("A una risposta pronta servono un titolo e un testo.")
            elif str(p.get("id") or "").isdigit():
                d.execute("update sportello_pronte set titolo=?, testo=? where id=?", (titolo, corpo, int(p["id"])))
            else:
                d.execute("insert into sportello_pronte(titolo, testo, ordine) values(?,?,(select coalesce(max(ordine),0)+1 from sportello_pronte))",
                          (titolo, corpo))
            d.commit()
        registro("sportello: impostazioni", ", ".join(k for k in j if k in ("telefono", "orari", "categorie", "pronta")))
    return jsonify(ok=True, **_impostazioni())


# ---------------------------------------------------------------- esportazione senza i testi

def _cella(v):
    v = "" if v is None else str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


@bp.route("/api/sportello/esporta.csv")
@solo_team
def api_esporta():
    dove, par = _filtri(request.args)
    rr = righe("select r.*, coalesce(u.nome,'') chi, coalesce(t.nome,'') assegnata_nome, "
               "(select count(*) from sportello_messaggi m where m.richiesta_id=r.id and m.interna=0) messaggi, "
               f"(select count(*) from sportello_allegati a where a.richiesta_id=r.id) allegati {DA}{dove} order by r.id", par)
    b = io.StringIO()
    w = csv.writer(b, delimiter=";", lineterminator="\r\n")
    w.writerow(["Numero", "Scritta il", "Persona", "Categoria", "Unità operativa", "Urgente", "Stato", "Assegnata a", "Prima risposta il",
                "Ore alla prima risposta", "Chiusa il", "Esito", "Messaggi", "Allegati"])
    for r in rr:
        ore = ""
        if r["prima_risposta_il"]:
            ore = str(round((datetime.fromisoformat(r["prima_risposta_il"]) - datetime.fromisoformat(r["creata"])).total_seconds() / 3600, 1)).replace(".", ",")
        w.writerow([_cella(x) for x in (r["id"], r["creata"].replace("T", " "), r["chi"], r["categoria"], r["uo"], "sì" if r["urgente"] else "no",
                                        STATI.get(r["stato"], r["stato"]), r["assegnata_nome"], (r["prima_risposta_il"] or "").replace("T", " "), ore,
                                        (r["chiusa_il"] or "").replace("T", " "), ESITI.get(r["esito"], ""), r["messaggi"], r["allegati"])])
    registro("sportello: esportato l'elenco delle richieste", f"{len(rr)} righe, senza i testi")
    return Response("﻿" + b.getvalue(), mimetype="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="sportello-{_ora()[:10]}.csv"'})


# ---------------------------------------------------------------- quadro d'insieme: solo conteggi, mai i piccoli numeri

def _proteggi(m, tot_righe):
    """m: matrice di conteggi. -> matrice dove i valori da 1 a SOGLIA-1 diventano None (nascosti).
    Se in una riga o in una colonna resta nascosta una sola casella, la si ricaverebbe per differenza dal totale:
    in quel caso si nasconde anche la casella più piccola fra le altre."""
    R, C = len(m), len(m[0]) if m else 0
    nasc = [[0 < m[i][j] < SOGLIA for j in range(C)] for i in range(R)]
    tot_colonne = [sum(m[i][j] for i in range(R)) for j in range(C)]
    cambiato = True
    while cambiato:
        cambiato = False
        for i in range(R):
            if sum(nasc[i]) == 1 and tot_righe[i] >= SOGLIA:
                altre = [j for j in range(C) if not nasc[i][j] and m[i][j] > 0]
                if altre:
                    nasc[i][min(altre, key=lambda j: m[i][j])] = True
                    cambiato = True
        for j in range(C):
            if sum(nasc[i][j] for i in range(R)) == 1 and tot_colonne[j] >= SOGLIA:
                altre = [i for i in range(R) if not nasc[i][j] and m[i][j] > 0]
                if altre:
                    nasc[min(altre, key=lambda i: m[i][j])][j] = True
                    cambiato = True
    return [[None if nasc[i][j] else m[i][j] for j in range(C)] for i in range(R)]


def _tabella(rr, chiave, periodi, altre):
    """Righe = valori di `chiave`, colonne = periodi. Le righe con meno di SOGLIA richieste in tutto finiscono insieme in `altre`."""
    conti = {}
    for r in rr:
        conti.setdefault(r[chiave], {}).setdefault(r["periodo"], 0)
        conti[r[chiave]][r["periodo"]] += 1
    grandi = {k: v for k, v in conti.items() if sum(v.values()) >= SOGLIA}
    piccole = {k: v for k, v in conti.items() if k not in grandi}
    nomi = sorted(grandi, key=lambda k: (-sum(grandi[k].values()), k.lower()))
    m = [[grandi[k].get(p, 0) for p in periodi] for k in nomi]
    if piccole:
        nomi.append(altre)
        m.append([sum(v.get(p, 0) for v in piccole.values()) for p in periodi])
    totali = [sum(r) for r in m]
    return [dict(nome=n, valori=v, totale=t if t >= SOGLIA or t == 0 else None, raggruppata=n == altre and bool(piccole))
            for n, v, t in zip(nomi, _proteggi(m, totali), totali)]


def _quadro(mesi, passo):
    oggi_ = _adesso().date()
    y, mth = oggi_.year, oggi_.month
    elenco = []
    for _ in range(mesi):
        elenco.append(f"{y:04d}-{mth:02d}")
        y, mth = (y, mth - 1) if mth > 1 else (y - 1, 12)
    elenco.reverse()

    def periodo(ym):
        return ym if passo == "mese" else f"{ym[:4]}-T{(int(ym[5:7]) - 1) // 3 + 1}"
    periodi = list(dict.fromkeys(periodo(x) for x in elenco))
    rr = righe("select categoria, coalesce(nullif(trim(uo),''),'Non indicata') uo, substr(creata,1,7) mese, stato, esito from sportello_richieste "
               "where substr(creata,1,7)>=?", (elenco[0],))
    for r in rr:
        r["periodo"] = periodo(r["mese"])
    per_periodo = [sum(1 for r in rr if r["periodo"] == p) for p in periodi]
    esiti = {k: sum(1 for r in rr if r["esito"] == k) for k in ESITI}
    aperte = sum(1 for r in rr if r["stato"] in APERTI)

    def visibile(n):
        return n if n == 0 or n >= SOGLIA else None
    return dict(periodi=periodi, passo=passo, mesi=mesi, soglia=SOGLIA, totale=visibile(len(rr)),
                per_periodo=[visibile(n) for n in per_periodo],
                categorie=_tabella(rr, "categoria", periodi, "Altre categorie"),
                uo=_tabella(rr, "uo", periodi, "Altre unità operative"),
                esiti=[dict(nome=ESITI[k], n=visibile(n)) for k, n in esiti.items()] + [dict(nome="Ancora aperte", n=visibile(aperte))])


@bp.route("/api/sportello/quadro")
@solo_team
def api_quadro():
    mesi = testo(request.args, "mesi", 3)
    mesi = int(mesi) if mesi.isdigit() and int(mesi) in (3, 6, 12, 24) else 12
    return jsonify(_quadro(mesi, "trimestre" if request.args.get("passo") == "trimestre" else "mese"))


# ---------------------------------------------------------------- cruscotto

def _durata(ore):
    if ore < 1:
        return "meno di 1 ora"
    if ore < 48:
        return f"{round(ore)} ore"
    return f"{str(round(ore / 24, 1)).replace('.', ',').replace(',0', '')} giorni"


@riquadro
def _riquadri():
    limite = (_adesso() - timedelta(days=GIORNI_SENZA_RISPOSTA)).isoformat(timespec="seconds")
    c = una("select coalesce(sum(stato in ('ricevuta','in_carico','attesa')),0) aperte, "
            "coalesce(sum(urgente=1 and stato in ('ricevuta','in_carico','attesa')),0) urgenti, "
            "coalesce(sum(aspetta_team=1 and stato in ('ricevuta','in_carico') and aspetta_dal<=?),0) ferme, "
            "coalesce(sum(stato in ('risolta','chiusa')),0) chiuse from sportello_richieste", (limite,))
    tempi = [(datetime.fromisoformat(r["prima_risposta_il"]) - datetime.fromisoformat(r["creata"])).total_seconds() / 3600
             for r in righe("select creata, prima_risposta_il from sportello_richieste where stato in ('risolta','chiusa') and prima_risposta_il is not null")]
    if c["chiuse"] >= 5 and tempi:
        media = dict(titolo="Tempo medio di prima risposta", valore=_durata(sum(tempi) / len(tempi)), nota=f"su {len(tempi)} richieste chiuse", vista="sportello")
    else:
        media = dict(titolo="Tempo medio di prima risposta", valore="—", nota="Si calcola quando ci sono almeno 5 richieste chiuse", vista="sportello")
    return [dict(titolo="Richieste aperte allo sportello", valore=c["aperte"], vista="sportello",
                 nota=("1 urgente" if c["urgenti"] == 1 else f"{c['urgenti']} urgenti") if c["urgenti"] else ""),
            dict(titolo=f"Senza risposta da più di {GIORNI_SENZA_RISPOSTA} giorni", valore=c["ferme"], vista="sportello",
                 nota="richieste che aspettano il team" if c["ferme"] else "nessuna richiesta ferma", tono="attenzione" if c["ferme"] else ""),
            media]
