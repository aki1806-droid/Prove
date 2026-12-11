"""Permessi sindacali — richiesta, approvazione, modulo firmato e rendiconto del montante ore.

Due parti collegate:
1. il modulo pubblico (link riservato) con cui si chiede un permesso; il team approva o
   respinge; all'approvazione nasce il PDF firmato, spedito a chi ha chiesto e al team;
2. il rendiconto: le ore approvate si scalano dal montante dell'anno, con le statistiche.

Flask + SQLite. Dati, PDF e firma stanno in PERMESSI_DATI, mai nel repository.
"""
import csv
import io
import os
import re
import secrets
import smtplib
import sqlite3
import tempfile
import threading
import time
from datetime import date, datetime, timedelta
from email.message import EmailMessage
from functools import wraps

from flask import Flask, Response, abort, g, jsonify, redirect, render_template, request, send_file, session
from werkzeug.security import check_password_hash, generate_password_hash

import modulo
from modulo import MESI, TIPI, TIPI_BREVI

DATI = os.environ.get("PERMESSI_DATI", os.path.join(os.path.dirname(os.path.abspath(__file__)), "dati"))
DB = os.path.join(DATI, "permessi.sqlite")
FIRMA = os.path.join(DATI, "firma.png")
CON_MONTANTE = ("a10d", "a10r", "a13")  # l'art. 15 non è retribuito: si registra ma non scala nulla

app = Flask(__name__)
app.config.update(
    MAX_CONTENT_LENGTH=6 * 1024 * 1024,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("PERMESSI_HTTP") != "1",
    SESSION_COOKIE_NAME="permessi",
    PERMANENT_SESSION_LIFETIME=timedelta(hours=12),
)

SCHEMA = """
create table if not exists utenti(id integer primary key, nome text unique not null, hash text not null,
  creato text not null, ruolo text default 'gestore');
create table if not exists richieste(id integer primary key, token text unique not null, creata text not null,
  stato text not null default 'attesa', azione text not null, tipo text not null, nome text not null,
  matricola text not null, categoria text, cf text, uo text, email text, giorni text not null, mese int not null,
  anno int not null, dalle text, alle text, minuti int not null, note text, origine text default 'modulo',
  decisa text, decisa_da text, motivo text, protocollo text, mail_stato text);
create index if not exists richieste_anno on richieste(anno, stato);
create table if not exists montanti(anno int not null, tipo text not null, minuti int not null, primary key(anno, tipo));
create table if not exists registro(quando text not null, chi text, cosa text not null, dettaglio text);
create table if not exists impostazioni(chiave text primary key, valore text);
"""
PREDEFINITE = {"os_nome": "CISL FP PADOVA ROVIGO", "firmatario": "Achille PAGLIARO", "luogo": "Padova",
               "mail_team": "", "smtp_host": "", "smtp_porta": "587", "smtp_utente": "", "smtp_password": "",
               "smtp_mittente": "", "smtp_sicurezza": "starttls", "indirizzo": ""}


def db():
    if "db" not in g:
        os.makedirs(os.path.join(DATI, "pdf"), exist_ok=True)
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
        g.db.execute("pragma journal_mode=wal")
        g.db.executescript(SCHEMA)
    return g.db


@app.teardown_appcontext
def _chiudi(_e):
    d = g.pop("db", None)
    if d is not None:
        d.close()


def imp(chiave):
    r = db().execute("select valore from impostazioni where chiave=?", (chiave,)).fetchone()
    return r[0] if r else PREDEFINITE.get(chiave, "")


def metti_imp(chiave, valore):
    db().execute("insert into impostazioni values(?,?) on conflict(chiave) do update set valore=excluded.valore", (chiave, valore))
    db().commit()


def segreto(chiave, lunghezza=32):
    """Valore casuale creato alla prima richiesta e poi tenuto."""
    v = imp(chiave)
    if not v:
        v = secrets.token_hex(lunghezza) if chiave == "segreto" else secrets.token_urlsafe(lunghezza)
        metti_imp(chiave, v)
    return v


with app.app_context():
    app.secret_key = segreto("segreto")
    segreto("chiave_modulo", 12)


def scrivi_registro(cosa, dettaglio="", chi=None):
    db().execute("insert into registro values(?,?,?,?)",
                 (datetime.now().isoformat(timespec="seconds"), chi or session.get("utente"), cosa, dettaglio))
    db().commit()


def ora():
    return datetime.now().isoformat(timespec="seconds")


def ore_testo(minuti):
    segno, m = ("−" if minuti < 0 else ""), abs(minuti)
    return f"{segno}{m // 60} h" + (f" {m % 60:02d} min" if m % 60 else "")


# ---------------------------------------------------------------- accesso del team

TENTATIVI, INVII = {}, {}


def troppi(registro_ip, ip, quanti, secondi):
    adesso = time.time()
    v = [t for t in registro_ip.get(ip, []) if adesso - t < secondi]
    registro_ip[ip] = v
    return len(v) >= quanti


def ip_cliente():
    return (request.headers.get("X-Forwarded-For", request.remote_addr or "").split(",")[0]).strip()


def protetto(f):
    @wraps(f)
    def w(*a, **k):
        u = session.get("utente") and db().execute("select ruolo from utenti where nome=?", (session["utente"],)).fetchone()
        if not u:
            session.clear()
            if request.path.startswith("/api/"):
                return jsonify(errore="Sessione scaduta: accedi di nuovo."), 401
            return redirect("/accesso")
        g.ruolo = u["ruolo"] or "gestore"
        if request.method not in ("GET", "HEAD"):
            if request.headers.get("X-Permessi") != session.get("csrf"):
                return jsonify(errore="Richiesta non valida: ricarica la pagina."), 403
            if g.ruolo != "gestore" and request.path != "/api/password":
                return jsonify(errore="Il tuo profilo è di sola consultazione."), 403
        return f(*a, **k)
    return w


@app.after_request
def intestazioni(r):
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["X-Frame-Options"] = "SAMEORIGIN"
    r.headers["Referrer-Policy"] = "no-referrer"
    r.headers["X-Robots-Tag"] = "noindex, nofollow, noarchive"
    r.headers["Content-Security-Policy"] = ("default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; "
                                            "img-src 'self' data:; frame-src 'self'; object-src 'self'; frame-ancestors 'self'")
    r.headers["Cache-Control"] = "no-store"
    return r


@app.route("/robots.txt")
def robots():
    return Response("User-agent: *\nDisallow: /\n", mimetype="text/plain")


@app.route("/accesso", methods=["GET", "POST"])
def accesso():
    d = db()
    primo = d.execute("select count(*) from utenti").fetchone()[0] == 0
    errore = None
    if request.method == "POST":
        ip = ip_cliente()
        nome = (request.form.get("nome") or "").strip().lower()
        pw = request.form.get("password") or ""
        if troppi(TENTATIVI, ip, 6, 600):
            errore = "Troppi tentativi. Riprova fra dieci minuti."
        elif primo:
            codice = os.environ.get("PERMESSI_CODICE", "")
            if not codice or not secrets.compare_digest(request.form.get("codice", ""), codice):
                TENTATIVI.setdefault(ip, []).append(time.time())
                errore = "Codice di attivazione sbagliato."
            elif len(nome) < 3 or len(pw) < 10:
                errore = "Servono un nome di almeno 3 lettere e una password di almeno 10 caratteri."
            elif pw != request.form.get("password2"):
                errore = "Le due password non coincidono."
            else:
                d.execute("insert into utenti(nome, hash, creato) values(?,?,?)", (nome, generate_password_hash(pw), ora()))
                d.commit()
                session.clear()
                session.permanent = True
                session.update(utente=nome, csrf=secrets.token_hex(16))
                scrivi_registro("primo accesso", "creato l'utente amministratore")
                return redirect("/")
        else:
            u = d.execute("select * from utenti where nome=?", (nome,)).fetchone()
            if u and check_password_hash(u["hash"], pw):
                session.clear()
                session.permanent = True
                session.update(utente=nome, csrf=secrets.token_hex(16))
                scrivi_registro("accesso", ip)
                return redirect("/")
            TENTATIVI.setdefault(ip, []).append(time.time())
            errore = "Nome o password sbagliati."
    return render_template("accesso.html", primo=primo, errore=errore)


@app.route("/esci")
def esci():
    session.clear()
    return redirect("/accesso")


@app.route("/")
@protetto
def home():
    return render_template("app.html", utente=session["utente"], csrf=session["csrf"], ruolo=g.ruolo,
                           tipi=TIPI_BREVI, tipi_lunghi=TIPI)


# ---------------------------------------------------------------- richieste: regole comuni

DURATE = (432, 360)  # minuti di una giornata di permesso: 7 ore e 12 oppure 6 ore


def nome_tipo(t):
    return TIPI_BREVI.get(t, "Tipo da decidere")


def leggi_richiesta(src, serve_email=True, dal_team=False):
    """Controlla i dati di una richiesta. -> (dati, errori)
    Dal modulo pubblico il tipo non si sceglie (lo decide il team) e la durata è 7.12 o 6 ore a giornata;
    il team può anche scrivere un totale libero, per registrare le ore usate prima dell'app."""
    v = lambda k, n=120: re.sub(r"\s+", " ", str(src.get(k) or "")).strip()[:n]
    e, d = [], {}
    d["azione"] = "revoca" if v("azione") == "revoca" else "richiede"
    d["tipo"] = v("tipo") if dal_team else ""
    if dal_team and d["tipo"] not in TIPI:
        e.append("Scegli il tipo di permesso.")
    d["nome"] = v("nome", 80).upper()
    if len(d["nome"]) < 5 or " " not in d["nome"]:
        e.append("Scrivi cognome e nome.")
    d["matricola"] = v("matricola", 10)
    if not re.fullmatch(r"\d{3,8}", d["matricola"]):
        e.append("La matricola è fatta di sole cifre.")
    d["categoria"] = v("categoria", 20).upper()
    d["cf"] = v("cf", 16).upper().replace(" ", "")
    if not re.fullmatch(r"[A-Z0-9]{16}", d["cf"]):
        e.append("Il codice fiscale ha 16 caratteri.")
    d["uo"] = v("uo", 70).upper()
    if not d["uo"]:
        e.append("Indica l'Unità Operativa.")
    d["email"] = v("email", 120).lower()
    if (serve_email or d["email"]) and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-z]{2,}", d["email"]):
        e.append("L'indirizzo e-mail non è valido.")
    try:
        d["mese"], d["anno"] = int(v("mese")), int(v("anno"))
        assert 1 <= d["mese"] <= 12 and 2020 <= d["anno"] <= 2100
    except (ValueError, AssertionError):
        d["mese"], d["anno"] = 0, 0
        e.append("Scegli mese e anno.")
    giorni = sorted({int(x) for x in re.findall(r"\d+", v("giorni", 100))})
    if d["mese"]:
        ultimo = (date(d["anno"] + (d["mese"] == 12), d["mese"] % 12 + 1, 1) - timedelta(days=1)).day
        if not giorni or giorni[0] < 1 or giorni[-1] > ultimo:
            e.append("Indica il giorno o i giorni del permesso (per esempio: 24 oppure 24, 25).")
    d["giorni"] = ", ".join(str(x) for x in giorni)
    for k in ("dalle", "alle"):
        d[k] = v(k, 5)
        if d[k] and not re.fullmatch(r"([01]?\d|2[0-3])[:.][0-5]\d", d[k]):
            e.append("Gli orari vanno scritti come 08:00.")
        d[k] = d[k].replace(".", ":")
    durata = int(v("durata")) if v("durata").isdigit() else 0
    if durata in DURATE:
        d["minuti"] = durata * max(1, len(giorni))
        if d["dalle"] and not d["alle"] and len(giorni) == 1 and not e:
            fine = int(d["dalle"].split(":")[0]) * 60 + int(d["dalle"].split(":")[1]) + durata
            if fine < 24 * 60:
                d["alle"] = f"{fine // 60:02d}:{fine % 60:02d}"
    elif dal_team:
        try:
            d["minuti"] = int(v("ore") or 0) * 60 + int(v("minuti") or 0)
            assert 0 < d["minuti"] <= 400 * 60 and 0 <= int(v("minuti") or 0) < 60
        except (ValueError, AssertionError):
            d["minuti"] = 0
            e.append("Indica il totale delle ore.")
    else:
        d["minuti"] = 0
        e.append("Scegli la durata: 7 ore e 12 minuti oppure 6 ore.")
    d["note"] = v("note", 500)
    return d, e


def dati_modulo(r, protocollo=None, quando=None):
    d = dict(r)
    d.update(os_nome=imp("os_nome"), firmatario=imp("firmatario"), luogo=imp("luogo"),
             data=(quando or date.today()).strftime("%d/%m/%Y"), protocollo=protocollo or r["protocollo"])
    return d


def percorso_pdf(r):
    return os.path.join(DATI, "pdf", f"{r['id']}-{r['token'][:10]}.pdf")


def quando_dice(r):
    return f"{r['giorni']} {MESI[r['mese']]} {r['anno']}"


# ---------------------------------------------------------------- posta

def configurazione_posta():
    c = {k: imp(k) for k in ("smtp_host", "smtp_porta", "smtp_utente", "smtp_password", "smtp_mittente", "smtp_sicurezza")}
    c["team"] = [x for x in re.split(r"[,;\s]+", imp("mail_team")) if "@" in x]
    c["os_nome"] = imp("os_nome")
    return c


def spedisci(c, a, cc, oggetto, testo, allegato=None):
    """Spedisce subito. -> None se è andata, altrimenti il motivo."""
    if not c["smtp_host"] or not c["smtp_mittente"]:
        return "posta non configurata"
    dest = [x for x in dict.fromkeys(a + cc) if x]
    if not dest:
        return "nessun destinatario"
    m = EmailMessage()
    m["From"] = f"{c['os_nome']} <{c['smtp_mittente']}>"
    if a:
        m["To"] = ", ".join(a)
    if cc:
        m["Cc"] = ", ".join(x for x in cc if x not in a)
    m["Subject"] = oggetto
    m.set_content(testo)
    if allegato:
        m.add_attachment(allegato[1], maintype="application", subtype="pdf", filename=allegato[0])
    try:
        porta = int(c["smtp_porta"] or 587)
        if c["smtp_sicurezza"] == "ssl":
            s = smtplib.SMTP_SSL(c["smtp_host"], porta, timeout=25)
        else:
            s = smtplib.SMTP(c["smtp_host"], porta, timeout=25)
            if c["smtp_sicurezza"] == "starttls":
                s.starttls()
        with s:
            if c["smtp_utente"]:
                s.login(c["smtp_utente"], c["smtp_password"])
            s.send_message(m, to_addrs=dest)
    except Exception as err:  # la posta non deve mai far cadere l'app
        return f"errore: {str(err)[:160]}"
    return None


def spedisci_dopo(rid, a, cc, oggetto, testo, allegato=None):
    """Spedisce in secondo piano e scrive l'esito sulla richiesta."""
    c = configurazione_posta()

    def lavoro():
        esito = spedisci(c, a, cc, oggetto, testo, allegato)
        con = sqlite3.connect(DB)
        with con:
            if rid:
                con.execute("update richieste set mail_stato=? where id=?",
                            (esito or f"inviata il {datetime.now():%d/%m/%Y alle %H:%M}", rid))
            if esito:
                con.execute("insert into registro values(?,?,?,?)", (ora(), "posta", "mail non inviata", f"{oggetto}: {esito}"))
        con.close()
    if os.environ.get("PERMESSI_POSTA_SUBITO") == "1":
        lavoro()
    else:
        threading.Thread(target=lavoro, daemon=True).start()


FIRMA_MAIL = "\n\n{os_nome}\n(messaggio automatico del gestionale permessi)"


def indirizzo_base():
    return (imp("indirizzo") or request.url_root).rstrip("/")


# ---------------------------------------------------------------- modulo pubblico

@app.route("/r/<chiave>", methods=["GET", "POST"])
def modulo_pubblico(chiave):
    if not secrets.compare_digest(chiave, segreto("chiave_modulo", 12)):
        abort(404)
    oggi, errori, dati = date.today(), [], {}
    if request.method == "POST":
        ip = ip_cliente()
        if request.form.get("sito"):  # campo trappola: lo riempiono solo i programmi automatici
            return redirect(f"/r/{chiave}")
        if troppi(INVII, ip, 8, 3600):
            errori = ["Troppe richieste da questo collegamento: riprova fra un'ora."]
            dati = request.form
        else:
            dati, errori = leggi_richiesta(request.form)
            if request.form.get("consenso") != "1":
                errori.append("Serve la conferma sul trattamento dei dati.")
            if errori:
                dati = request.form
            else:
                INVII.setdefault(ip, []).append(time.time())
                token = secrets.token_urlsafe(18)
                d = db()
                cur = d.execute("insert into richieste(token, creata, azione, tipo, nome, matricola, categoria, cf, uo, email, giorni, "
                                "mese, anno, dalle, alle, minuti, note) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                                (token, ora(), dati["azione"], dati["tipo"], dati["nome"], dati["matricola"], dati["categoria"],
                                 dati["cf"], dati["uo"], dati["email"], dati["giorni"], dati["mese"], dati["anno"], dati["dalle"],
                                 dati["alle"], dati["minuti"], dati["note"]))
                d.commit()
                scrivi_registro("nuova richiesta", f"{dati['nome']}: {dati['azione']}, {quando_dice(dati)}, {ore_testo(dati['minuti'])}", chi="modulo")
                base, c = indirizzo_base(), configurazione_posta()
                cosa = f"{'Revoca' if dati['azione'] == 'revoca' else 'Richiesta'} di permesso sindacale"
                righe = (f"{dati['nome']} (matricola {dati['matricola']})\n"
                         f"Giorno/i: {quando_dice(dati)}\nTotale ore: {modulo.hmm(dati['minuti'])}\nU.O.: {dati['uo']}")
                spedisci_dopo(None, [dati["email"]], [], f"{cosa} ricevuta",
                              f"Abbiamo ricevuto la tua richiesta. Il team la valuta e ti risponde a questo indirizzo.\n\n{righe}\n\n"
                              f"Puoi seguire la richiesta qui:\n{base}/stato/{token}" + FIRMA_MAIL.format(os_nome=c["os_nome"]))
                if c["team"]:
                    spedisci_dopo(None, c["team"], [], f"Da valutare: {cosa.lower()} – {dati['nome']}",
                                  f"È arrivata una richiesta da valutare.\n\n{righe}\n" + (f"Nota: {dati['note']}\n" if dati["note"] else "")
                                  + f"\nApri il gestionale per approvarla o respingerla:\n{base}/" + FIRMA_MAIL.format(os_nome=c["os_nome"]))
                return redirect(f"/stato/{token}")
    return render_template("richiesta.html", mesi=MESI, oggi=oggi, errori=errori, d=dati,
                           os_nome=imp("os_nome"), anni=[oggi.year, oggi.year + 1])


def per_token(token):
    r = db().execute("select * from richieste where token=?", (token,)).fetchone()
    if not r:
        abort(404)
    return r


@app.route("/stato/<token>")
def stato(token):
    r = per_token(token)
    return render_template("stato.html", r=r, tipo=nome_tipo(r["tipo"]) if r["tipo"] else "Lo decide il team", quando=quando_dice(r), ore=modulo.hmm(r["minuti"]),
                           os_nome=imp("os_nome"), pdf=r["stato"] == "approvata" and os.path.exists(percorso_pdf(r)))


@app.route("/stato/<token>/permesso.pdf")
def stato_pdf(token):
    r = per_token(token)
    if r["stato"] != "approvata" or not os.path.exists(percorso_pdf(r)):
        abort(404)
    return send_file(percorso_pdf(r), mimetype="application/pdf", download_name=nome_file(r))


def nome_file(r):
    return f"permesso-{re.sub(r'[^A-Za-z]+', '-', r['nome']).strip('-').lower()}-{r['anno']}-{r['mese']:02d}-{r['id']}.pdf"


# ---------------------------------------------------------------- api del team

def riga(r):
    d = dict(r)
    d.pop("token", None)
    d.update(tipo_nome=nome_tipo(r["tipo"]), quando=quando_dice(r), ore=modulo.hmm(r["minuti"]), ore_testo=ore_testo(r["minuti"]))
    return d


def conti(anno):
    """Per ogni tipo: montante, minuti usati (approvati, revoche in meno) e in attesa."""
    d = db()
    out = {k: {"tipo": k, "nome": TIPI_BREVI[k], "montante": None, "usati": 0, "attesa": 0, "permessi": 0} for k in TIPI}
    for x in d.execute("select tipo, minuti from montanti where anno=?", (anno,)):
        if x["tipo"] in out:
            out[x["tipo"]]["montante"] = x["minuti"]
    for x in d.execute("select tipo, stato, azione, sum(minuti) m, count(*) n from richieste where anno=? and stato in ('approvata','attesa') "
                       "group by tipo, stato, azione", (anno,)):
        segno = -1 if x["azione"] == "revoca" else 1
        if x["tipo"] not in out:  # in attesa, tipo non ancora deciso dal team
            continue
        if x["stato"] == "approvata":
            out[x["tipo"]]["usati"] += segno * x["m"]
            out[x["tipo"]]["permessi"] += x["n"] if segno > 0 else 0
        elif segno > 0:
            out[x["tipo"]]["attesa"] += x["m"]
    for v in out.values():
        v["residuo"] = None if v["montante"] is None else v["montante"] - v["usati"]
    return out


@app.route("/api/stato")
@protetto
def api_stato():
    d = db()
    n = {x["stato"]: x["n"] for x in d.execute("select stato, count(*) n from richieste group by stato")}
    anni = sorted({x[0] for x in d.execute("select distinct anno from richieste union select distinct anno from montanti")} | {date.today().year}, reverse=True)
    return jsonify(conta=n, anni=anni, firma=os.path.exists(FIRMA), posta=bool(imp("smtp_host") and imp("smtp_mittente")),
                   team=bool(configurazione_posta()["team"]), link=f"{indirizzo_base()}/r/{segreto('chiave_modulo', 12)}")


@app.route("/api/richieste")
@protetto
def api_richieste():
    q, p = "select * from richieste where 1=1", []
    if request.args.get("stato") in ("attesa", "approvata", "respinta", "annullata"):
        q, p = q + " and stato=?", p + [request.args["stato"]]
    if request.args.get("anno", "").isdigit():
        q, p = q + " and anno=?", p + [int(request.args["anno"])]
    righe = [riga(x) for x in db().execute(q + " order by case stato when 'attesa' then 0 else 1 end, creata desc limit 800", p)]
    return jsonify(richieste=righe)


def trova(rid):
    r = db().execute("select * from richieste where id=?", (rid,)).fetchone()
    if not r:
        abort(404)
    return r


@app.route("/api/richiesta/<int:rid>")
@protetto
def api_richiesta(rid):
    r = trova(rid)
    tutti = conti(r["anno"])
    c = tutti.get(r["tipo"])
    altri = [riga(x) for x in db().execute("select * from richieste where matricola=? and id<>? order by anno desc, mese desc limit 12", (r["matricola"], rid))]
    doppie = [x for x in altri if x["anno"] == r["anno"] and x["mese"] == r["mese"] and x["stato"] in ("attesa", "approvata")
              and set(x["giorni"].split(", ")) & set(r["giorni"].split(", "))]
    return jsonify(r=riga(r), conto=c, conti=tutti, altri=altri, doppie=[x["id"] for x in doppie], firma=os.path.exists(FIRMA),
                   pubblico=f"{indirizzo_base()}/stato/{r['token']}", team=configurazione_posta()["team"],
                   os_nome=imp("os_nome"), file=nome_file(r))


@app.route("/api/richiesta/<int:rid>/modulo.pdf")
@protetto
def api_pdf(rid):
    r = trova(rid)
    if r["stato"] == "approvata" and os.path.exists(percorso_pdf(r)):
        return send_file(percorso_pdf(r), mimetype="application/pdf", download_name=nome_file(r))
    dm = dati_modulo(r)
    if r["stato"] == "attesa" and request.args.get("tipo") in TIPI:
        dm["tipo"] = request.args["tipo"]
    dati = modulo.crea(dm, FIRMA if os.path.exists(FIRMA) and r["stato"] == "attesa" else None)
    return Response(dati, mimetype="application/pdf", headers={"Content-Disposition": "inline; filename=anteprima.pdf"})


def approva(r, manda=True):
    """Numera, crea il PDF firmato, lo conserva e lo spedisce."""
    d = db()
    anno = date.today().year
    n = d.execute("select count(*) from richieste where protocollo like ?", (f"%/{anno}",)).fetchone()[0] + 1
    protocollo = f"{n}/{anno}"
    pdf = modulo.crea(dati_modulo(r, protocollo), FIRMA if os.path.exists(FIRMA) else None)
    with open(percorso_pdf(r), "wb") as f:
        f.write(pdf)
    d.execute("update richieste set stato='approvata', decisa=?, decisa_da=?, protocollo=?, motivo=null, mail_stato=? where id=?",
              (ora(), session["utente"], protocollo, "in invio…" if manda else "non richiesta", r["id"]))
    d.commit()
    scrivi_registro("approvata", f"n. {protocollo} · {r['nome']}: {r['azione']} {TIPI_BREVI[r['tipo']]}, {quando_dice(r)}, {ore_testo(r['minuti'])}")
    if manda:
        manda_permesso(trova(r["id"]), pdf)
    return protocollo


def manda_permesso(r, pdf=None):
    c = configurazione_posta()
    if pdf is None:
        with open(percorso_pdf(r), "rb") as f:
            pdf = f.read()
    revoca = r["azione"] == "revoca"
    testo = (f"{'La revoca del permesso' if revoca else 'Il permesso sindacale'} è stat{'a' if revoca else 'o'} approvat{'a' if revoca else 'o'}. "
             f"In allegato il modulo firmato (rif. {r['protocollo']}).\n\n"
             f"{r['nome']} (matricola {r['matricola']})\n{TIPI[r['tipo']]}\nGiorno/i: {quando_dice(r)}\nTotale ore: {modulo.hmm(r['minuti'])}\n"
             f"U.O.: {r['uo']}\n\nIl modulo va consegnato al Responsabile dell'Unità Operativa e alle Risorse Umane secondo le regole aziendali."
             + FIRMA_MAIL.format(os_nome=c["os_nome"]))
    spedisci_dopo(r["id"], [r["email"]] if r["email"] else [], c["team"],
                  f"{'Revoca permesso' if revoca else 'Permesso sindacale'} approvat{'a' if revoca else 'o'} – {r['nome']} – {quando_dice(r)}",
                  testo, (nome_file(r), pdf))


@app.route("/api/richiesta/<int:rid>/decidi", methods=["POST"])
@protetto
def api_decidi(rid):
    r, j = trova(rid), request.get_json(force=True)
    if r["stato"] != "attesa":
        return jsonify(errore="Questa richiesta è già stata decisa."), 409
    if j.get("esito") == "approva":
        tipo = j.get("tipo") or r["tipo"]
        if tipo not in TIPI:
            return jsonify(errore="Scegli il tipo di permesso prima di approvare."), 400
        if tipo != r["tipo"]:
            db().execute("update richieste set tipo=? where id=?", (tipo, rid))
            db().commit()
            r = trova(rid)
        return jsonify(ok=True, protocollo=approva(r))
    if j.get("esito") == "respingi":
        motivo = re.sub(r"\s+", " ", str(j.get("motivo") or "")).strip()[:400]
        if len(motivo) < 3:
            return jsonify(errore="Scrivi il motivo: arriva a chi ha fatto la richiesta."), 400
        db().execute("update richieste set stato='respinta', decisa=?, decisa_da=?, motivo=?, mail_stato='in invio…' where id=?",
                     (ora(), session["utente"], motivo, rid))
        db().commit()
        scrivi_registro("respinta", f"{r['nome']}: {quando_dice(r)} – {motivo}")
        c = configurazione_posta()
        spedisci_dopo(rid, [r["email"]] if r["email"] else [], c["team"], f"Richiesta di permesso non approvata – {r['nome']} – {quando_dice(r)}",
                      f"La richiesta non è stata approvata.\n\n{r['nome']} (matricola {r['matricola']})\n"
                      f"Giorno/i: {quando_dice(r)}\nTotale ore: {modulo.hmm(r['minuti'])}\n\nMotivo: {motivo}" + FIRMA_MAIL.format(os_nome=c["os_nome"]))
        return jsonify(ok=True)
    return jsonify(errore="Esito non valido."), 400


@app.route("/api/richiesta/<int:rid>/annulla", methods=["POST"])
@protetto
def api_annulla(rid):
    """Toglie un permesso già approvato: le ore tornano nel montante. Il PDF resta in archivio."""
    r = trova(rid)
    if r["stato"] != "approvata":
        return jsonify(errore="Si può annullare solo un permesso approvato."), 409
    motivo = re.sub(r"\s+", " ", str(request.get_json(force=True).get("motivo") or "")).strip()[:400]
    db().execute("update richieste set stato='annullata', motivo=?, decisa=?, decisa_da=? where id=?", (motivo, ora(), session["utente"], rid))
    db().commit()
    scrivi_registro("annullata", f"n. {r['protocollo']} · {r['nome']}: {quando_dice(r)}, {ore_testo(r['minuti'])} – {motivo}")
    return jsonify(ok=True)


@app.route("/api/richiesta/<int:rid>/rimanda", methods=["POST"])
@protetto
def api_rimanda(rid):
    r = trova(rid)
    if r["stato"] != "approvata" or not os.path.exists(percorso_pdf(r)):
        return jsonify(errore="Non c'è un modulo da spedire."), 409
    db().execute("update richieste set mail_stato='in invio…' where id=?", (rid,))
    db().commit()
    manda_permesso(r)
    return jsonify(ok=True)


@app.route("/api/richiesta", methods=["POST"])
@protetto
def api_nuova():
    """Permesso inserito dal team: è già approvato. Serve anche a registrare le ore usate prima dell'app."""
    j = request.get_json(force=True)
    dati, errori = leggi_richiesta(j, serve_email=False, dal_team=True)
    if errori:
        return jsonify(errore=" ".join(errori)), 400
    d = db()
    cur = d.execute("insert into richieste(token, creata, azione, tipo, nome, matricola, categoria, cf, uo, email, giorni, mese, anno, "
                    "dalle, alle, minuti, note, origine) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,'team')",
                    (secrets.token_urlsafe(18), ora(), dati["azione"], dati["tipo"], dati["nome"], dati["matricola"], dati["categoria"],
                     dati["cf"], dati["uo"], dati["email"], dati["giorni"], dati["mese"], dati["anno"], dati["dalle"], dati["alle"],
                     dati["minuti"], dati["note"]))
    d.commit()
    return jsonify(ok=True, id=cur.lastrowid, protocollo=approva(trova(cur.lastrowid), manda=bool(j.get("manda"))))


@app.route("/api/anagrafica")
@protetto
def api_anagrafica():
    """Le persone già viste, per riempire in fretta il modulo del team."""
    righe = db().execute("select nome, matricola, categoria, cf, uo, email, max(creata) from richieste group by matricola order by nome").fetchall()
    return jsonify(persone=[dict(x) for x in righe])


@app.route("/api/rendiconto")
@protetto
def api_rendiconto():
    anno = int(request.args.get("anno") or date.today().year)
    d, c = db(), conti(anno)
    mesi = {k: [0] * 12 for k in TIPI}
    persone, uo = {}, {}
    for x in d.execute("select * from richieste where anno=? and stato='approvata'", (anno,)):
        m = x["minuti"] * (-1 if x["azione"] == "revoca" else 1)
        mesi[x["tipo"]][x["mese"] - 1] += m
        p = persone.setdefault(x["matricola"], {"matricola": x["matricola"], "nome": x["nome"], "uo": x["uo"], "totale": 0, "permessi": 0,
                                                "tipi": {k: 0 for k in TIPI}, "ultimo": ""})
        p["totale"] += m
        p["tipi"][x["tipo"]] += m
        p["permessi"] += 1 if m > 0 else 0
        p["nome"], p["uo"] = x["nome"], x["uo"]
        p["ultimo"] = max(p["ultimo"], f"{x['anno']}-{x['mese']:02d}")
        u = uo.setdefault(x["uo"], {"uo": x["uo"], "totale": 0, "permessi": 0, "persone": set()})
        u["totale"] += m
        u["permessi"] += 1 if m > 0 else 0
        u["persone"].add(x["matricola"])
    oggi = date.today()
    trascorsi = 12 if anno < oggi.year else (oggi.month if anno == oggi.year else 0)
    avvisi = []
    for k in CON_MONTANTE:
        v = c[k]
        v["ritmo"] = round(v["usati"] / trascorsi) if trascorsi else None
        v["fine_anno"] = None
        if v["montante"] is None:
            if v["usati"] or v["attesa"]:
                avvisi.append({"g": "medio", "t": f"{v['nome']}: ci sono ore usate ma manca il montante del {anno}."})
            continue
        if trascorsi and anno == oggi.year:
            v["fine_anno"] = v["montante"] - round(v["usati"] / trascorsi * 12)
            if v["ritmo"] and v["residuo"] > 0 and v["fine_anno"] < 0:
                finisce = oggi.month + v["residuo"] / v["ritmo"]
                avvisi.append({"g": "medio", "t": f"{v['nome']}: a questo ritmo il montante finisce verso {MESI[min(12, int(finisce) + 1)]}."})
        if v["residuo"] < 0:
            avvisi.append({"g": "alto", "t": f"{v['nome']}: montante superato di {ore_testo(-v['residuo'])}."})
        elif v["montante"] and v["residuo"] <= v["montante"] * 0.15:
            avvisi.append({"g": "alto", "t": f"{v['nome']}: resta meno del 15% del montante ({ore_testo(v['residuo'])})."})
        if v["attesa"] and v["residuo"] - v["attesa"] < 0 <= v["residuo"]:
            avvisi.append({"g": "medio", "t": f"{v['nome']}: le richieste in attesa ({ore_testo(v['attesa'])}) superano il residuo."})
    senza = d.execute("select coalesce(sum(minuti), 0) m, count(*) n from richieste where anno=? and stato='attesa' and tipo=''", (anno,)).fetchone()
    if senza["n"]:
        avvisi.append({"g": "medio", "t": f"Richieste in attesa senza tipo: {senza['n']} ({ore_testo(senza['m'])}). Entrano nei conti quando le approvi."})
    for u in uo.values():
        u["persone"] = len(u["persone"])
    return jsonify(anno=anno, tipi=list(c.values()), mesi=mesi, avvisi=avvisi, trascorsi=trascorsi,
                   persone=sorted(persone.values(), key=lambda p: -p["totale"]), uo=sorted(uo.values(), key=lambda u: -u["totale"]))


@app.route("/api/montante", methods=["POST"])
@protetto
def api_montante():
    j = request.get_json(force=True)
    try:
        anno, tipo = int(j["anno"]), j["tipo"]
        minuti = int(j.get("ore") or 0) * 60 + int(j.get("minuti") or 0)
        assert tipo in CON_MONTANTE and 2020 <= anno <= 2100 and 0 <= minuti < 6000000
    except (KeyError, ValueError, TypeError, AssertionError):
        return jsonify(errore="Montante non valido."), 400
    db().execute("insert into montanti values(?,?,?) on conflict(anno, tipo) do update set minuti=excluded.minuti", (anno, tipo, minuti))
    db().commit()
    scrivi_registro("montante", f"{TIPI_BREVI[tipo]} {anno}: {ore_testo(minuti)}")
    return jsonify(ok=True)


@app.route("/api/esporta.csv")
@protetto
def api_esporta():
    anno = int(request.args.get("anno") or date.today().year)
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";")
    w.writerow(["Rif.", "Stato", "Richiede/revoca", "Tipo", "Cognome e nome", "Matricola", "Categoria", "U.O.", "Giorni", "Mese", "Anno",
                "Dalle", "Alle", "Ore (h.mm)", "Ore decimali", "Richiesta il", "Decisa il", "Decisa da", "Motivo", "Origine"])
    for x in db().execute("select * from richieste where anno=? order by mese, giorni, id", (anno,)):
        w.writerow([x["protocollo"] or "", x["stato"], x["azione"], nome_tipo(x["tipo"]) if x["tipo"] else "", x["nome"], x["matricola"], x["categoria"], x["uo"],
                    x["giorni"], MESI[x["mese"]], x["anno"], x["dalle"], x["alle"], modulo.hmm(x["minuti"]),
                    f"{x['minuti'] / 60:.2f}".replace(".", ","), x["creata"][:10], (x["decisa"] or "")[:10], x["decisa_da"] or "",
                    x["motivo"] or "", x["origine"]])
    scrivi_registro("esportato CSV", str(anno))
    return Response("﻿" + buf.getvalue(), mimetype="text/csv", headers={"Content-Disposition": f"attachment; filename=permessi-{anno}.csv"})


# ---------------------------------------------------------------- impostazioni

MODIFICABILI = ("os_nome", "firmatario", "luogo", "mail_team", "smtp_host", "smtp_porta", "smtp_utente", "smtp_mittente",
                "smtp_sicurezza", "indirizzo")


@app.route("/api/impostazioni", methods=["GET", "POST"])
@protetto
def api_impostazioni():
    if request.method == "POST":
        j = request.get_json(force=True)
        for k in MODIFICABILI:
            if k in j:
                metti_imp(k, str(j[k]).strip()[:300])
        if j.get("smtp_password"):
            metti_imp("smtp_password", str(j["smtp_password"])[:300])
        scrivi_registro("impostazioni modificate", ", ".join(k for k in j if k in MODIFICABILI or k == "smtp_password"))
    v = {k: imp(k) for k in MODIFICABILI}
    v["smtp_password_presente"] = bool(imp("smtp_password"))
    return jsonify(v)


@app.route("/api/posta/prova", methods=["POST"])
@protetto
def api_posta_prova():
    a = str(request.get_json(force=True).get("a") or "").strip()
    if "@" not in a:
        return jsonify(errore="Scrivi l'indirizzo a cui mandare la prova."), 400
    c = configurazione_posta()
    esito = spedisci(c, [a], [], "Prova del gestionale permessi", "Se leggi questo messaggio, la posta del gestionale funziona." + FIRMA_MAIL.format(os_nome=c["os_nome"]))
    return jsonify(ok=esito is None, errore=esito)


@app.route("/api/firma", methods=["GET", "POST", "DELETE"])
@protetto
def api_firma():
    if request.method == "GET":
        if not os.path.exists(FIRMA):
            abort(404)
        return send_file(FIRMA, mimetype="image/png")
    if request.method == "DELETE":
        if os.path.exists(FIRMA):
            os.remove(FIRMA)
        scrivi_registro("firma tolta")
        return jsonify(ok=True)
    f = request.files.get("file")
    if not f:
        return jsonify(errore="Scegli l'immagine della firma."), 400
    try:
        from PIL import Image
        im = Image.open(f.stream)
        im.load()
        if im.width * im.height > 30_000_000:
            raise ValueError
        im = im.convert("RGBA")
        if im.getextrema()[3][0] == 255:  # sfondo pieno: il bianco diventa trasparente
            grigio = im.convert("L")
            alfa = grigio.point(lambda v: 0 if v > 205 else min(255, int((205 - v) * 2.2)))
            im = Image.new("RGBA", im.size, (15, 15, 25, 0))
            im.putalpha(alfa)
        riquadro = im.getchannel("A").getbbox()
        if not riquadro:
            raise ValueError
        im = im.crop(riquadro)
        im.thumbnail((1400, 700))
        os.makedirs(DATI, exist_ok=True)
        im.save(FIRMA, "PNG")
    except Exception:
        return jsonify(errore="Non riesco a leggere l'immagine: usa un PNG o un JPG con la sola firma."), 400
    scrivi_registro("firma caricata")
    return jsonify(ok=True)


@app.route("/api/chiave", methods=["POST"])
@protetto
def api_chiave():
    metti_imp("chiave_modulo", secrets.token_urlsafe(12))
    scrivi_registro("rigenerato il link del modulo")
    return jsonify(ok=True)


@app.route("/api/registro")
@protetto
def api_registro():
    return jsonify(voci=[dict(r) for r in db().execute("select * from registro order by quando desc limit 300")])


@app.route("/api/password", methods=["POST"])
@protetto
def api_password():
    j = request.get_json(force=True)
    u = db().execute("select * from utenti where nome=?", (session["utente"],)).fetchone()
    if not check_password_hash(u["hash"], j.get("vecchia") or ""):
        return jsonify(errore="La password attuale non è giusta."), 400
    if len(j.get("nuova") or "") < 10:
        return jsonify(errore="La nuova password deve avere almeno 10 caratteri."), 400
    db().execute("update utenti set hash=? where id=?", (generate_password_hash(j["nuova"]), u["id"]))
    db().commit()
    scrivi_registro("cambiata password")
    return jsonify(ok=True)


@app.route("/api/utenti", methods=["GET", "POST"])
@protetto
def api_utenti():
    d = db()
    if request.method == "POST":
        j = request.get_json(force=True)
        nome, pw = (j.get("nome") or "").strip().lower(), j.get("password") or ""
        if j.get("elimina"):
            if nome == session["utente"]:
                return jsonify(errore="Non puoi eliminare l'utente con cui sei entrato."), 400
            d.execute("delete from utenti where nome=?", (nome,))
            d.commit()
            scrivi_registro("eliminato utente", nome)
        else:
            if len(nome) < 3 or len(pw) < 10:
                return jsonify(errore="Servono un nome di almeno 3 lettere e una password di almeno 10 caratteri."), 400
            if d.execute("select 1 from utenti where nome=?", (nome,)).fetchone():
                return jsonify(errore="Esiste già un utente con questo nome."), 400
            ruolo = "lettore" if j.get("ruolo") == "lettore" else "gestore"
            d.execute("insert into utenti(nome, hash, creato, ruolo) values(?,?,?,?)", (nome, generate_password_hash(pw), ora(), ruolo))
            d.commit()
            scrivi_registro("creato utente", f"{nome} ({'sola consultazione' if ruolo == 'lettore' else 'può decidere'})")
    return jsonify(utenti=[dict(r) for r in d.execute("select nome, creato, ruolo from utenti order by nome")])


@app.route("/api/copia")
@protetto
def api_copia():
    if g.ruolo != "gestore":
        return jsonify(errore="Il tuo profilo è di sola consultazione."), 403
    with tempfile.NamedTemporaryFile(suffix=".sqlite", delete=False) as tmp:
        pass
    dst = sqlite3.connect(tmp.name)
    db().backup(dst)
    dst.close()
    with open(tmp.name, "rb") as f:
        dati = f.read()
    os.unlink(tmp.name)
    scrivi_registro("scaricata copia di sicurezza")
    return send_file(io.BytesIO(dati), as_attachment=True, mimetype="application/octet-stream", download_name=f"permessi-{date.today()}.sqlite")


@app.errorhandler(404)
def non_trovata(_e):
    if request.path.startswith("/api/"):
        return jsonify(errore="Non trovato."), 404
    return Response("<!doctype html><meta charset=utf-8><title>Pagina non trovata</title><body style='font:16px system-ui;padding:40px'>"
                    "Pagina non trovata. Controlla il link che hai ricevuto.", status=404, mimetype="text/html")


@app.errorhandler(413)
def troppo_grande(_e):
    return jsonify(errore="Il file è troppo grande (massimo 6 MB)."), 413


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 8001)), debug=False)
