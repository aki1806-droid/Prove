"""Sede digitale — nucleo comune: app Flask, database, accessi, eventi e automazioni.

Ogni modulo in moduli/ registra le sue tabelle con schema(), le sue rotte con un Blueprint
e, se serve, i suoi inneschi, le sue azioni e i suoi riquadri per il cruscotto.
I dati stanno in SEDE_DATI, mai nel repository.
"""
import json
import os
import re
import secrets
import sqlite3
import time
from datetime import date, datetime, timedelta
from functools import wraps

from flask import Flask, Response, g, jsonify, redirect, request, session

DATI = os.environ.get("SEDE_DATI", os.path.join(os.path.dirname(os.path.abspath(__file__)), "dati"))
DB = os.path.join(DATI, "sede.sqlite")
FILE = os.path.join(DATI, "file")

app = Flask(__name__)
app.config.update(
    MAX_CONTENT_LENGTH=41 * 1024 * 1024,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("SEDE_HTTP") != "1",
    SESSION_COOKIE_NAME="sede",
    PERMANENT_SESSION_LIFETIME=timedelta(days=14),
)

SCHEMI = ["""
create table if not exists utenti(id integer primary key, email text unique not null, nome text not null, hash text not null,
  ruolo text not null default 'socio', contatto_id int, creato text not null, ultimo text, attivo int not null default 1);
create table if not exists impostazioni(chiave text primary key, valore text);
create table if not exists registro(quando text not null, chi text, cosa text not null, dettaglio text);
create table if not exists eventi(id integer primary key, quando text not null, nome text not null, contatto_id int,
  utente_id int, dati text);
create index if not exists eventi_contatto on eventi(contatto_id, quando);
create table if not exists livelli(id integer primary key, nome text not null, descrizione text not null default '',
  colore text not null default 'verde', aree text not null default '[]', esterno int not null default 0,
  predefinito int not null default 0, chiave text unique, aperto int not null default 1, ordine int not null default 0);
create table if not exists livelli_risorse(tipo text not null, risorsa_id int not null,
  livello_id int not null references livelli(id) on delete cascade, primary key(tipo, risorsa_id, livello_id));
create table if not exists automazioni(id integer primary key, nome text not null, innesco text not null, condizione text,
  azioni text not null, attiva int not null default 1, creata text not null, eseguite int not null default 0, ultimo_esito text);
"""]
PREDEFINITE = {"nome_sede": "CISL FP Padova Rovigo", "nome_app": "Sede digitale", "iscrizioni_aperte": "1"}
RUOLI_TEAM = ("admin", "team")


def schema(sql):
    """Un modulo registra qui le sue tabelle (create table if not exists …)."""
    SCHEMI.append(sql)


def db():
    if "db" not in g:
        os.makedirs(FILE, exist_ok=True)
        g.db = sqlite3.connect(DB, timeout=15)
        g.db.row_factory = sqlite3.Row
        g.db.execute("pragma journal_mode=wal")
        g.db.execute("pragma foreign_keys=on")
        if not app.config.get("SCHEMA_FATTO"):
            for s in SCHEMI:
                g.db.executescript(s)
            _migra(g.db)
            app.config["SCHEMA_FATTO"] = True
    return g.db


def _migra(d):
    """Aggiunte fatte dopo la prima versione: colonna del livello e i due livelli di partenza."""
    if "livello_id" not in [r[1] for r in d.execute("pragma table_info(utenti)")]:
        d.execute("alter table utenti add column livello_id int")
    if not d.execute("select 1 from livelli").fetchone():
        r = d.execute("select valore from impostazioni where chiave='chiave_invito'").fetchone()
        d.execute("insert into livelli(nome, descrizione, colore, aree, predefinito, chiave, ordine) values(?,?,?,?,1,?,1)",
                  ("Socio", "Iscritti e simpatizzanti della sede.", "verde", json.dumps(sorted(AREE)), (r and r[0]) or secrets.token_urlsafe(9)))
        d.execute("insert into livelli(nome, descrizione, colore, aree, esterno, chiave, ordine) values(?,?,?,?,1,?,2)",
                  ("Esterno", "Persone fuori dalla sede: community dedicata, corsi e strumenti scelti dal team.", "blu",
                   json.dumps([a for a in ("community", "corsi", "strumenti") if a in AREE]), secrets.token_urlsafe(9)))
    d.commit()


@app.teardown_appcontext
def _chiudi(_e):
    d = g.pop("db", None)
    if d is not None:
        d.close()


def ora():
    return datetime.now().isoformat(timespec="seconds")


def oggi():
    return date.today().isoformat()


def righe(sql, par=()):
    return [dict(r) for r in db().execute(sql, par)]


def una(sql, par=()):
    r = db().execute(sql, par).fetchone()
    return dict(r) if r else None


def testo(j, campo, n=300):
    """Campo di testo ripulito e accorciato."""
    return re.sub(r"[ \t\r\f\v]+", " ", str((j or {}).get(campo) or "")).strip()[:n]


def imp(chiave):
    r = db().execute("select valore from impostazioni where chiave=?", (chiave,)).fetchone()
    return r[0] if r else PREDEFINITE.get(chiave, "")


def metti_imp(chiave, valore):
    db().execute("insert into impostazioni values(?,?) on conflict(chiave) do update set valore=excluded.valore", (chiave, valore))
    db().commit()


def segreto(chiave, lunghezza=32):
    v = imp(chiave)
    if not v:
        v = secrets.token_hex(lunghezza) if chiave == "segreto" else secrets.token_urlsafe(lunghezza)
        metti_imp(chiave, v)
    return v


def registro(cosa, dettaglio="", chi=None):
    db().execute("insert into registro values(?,?,?,?)", (ora(), chi or (g.get("utente") or {}).get("nome"), cosa, str(dettaglio)[:500]))
    db().commit()


def indirizzo_base():
    return imp("indirizzo") or request.url_root.rstrip("/")


# ---------------------------------------------------------------- accessi

TENTATIVI = {}


def troppi(reg, chiave, quanti, secondi):
    adesso = time.time()
    v = [t for t in reg.get(chiave, []) if adesso - t < secondi]
    reg[chiave] = v
    return len(v) >= quanti


def ip_cliente():
    # L'intestazione vale solo se la richiesta arriva dal proxy locale (nginx): altrimenti chiunque potrebbe fingersi un altro.
    vero = request.remote_addr or ""
    if vero in ("127.0.0.1", "::1"):
        return (request.headers.get("X-Forwarded-For", vero).split(",")[-1]).strip() or vero
    return vero


def _entra():
    if g.get("utente"):
        return g.utente
    u = session.get("uid") and una("select id, email, nome, ruolo, contatto_id, livello_id from utenti where id=? and attivo=1", (session["uid"],))
    if not u:
        session.clear()
        return None
    g.utente, g.team = u, u["ruolo"] in RUOLI_TEAM
    return u


# ---------------------------------------------------------------- livelli di accesso
#
# Il team vede tutto. Ogni altro utente ha un livello, scelto dal team: il livello dice quali
# aree (moduli) può usare. In più una singola risorsa (un corso, uno spazio della community,
# uno strumento…) può essere riservata ad alcuni livelli con metti_livelli()/puo().

AREE = {"community": "Community", "corsi": "Corsi", "sondaggi": "Sondaggi", "assemblee": "Assemblee", "documenti": "Documenti"}


def area(nome, etichetta):
    """Un modulo con una parte per i soci si dichiara qui: il nome è quello del modulo (/api/<nome>/…)."""
    AREE[nome] = etichetta


def livello(utente=None):
    """Il livello di chi è entrato (dict, con 'aree' come lista) oppure None se è del team."""
    u = utente or g.get("utente")
    if not u or u.get("ruolo") in RUOLI_TEAM:
        return None
    if utente is None and "_livello" in g:
        return g._livello
    l = (u.get("livello_id") and una("select * from livelli where id=?", (u["livello_id"],))) or \
        una("select * from livelli order by predefinito desc, ordine, id limit 1")
    if l:
        l["aree"] = json.loads(l["aree"] or "[]")
    if utente is None:
        g._livello = l
    return l


def ha_area(nome):
    if g.get("team") or nome not in AREE:
        return True
    l = livello()
    return bool(l and nome in l["aree"])


def livelli_di(tipo, risorsa_id):
    """Id dei livelli a cui la risorsa è riservata. Lista vuota = aperta a tutti i livelli che hanno l'area."""
    return [r[0] for r in db().execute("select livello_id from livelli_risorse where tipo=? and risorsa_id=?", (tipo, risorsa_id))]


def metti_livelli(tipo, risorsa_id, ids):
    d = db()
    d.execute("delete from livelli_risorse where tipo=? and risorsa_id=?", (tipo, risorsa_id))
    validi = {r[0] for r in d.execute("select id from livelli")}
    for i in {int(x) for x in (ids or []) if str(x).isdigit()} & validi:
        d.execute("insert into livelli_risorse values(?,?,?)", (tipo, risorsa_id, i))
    d.commit()


def puo(tipo, risorsa_id):
    """True se chi è entrato può vedere la risorsa (il team sempre)."""
    if g.get("team"):
        return True
    riservata = livelli_di(tipo, risorsa_id)
    if not riservata:
        return True
    l = livello()
    return bool(l and l["id"] in riservata)


def visibili(tipo, ids):
    """Filtra una lista di id tenendo solo le risorse che chi è entrato può vedere."""
    return [i for i in ids if puo(tipo, i)]


@app.before_request
def _controllo_area():
    pezzi = request.path.split("/")
    if len(pezzi) > 2 and pezzi[1] == "api" and pezzi[2] in AREE and session.get("uid"):
        if _entra() and not g.team and not ha_area(pezzi[2]):
            return jsonify(errore="Questa sezione non è compresa nel tuo livello."), 403


def accesso(f):
    """Chiunque abbia fatto l'accesso: team e soci. Mette g.utente (dict) e g.team (bool)."""
    @wraps(f)
    def w(*a, **k):
        if not _entra():
            if request.path.startswith("/api/"):
                return jsonify(errore="Sessione scaduta: accedi di nuovo."), 401
            return redirect("/accesso")
        if request.method not in ("GET", "HEAD") and request.headers.get("X-Sede") != session.get("csrf"):
            return jsonify(errore="Richiesta non valida: ricarica la pagina."), 403
        return f(*a, **k)
    return w


def solo_team(f):
    """Solo admin e team."""
    @wraps(f)
    @accesso
    def w(*a, **k):
        if not g.team:
            return jsonify(errore="Questa parte è riservata al team."), 403
        return f(*a, **k)
    return w


def solo_admin(f):
    @wraps(f)
    @accesso
    def w(*a, **k):
        if g.utente["ruolo"] != "admin":
            return jsonify(errore="Serve il profilo di amministratore."), 403
        return f(*a, **k)
    return w


@app.after_request
def intestazioni(r):
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["X-Frame-Options"] = "SAMEORIGIN"
    r.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    r.headers["X-Robots-Tag"] = "noindex, nofollow, noarchive"
    r.headers["Content-Security-Policy"] = ("default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; "
                                            "img-src 'self' data: blob: https:; media-src 'self' blob: https:; "
                                            "frame-src 'self' https://www.youtube-nocookie.com https://player.vimeo.com; "
                                            "object-src 'self'; frame-ancestors 'self'; manifest-src 'self'; worker-src 'self'")
    if not request.path.startswith(("/static/", "/campagne/img/")):
        r.headers["Cache-Control"] = "no-store"
    return r


@app.route("/robots.txt")
def robots():
    return Response("User-agent: *\nDisallow: /\n", mimetype="text/plain")


# ---------------------------------------------------------------- eventi e automazioni
#
# evento("corso_completato", contatto_id=…, corso_id=…) fa due cose: scrive la riga nella
# cronologia (tabella eventi) e fa partire le automazioni attive che hanno quell'innesco.
# Un modulo dichiara i suoi inneschi con innesco() e offre azioni con @azione().

INNESCHI, AZIONI, RIQUADRI, ASCOLTI = {}, {}, [], []
MOTORE = []  # se il modulo automazioni c'è, mette qui il suo motore dei flussi: evento() passa da lì


def ascolta(f):
    """f(nome, contatto_id, dati) viene chiamata dopo ogni evento (per notifiche, punti, statistiche). Gli errori non fermano niente."""
    ASCOLTI.append(f)
    return f


def innesco(nome, etichetta, campi=()):
    """campi: nomi dei dati dell'evento su cui si può mettere una condizione (es. 'corso_id')."""
    INNESCHI[nome] = {"nome": nome, "etichetta": etichetta, "campi": list(campi)}


def azione(nome, etichetta, parametri=()):
    """parametri: lista di dict(nome, etichetta, tipo='testo'|'lungo'|'scelta', scelte=funzione o lista).
    La funzione riceve (contatto_id, parametri: dict, dati_evento: dict) e restituisce un testo breve sull'esito."""
    def d(f):
        AZIONI[nome] = {"nome": nome, "etichetta": etichetta, "parametri": list(parametri), "f": f}
        return f
    return d


def riquadro(f):
    """Per il cruscotto: f() -> lista di dict(titolo, valore, nota='', vista='', tono=''|'bene'|'attenzione')."""
    RIQUADRI.append(f)
    return f


def evento(nome, contatto_id=None, **dati):
    d = db()
    d.execute("insert into eventi(quando, nome, contatto_id, utente_id, dati) values(?,?,?,?,?)",
              (ora(), nome, contatto_id, (g.get("utente") or {}).get("id"), json.dumps(dati, ensure_ascii=False, default=str)))
    d.commit()
    for f in ASCOLTI:
        try:
            f(nome, contatto_id, dati)
        except Exception:
            pass
    if g.get("_in_automazione", 0) >= 3:  # un'azione può generare eventi: niente catene infinite
        return
    if MOTORE:
        return MOTORE[0](nome, contatto_id, dati)
    for a in righe("select * from automazioni where attiva=1 and innesco=?", (nome,)):
        cond = json.loads(a["condizione"] or "{}")
        if any(str(dati.get(k, "")) != str(v) for k, v in cond.items() if v not in ("", None)):
            continue
        esiti = []
        g._in_automazione = g.get("_in_automazione", 0) + 1
        try:
            for passo in json.loads(a["azioni"]):
                az = AZIONI.get(passo.get("azione"))
                if not az:
                    esiti.append(f"{passo.get('azione')}: azione non più disponibile")
                    continue
                try:
                    esiti.append(f"{az['etichetta']}: {az['f'](contatto_id, passo.get('parametri') or {}, dati) or 'fatto'}")
                except Exception as e:  # un'azione che sbaglia non deve fermare chi ha generato l'evento
                    esiti.append(f"{az['etichetta']}: errore – {e}")
        finally:
            g._in_automazione -= 1
        d.execute("update automazioni set eseguite=eseguite+1, ultimo_esito=? where id=?", (f"{ora()} · " + " | ".join(esiti)[:900], a["id"]))
        d.commit()


def cronologia(contatto_id, limite=40):
    out = righe("select quando, nome, dati from eventi where contatto_id=? order by id desc limit ?", (contatto_id, limite))
    for x in out:
        x["etichetta"] = INNESCHI.get(x["nome"], {}).get("etichetta", x["nome"])
        x["dati"] = json.loads(x["dati"] or "{}")
    return out


def errore(msg, codice=400):
    return jsonify(errore=msg), codice


# ---------------------------------------------------------------- contatti: la tabella è del nucleo perché tutti i moduli la usano

schema("""
create table if not exists contatti(id integer primary key, nome text not null default '', cognome text not null default '',
  email text, telefono text, matricola text, uo text, profilo text, stato text not null default 'contatto',
  fonte text, note text, creato text not null, aggiornato text not null);
create index if not exists contatti_email on contatti(email);
create table if not exists etichette(id integer primary key, nome text unique not null, colore text not null default 'verde');
create table if not exists contatti_etichette(contatto_id int not null references contatti(id) on delete cascade,
  etichetta_id int not null references etichette(id) on delete cascade, primary key(contatto_id, etichetta_id));
""")
STATI_CONTATTO = {"contatto": "Contatto", "interessato": "Interessato", "iscritto": "Iscritto", "ex": "Ex iscritto"}
innesco("contatto_creato", "Nuovo contatto", ["fonte"])
innesco("socio_registrato", "Una persona si è registrata sulla piattaforma", ["livello"])
innesco("etichetta_aggiunta", "Etichetta aggiunta a un contatto", ["etichetta"])
innesco("stato_cambiato", "Cambio di stato di un contatto", ["stato"])


def contatto_per_email(email, nome="", cognome="", fonte="", **altri):
    """Trova il contatto con questa mail o lo crea. -> id"""
    email = (email or "").strip().lower()
    c = email and una("select id from contatti where lower(email)=?", (email,))
    if c:
        return c["id"]
    campi = {k: v for k, v in altri.items() if k in ("telefono", "matricola", "uo", "profilo", "stato", "note") and v}
    nomi = ["nome", "cognome", "email", "fonte", "creato", "aggiornato"] + list(campi)
    cur = db().execute(f"insert into contatti({', '.join(nomi)}) values({', '.join('?' * len(nomi))})",
                       [nome.strip(), cognome.strip(), email or None, fonte, ora(), ora()] + list(campi.values()))
    db().commit()
    evento("contatto_creato", cur.lastrowid, fonte=fonte)
    return cur.lastrowid


def metti_etichetta(contatto_id, nome):
    nome = nome.strip()[:40]
    if not nome or not contatto_id:
        return False
    d = db()
    d.execute("insert or ignore into etichette(nome) values(?)", (nome,))
    eid = d.execute("select id from etichette where nome=?", (nome,)).fetchone()[0]
    nuova = d.execute("insert or ignore into contatti_etichette values(?,?)", (contatto_id, eid)).rowcount
    d.commit()
    if nuova:
        evento("etichetta_aggiunta", contatto_id, etichetta=nome)
    return bool(nuova)


@azione("etichetta", "Aggiungi un'etichetta al contatto", [dict(nome="etichetta", etichetta="Etichetta", tipo="testo")])
def _az_etichetta(contatto_id, p, _dati):
    return "aggiunta" if metti_etichetta(contatto_id, p.get("etichetta", "")) else "c'era già"


@azione("stato", "Cambia lo stato del contatto", [dict(nome="stato", etichetta="Nuovo stato", tipo="scelta", scelte=list(STATI_CONTATTO.items()))])
def _az_stato(contatto_id, p, _dati):
    if p.get("stato") not in STATI_CONTATTO or not contatto_id:
        return "stato non valido"
    db().execute("update contatti set stato=?, aggiornato=? where id=?", (p["stato"], ora(), contatto_id))
    db().commit()
    evento("stato_cambiato", contatto_id, stato=p["stato"])
    return STATI_CONTATTO[p["stato"]]
