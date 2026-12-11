"""Appuntamenti — un socio prenota un colloquio con un delegato; il team tiene le disponibilità e l'agenda.

Gli orari sono sempre quelli di Roma, scritti come data e ora «di muro» (2026-03-29 e 09:30), senza fuso e mai in UTC.
Solo due conti passano dal tempo reale: il preavviso minimo (che il fine settimana del cambio dell'ora non deve
sbagliare di un'ora) e il timbro DTSTAMP dei file .ics, che lo standard vuole in UTC.
Un posto non si prenota due volte: c'è un indice unico e la prenotazione avviene dentro una transazione che blocca le scritture.
"""
import json
import re
import secrets
import sqlite3
import time
from datetime import date, datetime, timedelta, timezone

from flask import Blueprint, Response, g, jsonify, request

import nucleo
from nucleo import (accesso, db, errore, evento, imp, innesco, metti_imp, registro, righe, riquadro, schema, solo_team, testo, una)

bp = Blueprint("appuntamenti", __name__)
nucleo.area("appuntamenti", "Appuntamenti")

FUSO = "Europe/Rome"
DURATE = (15, 20, 30, 45, 60)
MODI = {"presenza": "Di persona", "telefonata": "Telefonata", "videochiamata": "Videochiamata"}
GIORNI = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]
STATI = {"prenotato": "Prenotato", "svolto": "Svolto", "mancato": "Non si è presentato", "annullato": "Annullato"}
CATEGORIE = ["Turni e orario", "Ferie e permessi", "Busta paga", "Mobilità e trasferimenti", "Disciplinare", "Salute e sicurezza",
             "Contratto", "Altro"]
# chiave -> (valore di partenza, minimo, massimo)
REGOLE = {"preavviso_ore": (12, 0, 240), "giorni_avanti": (30, 1, 180), "max_mese": (2, 0, 31), "disdetta_ore": (12, 0, 240)}
ORA = re.compile(r"([01]\d|2[0-3]):[0-5]\d")
OCCUPATO = "Questo orario è appena stato preso da un'altra persona: scegline un altro."

schema("""
create table if not exists appuntamenti_finestre(id integer primary key, delegato_id int not null, giorno int not null, dalle text not null,
  alle text not null, durata int not null default 30, modo text not null default 'presenza', luogo text not null default '',
  link text not null default '', attiva int not null default 1);
create index if not exists appuntamenti_finestre_delegato on appuntamenti_finestre(delegato_id, giorno);
create table if not exists appuntamenti_eccezioni(id integer primary key, delegato_id int not null, data text not null,
  tipo text not null default 'chiuso', dalle text, alle text, durata int, modo text, luogo text not null default '',
  link text not null default '', nota text not null default '');
create index if not exists appuntamenti_eccezioni_delegato on appuntamenti_eccezioni(delegato_id, data);
create table if not exists appuntamenti(id integer primary key, delegato_id int not null, data text not null, ora text not null,
  fine text not null, durata int not null, modo text not null default 'presenza', luogo text not null default '', link text not null default '',
  utente_id int, contatto_id int, categoria text not null default '', nota text not null default '', stato text not null default 'prenotato',
  motivo text not null default '', annullato_da text, note_team text not null default '', origine text not null default 'socio',
  uid text not null, seq int not null default 0, creato text not null, aggiornato text not null);
create unique index if not exists appuntamenti_posto on appuntamenti(delegato_id, data, ora) where stato<>'annullato';
create index if not exists appuntamenti_giorno on appuntamenti(data, delegato_id);
create index if not exists appuntamenti_utente on appuntamenti(utente_id, data);
create table if not exists appuntamenti_feed(delegato_id int primary key, token text unique not null, creato text not null);
""")

innesco("appuntamento_prenotato", "Appuntamento prenotato con un delegato", ["categoria", "modo"])
innesco("appuntamento_spostato", "Appuntamento spostato a un altro orario")
innesco("appuntamento_annullato", "Appuntamento annullato", ["da"])
innesco("appuntamento_svolto", "Appuntamento svolto", ["categoria"])
innesco("appuntamento_mancato", "La persona non si è presentata all'appuntamento")


# ---------------------------------------------------------------- tempo: sempre l'ora di Roma

def _zona():
    from zoneinfo import ZoneInfo
    return ZoneInfo(FUSO)


def _adesso():
    """Adesso a Roma, senza fuso. Un punto solo: le prove lo sostituiscono."""
    try:
        return datetime.now(_zona()).replace(tzinfo=None, microsecond=0)
    except Exception:
        return datetime.now().replace(microsecond=0)


def _ora_iso():
    return _adesso().isoformat(timespec="seconds")


def _utc(dt):
    """Un'ora di Roma (senza fuso) portata sul tempo reale: serve solo per misurare le distanze."""
    try:
        return dt.replace(tzinfo=_zona()).astimezone(timezone.utc)
    except Exception:
        return dt.replace(tzinfo=timezone.utc)


def _esiste(dt):
    """False per le ore che non ci sono: la notte in cui si passa all'ora legale dalle 2 alle 3."""
    try:
        return _utc(dt).astimezone(_zona()).replace(tzinfo=None) == dt
    except Exception:
        return True


def _ore_reali(da, a):
    return (_utc(a) - _utc(da)).total_seconds() / 3600


def _minuti(hhmm):
    return int(hhmm[:2]) * 60 + int(hhmm[3:5])


def _hhmm(n):
    return f"{n // 60:02d}:{n % 60:02d}"


def _quando(data, ora):
    return datetime.fromisoformat(f"{data}T{ora}")


def _data_valida(s):
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s or ""):
            return None
        return date.fromisoformat(s)
    except ValueError:
        return None


def _giorno_frase(data, ora=""):
    d = date.fromisoformat(data)
    return f"{GIORNI[d.weekday()]} {d.day} {MESI[d.month - 1]}" + (f" alle {ora}" if ora else "")


def _json():
    j = request.get_json(silent=True)
    return j if isinstance(j, dict) else {}


def _lungo(j, campo, n):
    t = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str((j or {}).get(campo) or "")).replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"\n{3,}", "\n\n", t).strip()[:n]


# ---------------------------------------------------------------- regole e categorie

def _regola(chiave):
    pred, minimo, massimo = REGOLE[chiave]
    try:
        return min(massimo, max(minimo, int(imp("appuntamenti_" + chiave))))
    except (TypeError, ValueError):
        return pred


def _regole():
    return {k: _regola(k) for k in REGOLE}


def _categorie():
    """Le stesse dello Sportello, se quel modulo c'è; altrimenti un elenco proprio che il team può cambiare. -> (lista, da_sportello)"""
    try:
        from moduli import sportello
        c = sportello.categorie()
        if c:
            return c, True
    except Exception:
        pass
    try:
        c = [str(x)[:60] for x in json.loads(imp("appuntamenti_categorie") or "[]") if str(x).strip()]
    except ValueError:
        c = []
    return c or CATEGORIE, False


def _team():
    return righe("select id, nome from utenti where ruolo in ('admin','team') and attivo=1 order by nome collate nocase")


def _delegato(did):
    return una("select id, nome from utenti where id=? and ruolo in ('admin','team') and attivo=1", (did,))


def _delegati_aperti():
    """I delegati che un socio può scegliere: quelli con almeno una fascia attiva o un'apertura straordinaria in arrivo."""
    return righe("select id, nome from utenti u where ruolo in ('admin','team') and attivo=1 and (exists(select 1 from appuntamenti_finestre f "
                 "where f.delegato_id=u.id and f.attiva=1) or exists(select 1 from appuntamenti_eccezioni e where e.delegato_id=u.id "
                 "and e.tipo='apertura' and e.data>=?)) order by nome collate nocase", (_adesso().date().isoformat(),))


# ---------------------------------------------------------------- posti liberi

def _posti_del_giorno(giorno, finestre, eccezioni):
    """Tutti i posti che le fasce di un delegato generano in un giorno, prima di togliere quelli occupati o passati."""
    iso = giorno.isoformat()
    ecc = [e for e in eccezioni if e["data"] == iso]
    chiuso_tutto = any(e["tipo"] == "chiuso" and not e["dalle"] for e in ecc)
    buchi = [(_minuti(e["dalle"]), _minuti(e["alle"])) for e in ecc if e["tipo"] == "chiuso" and e["dalle"]]
    fasce = [] if chiuso_tutto else [dict(f, extra=False) for f in finestre if f["giorno"] == giorno.weekday() and f["attiva"]]
    fasce += [dict(e, extra=True) for e in ecc if e["tipo"] == "apertura"]
    presi, out = [], []
    for f in sorted(fasce, key=lambda x: (x["extra"], x["dalle"])):
        durata = f["durata"] or 30
        t, fine = _minuti(f["dalle"]), _minuti(f["alle"])
        while t + durata <= fine:
            a, b = t, t + durata
            t = b
            if not f["extra"] and any(a < y and x < b for x, y in buchi):    # le chiusure valgono per le fasce di ogni settimana
                continue
            if any(a < y and x < b for x, y in presi):                        # due fasce sovrapposte non raddoppiano il posto
                continue
            if not _esiste(datetime.combine(giorno, datetime.min.time()) + timedelta(minutes=a)):
                continue
            presi.append((a, b))
            out.append(dict(data=iso, ora=_hhmm(a), fine=_hhmm(b), durata=durata, modo=f["modo"] or "presenza",
                            luogo=f["luogo"] or "", link=f["link"] or ""))
    return sorted(out, key=lambda p: p["ora"])


def _posti(delegati, da, a, escludi=None, con_regole=True):
    """Posti liberi dei delegati fra due date (comprese). Con le regole: mai nel passato, mai sotto il preavviso,
    mai oltre l'orizzonte di prenotazione. `escludi` è l'appuntamento che si sta spostando: il suo posto conta come libero."""
    adesso, regole = _adesso(), _regole()
    if con_regole:
        da = max(da, adesso.date())
        a = min(a, adesso.date() + timedelta(days=regole["giorni_avanti"]))
    if not delegati or a < da:
        return []
    segni = ",".join("?" * len(delegati))
    finestre = righe(f"select * from appuntamenti_finestre where delegato_id in ({segni})", delegati)
    eccezioni = righe(f"select * from appuntamenti_eccezioni where delegato_id in ({segni}) and data between ? and ?",
                      delegati + [da.isoformat(), a.isoformat()])
    occupati = {}
    for x in righe(f"select id, delegato_id, data, ora, fine from appuntamenti where stato<>'annullato' and delegato_id in ({segni}) "
                   "and data between ? and ?", delegati + [da.isoformat(), a.isoformat()]):
        if x["id"] != escludi:
            occupati.setdefault((x["delegato_id"], x["data"]), []).append((_minuti(x["ora"]), _minuti(x["fine"])))
    out, giorno = [], da
    while giorno <= a:
        for did in delegati:
            presi = occupati.get((did, giorno.isoformat()), [])
            for p in _posti_del_giorno(giorno, [f for f in finestre if f["delegato_id"] == did], [e for e in eccezioni if e["delegato_id"] == did]):
                x, y = _minuti(p["ora"]), _minuti(p["fine"])
                if any(x < d2 and c2 < y for c2, d2 in presi):
                    continue
                if con_regole:
                    inizio = _quando(p["data"], p["ora"])
                    if inizio <= adesso or _ore_reali(adesso, inizio) < regole["preavviso_ore"]:
                        continue
                out.append(dict(p, delegato_id=did))
        giorno += timedelta(days=1)
    return out


# ---------------------------------------------------------------- cosa vede chi

def _puo_cambiare(a):
    """Il socio può annullare o spostare finché manca più del tempo di disdetta."""
    if a["stato"] != "prenotato":
        return False
    inizio, adesso = _quando(a["data"], a["ora"]), _adesso()
    return inizio > adesso and _ore_reali(adesso, inizio) >= _regola("disdetta_ore")


def _per_socio(a, nomi=None):
    nome = (nomi or {}).get(a["delegato_id"]) or (una("select nome from utenti where id=?", (a["delegato_id"],)) or {}).get("nome", "")
    return dict(id=a["id"], data=a["data"], ora=a["ora"], fine=a["fine"], durata=a["durata"], modo=a["modo"], luogo=a["luogo"],
                link=a["link"] if a["stato"] == "prenotato" else "", delegato=nome, categoria=a["categoria"], nota=a["nota"],
                stato=a["stato"], motivo=a["motivo"] if a["stato"] == "annullato" else "", annullato_da=a["annullato_da"],
                puo_cambiare=_puo_cambiare(a), passato=_quando(a["data"], a["fine"]) < _adesso())


def _chi(a):
    """Nome della persona per il team: dalla scheda contatto, o dal profilo se la scheda non c'è."""
    c = a.get("contatto_id") and una("select nome, cognome, telefono, email from contatti where id=?", (a["contatto_id"],))
    if c and (c["nome"] or c["cognome"]):
        return dict(nome=f"{c['nome']} {c['cognome']}".strip(), telefono=c["telefono"] or "", email=c["email"] or "")
    u = a.get("utente_id") and una("select nome, email from utenti where id=?", (a["utente_id"],))
    return dict(nome=(u or {}).get("nome") or "Persona non più in archivio", telefono="", email=(u or {}).get("email") or "")


def _per_team(a, nomi):
    out = {k: a[k] for k in ("id", "delegato_id", "data", "ora", "fine", "durata", "modo", "luogo", "link", "contatto_id", "categoria", "nota",
                             "stato", "motivo", "annullato_da", "note_team", "origine", "creato")}
    out.update(delegato=nomi.get(a["delegato_id"], ""), persona=_chi(a), passato=_quando(a["data"], a["ora"]) <= _adesso())
    return out


def _mio(aid):
    """L'appuntamento, se chi è entrato può vederlo: chi l'ha prenotato oppure il team."""
    a = una("select * from appuntamenti where id=?", (aid,))
    if not a or (not g.team and a["utente_id"] != g.utente["id"]):
        return None
    return a


NON_C_E = "Questo appuntamento non c'è: forse è stato eliminato."


def _conto():
    adesso = _adesso()
    if g.team:
        return una("select count(*) n from appuntamenti where delegato_id=? and stato='prenotato' and data=? and ora>=?",
                   (g.utente["id"], adesso.date().isoformat(), adesso.strftime("%H:%M")))["n"]
    return una("select count(*) n from appuntamenti where utente_id=? and stato='prenotato' and (data>? or (data=? and ora>=?))",
               (g.utente["id"], adesso.date().isoformat(), adesso.date().isoformat(), adesso.strftime("%H:%M")))["n"]


@bp.route("/api/appuntamenti/avvio")
@accesso
def api_avvio():
    return jsonify(n=_conto())


@bp.route("/api/appuntamenti")
@accesso
def api_elenco():
    cat, _ = _categorie()
    if g.team:
        return jsonify(team=_team(), io=g.utente["id"], categorie=cat, modi=MODI, stati=STATI, regole=_regole(), n=_conto())
    nomi = {u["id"]: u["nome"] for u in righe("select id, nome from utenti")}
    miei = [_per_socio(a, nomi) for a in righe("select * from appuntamenti where utente_id=? order by data desc, ora desc limit 60", (g.utente["id"],))]
    return jsonify(delegati=_delegati_aperti(), categorie=cat, modi=MODI, regole=_regole(), n=_conto(),
                   prossimi=sorted([a for a in miei if a["stato"] == "prenotato" and not a["passato"]], key=lambda a: (a["data"], a["ora"])),
                   passati=[a for a in miei if a["stato"] != "prenotato" or a["passato"]][:20])


@bp.route("/api/appuntamenti/posti")
@accesso
def api_posti():
    """Posti liberi delle prossime settimane, giorno per giorno. delegato=0: «il primo disponibile» fra tutti."""
    aperti = _delegati_aperti()
    nomi = {u["id"]: u["nome"] for u in aperti}
    did = testo(request.args, "delegato", 10)
    if did.isdigit() and int(did):
        if int(did) not in nomi:
            return errore("Questo delegato al momento non riceve su appuntamento: scegline un altro.", 404)
        delegati = [int(did)]
    else:
        delegati = list(nomi)
    sposta = testo(request.args, "sposta", 10)
    escludi = None
    if sposta.isdigit():
        a = _mio(int(sposta))
        escludi = a["id"] if a else None
    adesso = _adesso()
    posti = _posti(delegati, adesso.date(), adesso.date() + timedelta(days=_regola("giorni_avanti")), escludi=escludi)
    carico = {r["delegato_id"]: r["n"] for r in righe("select delegato_id, count(*) n from appuntamenti where stato='prenotato' and data>=? "
                                                     "group by delegato_id", (adesso.date().isoformat(),))}
    giorni = {}
    for p in sorted(posti, key=lambda p: (p["data"], p["ora"], carico.get(p["delegato_id"], 0), nomi.get(p["delegato_id"], ""))):
        del_giorno = giorni.setdefault(p["data"], {})
        if p["ora"] not in del_giorno:         # fra più delegati liberi alla stessa ora si propone il meno carico
            del_giorno[p["ora"]] = dict(ora=p["ora"], fine=p["fine"], durata=p["durata"], modo=p["modo"], luogo=p["luogo"],
                                        delegato_id=p["delegato_id"], delegato=nomi.get(p["delegato_id"], ""))
    return jsonify(giorni=[dict(data=d, posti=list(pp.values())) for d, pp in giorni.items()], regole=_regole(), delegati=aperti, oggi=adesso.date().isoformat())


# ---------------------------------------------------------------- prenotare, spostare, annullare

def _sovrapposto(d, delegato_id, data, ora, fine, escludi=None):
    return d.execute("select 1 from appuntamenti where delegato_id=? and data=? and stato<>'annullato' and ora<? and fine>? and id is not ?",
                     (delegato_id, data, fine, ora, escludi)).fetchone()


def _scegli_posto(delegati, data, ora, escludi=None):
    """Il posto libero a quell'ora fra i delegati indicati (il meno carico per primo) oppure None."""
    giorno = date.fromisoformat(data)
    liberi = [p for p in _posti(delegati, giorno, giorno, escludi=escludi) if p["ora"] == ora]
    if not liberi:
        return None
    carico = {r["delegato_id"]: r["n"] for r in righe("select delegato_id, count(*) n from appuntamenti where stato='prenotato' and data>=? "
                                                     "group by delegato_id", (_adesso().date().isoformat(),))}
    return min(liberi, key=lambda p: (carico.get(p["delegato_id"], 0), p["delegato_id"]))


def _limite_mese(d, utente_id, data, escludi=None):
    """Frase d'errore se la persona ha già raggiunto il massimo di appuntamenti nel mese di `data`, altrimenti None."""
    massimo = _regola("max_mese")
    if not massimo or not utente_id:
        return None
    n = d.execute("select count(*) from appuntamenti where utente_id=? and substr(data,1,7)=? and stato in ('prenotato','svolto','mancato') "
                  "and id is not ?", (utente_id, data[:7], escludi)).fetchone()[0]
    if n >= massimo:
        return (f"A {MESI[int(data[5:7]) - 1]} hai già {'un appuntamento' if n == 1 else str(n) + ' appuntamenti'}: il massimo è {massimo} al mese per persona. "
                "Scegli un giorno del mese dopo, oppure scrivi allo sportello se è urgente.")
    return None


def _delegati_richiesti(j):
    aperti = [u["id"] for u in _delegati_aperti()]
    did = j.get("delegato_id")
    if str(did or "").isdigit() and int(did):
        return [int(did)] if int(did) in aperti else []
    return aperti


@bp.route("/api/appuntamenti/prenota", methods=["POST"])
@accesso
def api_prenota():
    if g.team:
        return errore("Dal profilo del team gli appuntamenti si aggiungono dall'agenda, con «Aggiungi a mano».", 403)
    j = _json()
    data, ora = testo(j, "data", 10), testo(j, "ora", 5)
    cat, _ = _categorie()
    if not _data_valida(data) or not ORA.fullmatch(ora):
        return errore("Scegli un orario dall'elenco dei posti liberi.")
    if testo(j, "categoria", 60) not in cat:
        return errore("Scegli il motivo dell'appuntamento dall'elenco.")
    delegati = _delegati_richiesti(j)
    if not delegati:
        return errore("Questo delegato al momento non riceve su appuntamento: scegline un altro.", 404)
    d, adesso = db(), _ora_iso()
    d.execute("begin immediate")       # da qui nessun altro scrive: il controllo e l'inserimento sono una cosa sola
    try:
        p = _scegli_posto(delegati, data, ora)
        if not p:
            d.rollback()
            return errore(OCCUPATO + " Se l'elenco non è aggiornato, ricarica la pagina.", 409)
        limite = _limite_mese(d, g.utente["id"], data)
        if limite:
            d.rollback()
            return errore(limite, 409)
        if d.execute("select 1 from appuntamenti where utente_id=? and data=? and stato='prenotato' and ora<? and fine>?",
                     (g.utente["id"], data, p["fine"], ora)).fetchone():
            d.rollback()
            return errore("A quell'ora hai già un altro appuntamento: spostalo oppure scegli un orario diverso.", 409)
        aid = d.execute("insert into appuntamenti(delegato_id, data, ora, fine, durata, modo, luogo, link, utente_id, contatto_id, categoria, nota, "
                        "origine, uid, creato, aggiornato) values(?,?,?,?,?,?,?,?,?,?,?,?,'socio',?,?,?)",
                        (p["delegato_id"], data, ora, p["fine"], p["durata"], p["modo"], p["luogo"], p["link"], g.utente["id"],
                         g.utente.get("contatto_id"), testo(j, "categoria", 60), _lungo(j, "nota", 500), secrets.token_hex(12), adesso, adesso)).lastrowid
        d.commit()
    except sqlite3.IntegrityError:
        d.rollback()
        return errore(OCCUPATO, 409)
    except Exception:
        d.rollback()
        raise
    a = _mio(aid)
    nome = (_delegato(a["delegato_id"]) or {}).get("nome", "")
    evento("appuntamento_prenotato", a["contatto_id"], appuntamento_id=aid, data=data, ora=ora, delegato=nome, categoria=a["categoria"],
           modo=a["modo"], titolo=_giorno_frase(data, ora), utente_id=a["utente_id"], vista="appuntamenti")
    return jsonify(ok=True, appuntamento=_per_socio(a), n=_conto())


@bp.route("/api/appuntamenti/<int:aid>/sposta", methods=["POST"])
@accesso
def api_sposta(aid):
    a, j = _mio(aid), _json()
    if not a:
        return errore(NON_C_E, 404)
    data, ora = testo(j, "data", 10), testo(j, "ora", 5)
    if a["stato"] != "prenotato":
        return errore("Si sposta solo un appuntamento ancora in programma.", 409)
    if not g.team and not _puo_cambiare(a):
        return errore(f"Mancano meno di {_regola('disdetta_ore')} ore: per spostarlo chiama la sede.", 409)
    if not _data_valida(data) or not ORA.fullmatch(ora):
        return errore("Scegli il nuovo orario dall'elenco dei posti liberi.")
    delegati = _delegati_richiesti(j) if "delegato_id" in j else [a["delegato_id"]]
    if not delegati:
        return errore("Questo delegato al momento non riceve su appuntamento: scegline un altro.", 404)
    d = db()
    d.execute("begin immediate")
    try:
        p = _scegli_posto(delegati, data, ora, escludi=aid)
        if not p:
            d.rollback()
            return errore(OCCUPATO, 409)
        limite = None if g.team else _limite_mese(d, a["utente_id"], data, escludi=aid)
        if limite:
            d.rollback()
            return errore(limite, 409)
        d.execute("update appuntamenti set delegato_id=?, data=?, ora=?, fine=?, durata=?, modo=?, luogo=?, link=?, seq=seq+1, aggiornato=? where id=?",
                  (p["delegato_id"], data, ora, p["fine"], p["durata"], p["modo"], p["luogo"], p["link"], _ora_iso(), aid))
        d.commit()
    except sqlite3.IntegrityError:
        d.rollback()
        return errore(OCCUPATO, 409)
    except Exception:
        d.rollback()
        raise
    b = _mio(aid)
    evento("appuntamento_spostato", b["contatto_id"], appuntamento_id=aid, data=data, ora=ora, titolo=_giorno_frase(data, ora),
           utente_id=b["utente_id"], vista="appuntamenti")
    nomi = {u["id"]: u["nome"] for u in _team()}
    return jsonify(ok=True, appuntamento=_per_team(b, nomi) if g.team else _per_socio(b), n=_conto())


@bp.route("/api/appuntamenti/<int:aid>/annulla", methods=["POST"])
@accesso
def api_annulla(aid):
    a, j = _mio(aid), _json()
    if not a:
        return errore(NON_C_E, 404)
    motivo = testo(j, "motivo", 200)
    if a["stato"] != "prenotato":
        return errore("Questo appuntamento non è più in programma.", 409)
    if g.team and len(motivo) < 3:
        return errore("Scrivi il motivo in due parole: la persona lo legge nel suo elenco.")
    if not g.team and not _puo_cambiare(a):
        return errore(f"Mancano meno di {_regola('disdetta_ore')} ore: per annullarlo chiama la sede, così il delegato lo sa subito.", 409)
    da = "team" if g.team else "socio"
    db().execute("update appuntamenti set stato='annullato', motivo=?, annullato_da=?, seq=seq+1, aggiornato=? where id=?", (motivo, da, _ora_iso(), aid))
    db().commit()
    evento("appuntamento_annullato", a["contatto_id"], appuntamento_id=aid, da=da, data=a["data"], ora=a["ora"],
           titolo=_giorno_frase(a["data"], a["ora"]), utente_id=a["utente_id"], vista="appuntamenti")
    return jsonify(ok=True, n=_conto())


# ---------------------------------------------------------------- file .ics

FUSO_ICS = ["BEGIN:VTIMEZONE", "TZID:Europe/Rome", "BEGIN:DAYLIGHT", "TZOFFSETFROM:+0100", "TZOFFSETTO:+0200", "TZNAME:CEST",
            "DTSTART:19700329T020000", "RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU", "END:DAYLIGHT", "BEGIN:STANDARD", "TZOFFSETFROM:+0200",
            "TZOFFSETTO:+0100", "TZNAME:CET", "DTSTART:19701025T030000", "RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU", "END:STANDARD", "END:VTIMEZONE"]


def _ics_testo(s):
    return str(s or "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\\n")


def _ics_piega(riga):
    """Le righe lunghe vanno spezzate a 75 ottetti, senza tagliare a metà una lettera accentata."""
    pezzi, corrente, lung = [], "", 0
    for ch in riga:
        n = len(ch.encode("utf-8"))
        if lung + n > (75 if not pezzi else 74):
            pezzi.append(corrente)
            corrente, lung = "", 0
        corrente += ch
        lung += n
    pezzi.append(corrente)
    return "\r\n ".join(pezzi)


def _ics(voci, nome):
    """voci: lista di dict(uid, seq, data, ora, fine, titolo, luogo, descrizione, aggiornato). -> testo del calendario."""
    timbro = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Sede digitale//Appuntamenti//IT", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
         "X-WR-CALNAME:" + _ics_testo(nome), "X-WR-TIMEZONE:" + FUSO] + FUSO_ICS
    for v in voci:
        giorno = v["data"].replace("-", "")
        L += ["BEGIN:VEVENT", f"UID:{v['uid']}@sede-digitale", f"DTSTAMP:{timbro}", f"SEQUENCE:{v.get('seq') or 0}",
              f"DTSTART;TZID={FUSO}:{giorno}T{v['ora'].replace(':', '')}00", f"DTEND;TZID={FUSO}:{giorno}T{v['fine'].replace(':', '')}00",
              "SUMMARY:" + _ics_testo(v["titolo"]), "STATUS:CONFIRMED", "TRANSP:OPAQUE"]
        if v.get("luogo"):
            L.append("LOCATION:" + _ics_testo(v["luogo"]))
        if v.get("descrizione"):
            L.append("DESCRIPTION:" + _ics_testo(v["descrizione"]))
        L.append("END:VEVENT")
    L.append("END:VCALENDAR")
    return "\r\n".join(_ics_piega(x) for x in L) + "\r\n"


def _risposta_ics(corpo, nome_file, scarica=True):
    h = {"Content-Disposition": f'{"attachment" if scarica else "inline"}; filename="{nome_file}"'}
    return Response(corpo, mimetype="text/calendar; charset=utf-8", headers=h)


def _nome_corto(a):
    """Nome e iniziale del cognome: quanto basta al delegato per riconoscere la persona, senza altri dati nel calendario."""
    c = a.get("contatto_id") and una("select nome, cognome from contatti where id=?", (a["contatto_id"],))
    if c and c["nome"]:
        return f"{c['nome'].split(' ')[0]} {c['cognome'][:1].upper() + '.' if c['cognome'] else ''}".strip()
    u = a.get("utente_id") and una("select nome from utenti where id=?", (a["utente_id"],))
    pezzi = ((u or {}).get("nome") or (c or {}).get("cognome") or "Persona").split()
    return pezzi[0] + (f" {pezzi[-1][0].upper()}." if len(pezzi) > 1 else "")


def _ics_agenda(delegato):
    """L'agenda di un delegato per i programmi di calendario: solo nome, iniziale del cognome e categoria."""
    da = (_adesso().date() - timedelta(days=30)).isoformat()
    voci = [dict(uid=a["uid"], seq=a["seq"], data=a["data"], ora=a["ora"], fine=a["fine"], luogo=a["luogo"] if a["modo"] == "presenza" else "",
                 titolo=f"{_nome_corto(a)} · {a['categoria'] or 'Appuntamento'}", descrizione=MODI.get(a["modo"], ""))
            for a in righe("select * from appuntamenti where delegato_id=? and stato in ('prenotato','svolto') and data>=? order by data, ora limit 800",
                           (delegato["id"], da))]
    return _ics(voci, f"Appuntamenti · {delegato['nome']}")


@bp.route("/api/appuntamenti/<int:aid>/ics")
@accesso
def api_ics(aid):
    """«Aggiungi al calendario»: il proprio appuntamento, per il calendario del telefono."""
    a = _mio(aid)
    if not a or a["stato"] == "annullato":
        return errore(NON_C_E, 404)
    nome = (una("select nome from utenti where id=?", (a["delegato_id"],)) or {}).get("nome", "")
    if g.team:
        titolo, descr = f"{_nome_corto(a)} · {a['categoria'] or 'Appuntamento'}", MODI.get(a["modo"], "")
    else:
        titolo = f"Appuntamento con {nome} ({imp('nome_sede')})"
        descr = "\n".join(x for x in (f"Motivo: {a['categoria']}" if a["categoria"] else "", f"Come: {MODI.get(a['modo'], '')}",
                                      f"Collegamento: {a['link']}" if a["link"] else "",
                                      "Per spostarlo o annullarlo apri «Appuntamenti» nella piattaforma.") if x)
    voce = dict(uid=a["uid"], seq=a["seq"], data=a["data"], ora=a["ora"], fine=a["fine"], titolo=titolo, descrizione=descr,
                luogo=a["luogo"] if a["modo"] == "presenza" or g.team else MODI.get(a["modo"], ""))
    return _risposta_ics(_ics([voce], "Appuntamenti"), f"appuntamento-{a['data']}.ics")


@bp.route("/api/appuntamenti/agenda.ics")
@solo_team
def api_agenda_ics():
    did = testo(request.args, "delegato", 10)
    delegato = _delegato(int(did)) if did.isdigit() else _delegato(g.utente["id"])
    if not delegato:
        return errore("Delegato non trovato.", 404)
    return _risposta_ics(_ics_agenda(delegato), f"agenda-{delegato['id']}.ics")


TENTATIVI_FEED = {}


@bp.route("/appuntamenti/feed/<token>.ics")
def feed(token):
    """Indirizzo segreto e personale a cui un programma di calendario si abbona. Sola lettura, senza accesso:
    chi ha l'indirizzo vede l'agenda ridotta di quel delegato, quindi si può rigenerare in ogni momento."""
    ip = nucleo.ip_cliente()
    if nucleo.troppi(TENTATIVI_FEED, ip, 20, 600):
        return Response("Troppi tentativi: riprova fra dieci minuti.\n", status=429, mimetype="text/plain")
    f = len(token) >= 32 and una("select delegato_id from appuntamenti_feed where token=?", (token,))
    delegato = f and _delegato(f["delegato_id"])
    if not delegato:
        TENTATIVI_FEED.setdefault(ip, []).append(time.time())
        return Response("Calendario non trovato: l'indirizzo e' stato rigenerato o non e' completo.\n", status=404, mimetype="text/plain")
    return _risposta_ics(_ics_agenda(delegato), "agenda.ics", scarica=False)


def _feed_url(rigenera=False):
    d = db()
    f = una("select token from appuntamenti_feed where delegato_id=?", (g.utente["id"],))
    if not f or rigenera:
        token = secrets.token_urlsafe(32)
        d.execute("insert into appuntamenti_feed(delegato_id, token, creato) values(?,?,?) on conflict(delegato_id) do update set "
                  "token=excluded.token, creato=excluded.creato", (g.utente["id"], token, _ora_iso()))
        d.commit()
    else:
        token = f["token"]
    return f"{nucleo.indirizzo_base()}/appuntamenti/feed/{token}.ics"


@bp.route("/api/appuntamenti/feed", methods=["GET", "POST"])
@solo_team
def api_feed():
    rigenera = request.method == "POST"
    if rigenera:
        registro("appuntamenti: rigenerato l'indirizzo del calendario personale")
    return jsonify(ok=True, url=_feed_url(rigenera))


# ---------------------------------------------------------------- team: agenda

@bp.route("/api/appuntamenti/agenda")
@solo_team
def api_agenda():
    da = _data_valida(testo(request.args, "da", 10)) or _adesso().date()
    giorni = 7 if request.args.get("giorni") == "7" else 1
    if giorni == 7:
        da -= timedelta(days=da.weekday())
    a = da + timedelta(days=giorni - 1)
    squadra = _team()
    nomi = {u["id"]: u["nome"] for u in righe("select id, nome from utenti")}
    did = testo(request.args, "delegato", 10)
    scelti = [int(did)] if did.isdigit() and int(did) in [u["id"] for u in squadra] else [u["id"] for u in squadra]
    segni = ",".join("?" * len(scelti))
    rr = righe(f"select * from appuntamenti where delegato_id in ({segni}) and data between ? and ? order by data, ora",
               scelti + [da.isoformat(), a.isoformat()])
    liberi = {}
    for p in _posti(scelti, da, a):
        liberi[p["data"]] = liberi.get(p["data"], 0) + 1
    oggi_ = _adesso().date().isoformat()
    elenco = []
    for i in range(giorni):
        iso = (da + timedelta(days=i)).isoformat()
        elenco.append(dict(data=iso, oggi=iso == oggi_, liberi=liberi.get(iso, 0), appuntamenti=[_per_team(x, nomi) for x in rr if x["data"] == iso]))
    cat, _ = _categorie()
    return jsonify(da=da.isoformat(), a=a.isoformat(), giorni=elenco, team=squadra, io=g.utente["id"], oggi=oggi_, categorie=cat,
                   modi=MODI, stati=STATI, n=_conto())


@bp.route("/api/appuntamenti/<int:aid>")
@accesso
def api_uno(aid):
    a = _mio(aid)
    if not a:
        return errore(NON_C_E, 404)
    if g.team:
        return jsonify(appuntamento=_per_team(a, {u["id"]: u["nome"] for u in righe("select id, nome from utenti")}))
    return jsonify(appuntamento=_per_socio(a))


@bp.route("/api/appuntamenti/<int:aid>/esito", methods=["POST"])
@solo_team
def api_esito(aid):
    """Svolto, non presentato (o di nuovo in programma, per correggere) e le note dopo l'incontro, che vede solo il team."""
    a, j = _mio(aid), _json()
    if not a:
        return errore(NON_C_E, 404)
    v, stato = {}, j.get("stato")
    if "note_team" in j:
        v["note_team"] = _lungo(j, "note_team", 3000)
    if stato is not None:
        if stato not in ("prenotato", "svolto", "mancato"):
            return errore("Scegli fra svolto e non presentato.")
        if a["stato"] == "annullato":
            return errore("Questo appuntamento è stato annullato: non si può segnare l'esito.", 409)
        if stato != "prenotato" and _quando(a["data"], a["ora"]) > _adesso():
            return errore("L'appuntamento non è ancora cominciato: l'esito si segna dopo.", 409)
        if stato != a["stato"]:
            v["stato"] = stato
    if v:
        v["aggiornato"] = _ora_iso()
        try:
            db().execute(f"update appuntamenti set {', '.join(k + '=?' for k in v)} where id=?", list(v.values()) + [aid])
            db().commit()
        except sqlite3.IntegrityError:
            db().rollback()
            return errore("A quell'ora c'è già un altro appuntamento in programma.", 409)
    if v.get("stato") in ("svolto", "mancato"):
        evento("appuntamento_" + v["stato"], a["contatto_id"], appuntamento_id=aid, data=a["data"], ora=a["ora"], categoria=a["categoria"],
               titolo=_giorno_frase(a["data"], a["ora"]))
    return jsonify(ok=True, appuntamento=_per_team(_mio(aid), {u["id"]: u["nome"] for u in righe("select id, nome from utenti")}), n=_conto())


@bp.route("/api/appuntamenti/contatti")
@solo_team
def api_contatti():
    q = testo(request.args, "q", 60).lower()
    if len(q) < 2:
        return jsonify(contatti=[])
    like = f"%{q}%"
    return jsonify(contatti=righe(
        "select id, nome, cognome, uo, email from contatti where lower(nome || ' ' || cognome) like ? or lower(cognome || ' ' || nome) like ? "
        "or lower(coalesce(email,'')) like ? or lower(coalesce(matricola,'')) like ? order by cognome, nome limit 10", (like, like, like, like)))


@bp.route("/api/appuntamenti/a-mano", methods=["POST"])
@solo_team
def api_a_mano():
    """Il team segna un appuntamento per un contatto (per esempio preso al telefono). Non è legato alle fasce, ma non può sovrapporsi."""
    j = _json()
    delegato = _delegato(j.get("delegato_id")) if str(j.get("delegato_id") or "").isdigit() else None
    c = una("select id from contatti where id=?", (j.get("contatto_id"),)) if str(j.get("contatto_id") or "").isdigit() else None
    data, ora = testo(j, "data", 10), testo(j, "ora", 5)
    durata = int(j.get("durata")) if str(j.get("durata") or "").isdigit() else 30
    modo = j.get("modo") if j.get("modo") in MODI else "presenza"
    link = testo(j, "link", 300)
    if not delegato:
        return errore("Scegli con quale delegato è l'appuntamento.")
    if not c:
        return errore("Scegli la persona dall'elenco dei contatti: scrivi il nome e toccala.")
    if not _data_valida(data) or not ORA.fullmatch(ora):
        return errore("Indica il giorno e l'ora dell'appuntamento.")
    if not 5 <= durata <= 180 or _minuti(ora) + durata > 24 * 60:
        return errore("La durata va da 5 a 180 minuti e l'appuntamento deve finire entro la giornata.")
    if not _esiste(_quando(data, ora)):
        return errore("Quell'ora non esiste: è la notte in cui si passa all'ora legale. Scegline un'altra.")
    if link and not link.lower().startswith(("https://", "http://")):
        return errore("Il link della videochiamata deve cominciare con https://")
    fine = _hhmm(_minuti(ora) + durata)
    u = una("select id from utenti where contatto_id=? and attivo=1", (c["id"],))
    d, adesso = db(), _ora_iso()
    d.execute("begin immediate")
    try:
        if _sovrapposto(d, delegato["id"], data, ora, fine):
            d.rollback()
            return errore(f"{delegato['nome']} a quell'ora ha già un appuntamento: scegli un altro orario.", 409)
        aid = d.execute("insert into appuntamenti(delegato_id, data, ora, fine, durata, modo, luogo, link, utente_id, contatto_id, categoria, nota, "
                        "origine, uid, creato, aggiornato) values(?,?,?,?,?,?,?,?,?,?,?,?,'team',?,?,?)",
                        (delegato["id"], data, ora, fine, durata, modo, testo(j, "luogo", 120), link, u["id"] if u else None, c["id"],
                         testo(j, "categoria", 60), _lungo(j, "nota", 500), secrets.token_hex(12), adesso, adesso)).lastrowid
        d.commit()
    except sqlite3.IntegrityError:
        d.rollback()
        return errore(f"{delegato['nome']} a quell'ora ha già un appuntamento: scegli un altro orario.", 409)
    except Exception:
        d.rollback()
        raise
    evento("appuntamento_prenotato", c["id"], appuntamento_id=aid, data=data, ora=ora, delegato=delegato["nome"],
           categoria=testo(j, "categoria", 60), modo=modo, titolo=_giorno_frase(data, ora), utente_id=u["id"] if u else None, vista="appuntamenti")
    return jsonify(ok=True, id=aid, n=_conto())


# ---------------------------------------------------------------- team: disponibilità

def _leggi_fascia(j, straordinaria=False):
    """Campi comuni a una fascia settimanale e a un'apertura straordinaria. -> (dict, errore o None)"""
    v = dict(dalle=testo(j, "dalle", 5), alle=testo(j, "alle", 5), modo=j.get("modo") if j.get("modo") in MODI else "presenza",
             luogo=testo(j, "luogo", 120), link=testo(j, "link", 300))
    v["durata"] = int(j.get("durata")) if str(j.get("durata") or "").isdigit() else 0
    if not ORA.fullmatch(v["dalle"]) or not ORA.fullmatch(v["alle"]):
        return v, "Indica l'ora di inizio e l'ora di fine, per esempio 09:00 e 12:30."
    if v["durata"] not in DURATE:
        return v, "La durata di un appuntamento può essere di 15, 20, 30, 45 o 60 minuti."
    if _minuti(v["alle"]) - _minuti(v["dalle"]) < v["durata"]:
        return v, "Fra l'inizio e la fine deve starci almeno un appuntamento."
    if v["link"] and not v["link"].lower().startswith(("https://", "http://")):
        return v, "Il link della videochiamata deve cominciare con https://"
    if v["modo"] == "videochiamata" and not v["link"]:
        return v, "Per la videochiamata serve il link della stanza (per esempio quello di Meet o di Teams)."
    if v["modo"] == "presenza" and not v["luogo"]:
        return v, "Scrivi dove ricevi: la stanza, il piano, l'indirizzo."
    if v["modo"] != "videochiamata":
        v["link"] = ""
    return v, None


def _disponibilita(did):
    adesso = _adesso()
    prossimi = _posti([did], adesso.date(), adesso.date() + timedelta(days=_regola("giorni_avanti")))
    return dict(delegato_id=did, finestre=righe("select * from appuntamenti_finestre where delegato_id=? order by giorno, dalle", (did,)),
                eccezioni=righe("select * from appuntamenti_eccezioni where delegato_id=? and data>=? order by data, dalle", (did, adesso.date().isoformat())),
                liberi=len(prossimi), primi=prossimi[:6], giorni=GIORNI, durate=DURATE, modi=MODI, team=_team(), io=g.utente["id"],
                regole=_regole(), feed=_feed_url() if did == g.utente["id"] else "")


def _delegato_richiesto(v):
    did = str(v or "")
    return _delegato(int(did)) if did.isdigit() else _delegato(g.utente["id"])


@bp.route("/api/appuntamenti/disponibilita")
@solo_team
def api_disponibilita():
    d = _delegato_richiesto(request.args.get("delegato"))
    if not d:
        return errore("Delegato non trovato.", 404)
    return jsonify(_disponibilita(d["id"]))


@bp.route("/api/appuntamenti/finestre", methods=["POST"])
@solo_team
def api_finestra():
    j = _json()
    delegato = _delegato_richiesto(j.get("delegato_id"))
    if not delegato:
        return errore("Delegato non trovato.", 404)
    v, err = _leggi_fascia(j)
    giorno = int(j.get("giorno")) if str(j.get("giorno", "")).isdigit() and int(j.get("giorno")) < 7 else None
    if giorno is None:
        return errore("Scegli il giorno della settimana.")
    if err:
        return errore(err)
    fid = int(j["id"]) if str(j.get("id") or "").isdigit() else None
    attiva = 0 if j.get("attiva") in (False, 0, "0") else 1
    for f in righe("select * from appuntamenti_finestre where delegato_id=? and giorno=? and attiva=1 and id is not ?", (delegato["id"], giorno, fid)):
        if attiva and v["dalle"] < f["alle"] and f["dalle"] < v["alle"]:
            return errore(f"Si sovrappone alla fascia del {GIORNI[giorno]} dalle {f['dalle']} alle {f['alle']}: cambia gli orari o modifica quella.", 409)
    d = db()
    if fid:
        if not una("select 1 from appuntamenti_finestre where id=? and delegato_id=?", (fid, delegato["id"])):
            return errore("Questa fascia non c'è più: ricarica la pagina.", 404)
        d.execute("update appuntamenti_finestre set giorno=?, dalle=?, alle=?, durata=?, modo=?, luogo=?, link=?, attiva=? where id=?",
                  (giorno, v["dalle"], v["alle"], v["durata"], v["modo"], v["luogo"], v["link"], attiva, fid))
    else:
        d.execute("insert into appuntamenti_finestre(delegato_id, giorno, dalle, alle, durata, modo, luogo, link, attiva) values(?,?,?,?,?,?,?,?,?)",
                  (delegato["id"], giorno, v["dalle"], v["alle"], v["durata"], v["modo"], v["luogo"], v["link"], attiva))
    d.commit()
    return jsonify(ok=True, **_disponibilita(delegato["id"]))


@bp.route("/api/appuntamenti/finestre/<int:fid>", methods=["DELETE"])
@solo_team
def api_finestra_via(fid):
    f = una("select delegato_id from appuntamenti_finestre where id=?", (fid,))
    if not f:
        return errore("Questa fascia non c'è più.", 404)
    db().execute("delete from appuntamenti_finestre where id=?", (fid,))
    db().commit()
    return jsonify(ok=True, **_disponibilita(f["delegato_id"]))


@bp.route("/api/appuntamenti/eccezioni", methods=["POST"])
@solo_team
def api_eccezione():
    """Un giorno (o alcune ore) in cui non si riceve, oppure un'apertura in più fuori dalle fasce di ogni settimana."""
    j = _json()
    delegato = _delegato_richiesto(j.get("delegato_id"))
    if not delegato:
        return errore("Delegato non trovato.", 404)
    giorno, tipo = _data_valida(testo(j, "data", 10)), "apertura" if j.get("tipo") == "apertura" else "chiuso"
    if not giorno:
        return errore("Indica il giorno.")
    if giorno < _adesso().date():
        return errore("Quel giorno è già passato.")
    nota = testo(j, "nota", 120)
    if tipo == "apertura":
        v, err = _leggi_fascia(j, True)
        if err:
            return errore(err)
    else:
        v = dict(dalle=testo(j, "dalle", 5) or None, alle=testo(j, "alle", 5) or None, durata=None, modo=None, luogo="", link="")
        if bool(v["dalle"]) != bool(v["alle"]):
            return errore("Per chiudere solo alcune ore servono sia l'inizio sia la fine; per tutto il giorno lasciale vuote tutte e due.")
        if v["dalle"] and (not ORA.fullmatch(v["dalle"]) or not ORA.fullmatch(v["alle"]) or v["alle"] <= v["dalle"]):
            return errore("Le ore di chiusura non sono valide: la fine deve venire dopo l'inizio.")
    db().execute("insert into appuntamenti_eccezioni(delegato_id, data, tipo, dalle, alle, durata, modo, luogo, link, nota) values(?,?,?,?,?,?,?,?,?,?)",
                 (delegato["id"], giorno.isoformat(), tipo, v["dalle"], v["alle"], v["durata"], v["modo"], v["luogo"], v["link"], nota))
    db().commit()
    toccati = 0
    if tipo == "chiuso":      # chi aveva già prenotato resta in agenda: lo si dice, così il delegato li avvisa o li sposta
        toccati = una("select count(*) n from appuntamenti where delegato_id=? and data=? and stato='prenotato' and (? is null or (ora<? and fine>?))",
                      (delegato["id"], giorno.isoformat(), v["dalle"], v["alle"], v["dalle"]))["n"]
    return jsonify(ok=True, gia_prenotati=toccati, **_disponibilita(delegato["id"]))


@bp.route("/api/appuntamenti/eccezioni/<int:eid>", methods=["DELETE"])
@solo_team
def api_eccezione_via(eid):
    e = una("select delegato_id from appuntamenti_eccezioni where id=?", (eid,))
    if not e:
        return errore("Questa eccezione non c'è più.", 404)
    db().execute("delete from appuntamenti_eccezioni where id=?", (eid,))
    db().commit()
    return jsonify(ok=True, **_disponibilita(e["delegato_id"]))


@bp.route("/api/appuntamenti/impostazioni", methods=["GET", "POST"])
@solo_team
def api_impostazioni():
    if request.method == "POST":
        j = _json()
        for k, (_pred, minimo, massimo) in REGOLE.items():
            if k in j:
                s = str(j.get(k)).strip()
                if not s.isdigit() or not minimo <= int(s) <= massimo:
                    return errore(f"Controlla i numeri: ogni valore deve stare fra il minimo e il massimo indicati ({minimo}–{massimo}).")
                metti_imp("appuntamenti_" + k, s)
        if isinstance(j.get("categorie"), list) and not _categorie()[1]:
            pulite = list(dict.fromkeys(testo(dict(x=x), "x", 60) for x in j["categorie"][:40] if str(x).strip()))
            if not pulite:
                return errore("Serve almeno un motivo fra cui scegliere.")
            metti_imp("appuntamenti_categorie", json.dumps(pulite, ensure_ascii=False))
        registro("appuntamenti: regole di prenotazione", ", ".join(k for k in j if k in REGOLE or k == "categorie"))
    cat, da_sportello = _categorie()
    return jsonify(ok=True, regole=_regole(), limiti={k: [v[1], v[2]] for k, v in REGOLE.items()}, categorie=cat, da_sportello=da_sportello)


# ---------------------------------------------------------------- cruscotto

@riquadro
def _riquadri():
    oggi_ = _adesso().date()
    lun = oggi_ - timedelta(days=oggi_.weekday())
    c = una("select coalesce(sum(data=? and stato<>'annullato'),0) oggi, coalesce(sum(data=? and stato='prenotato' and ora>=?),0) ancora, "
            "coalesce(sum(data between ? and ? and stato<>'annullato'),0) settimana, "
            "coalesce(sum(substr(data,1,7)=? and stato='mancato'),0) mancati from appuntamenti",
            (oggi_.isoformat(), oggi_.isoformat(), _adesso().strftime("%H:%M"), lun.isoformat(), (lun + timedelta(days=6)).isoformat(), oggi_.isoformat()[:7]))
    return [dict(titolo="Appuntamenti di oggi", valore=c["oggi"], vista="appuntamenti",
                 nota=("1 ancora da fare" if c["ancora"] == 1 else f"{c['ancora']} ancora da fare") if c["oggi"] else "nessuno in agenda"),
            dict(titolo="Appuntamenti della settimana", valore=c["settimana"], nota="da lunedì a domenica", vista="appuntamenti"),
            dict(titolo="Appuntamenti mancati nel mese", valore=c["mancati"], vista="appuntamenti",
                 nota="persone che non si sono presentate" if c["mancati"] else "nessuno ha saltato l'appuntamento")]
