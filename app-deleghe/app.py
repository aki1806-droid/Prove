"""Deleghe CISL FP — archivio mensile degli elenchi e statistiche comparative.

Flask + SQLite. I PDF caricati vengono letti e poi buttati: nel database restano
solo i dati. Tutto è dietro accesso con password.
"""
import csv
import io
import os
import re
import secrets
import sqlite3
import tempfile
import time
from datetime import datetime, timedelta
from functools import wraps

from flask import Flask, Response, g, jsonify, redirect, render_template, request, send_file, session
from werkzeug.security import check_password_hash, generate_password_hash

import parser as elenco

DATI = os.environ.get("DELEGHE_DATI", os.path.join(os.path.dirname(os.path.abspath(__file__)), "dati"))
DB = os.path.join(DATI, "deleghe.sqlite")
MESI = ["", "gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre",
        "ottobre", "novembre", "dicembre"]

app = Flask(__name__)
app.config.update(
    MAX_CONTENT_LENGTH=25 * 1024 * 1024,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("DELEGHE_HTTP") != "1",
    SESSION_COOKIE_NAME="deleghe",
    PERMANENT_SESSION_LIFETIME=timedelta(hours=12),
)

SCHEMA = """
create table if not exists utenti(id integer primary key, nome text unique not null, hash text not null, creato text not null);
create table if not exists elenchi(id integer primary key, anno int not null, mese int not null, file text,
  caricato text not null, da text, righe int not null, somma real not null, dichiarato real, unique(anno, mese));
create table if not exists righe(elenco int not null references elenchi(id) on delete cascade, matricola text not null,
  cognome text, nome text, qualifica text, profilo text, sede text, trattenuta real not null, primary key(elenco, matricola));
create index if not exists righe_matricola on righe(matricola);
create table if not exists note(matricola text primary key, esito text, testo text, aggiornata text, da text);
create table if not exists registro(quando text not null, chi text, cosa text not null, dettaglio text);
create table if not exists sigle(anno int not null, mese int not null, sigla text not null, iscritti int not null,
  caricato text, da text, primary key(anno, mese, sigla));
create table if not exists impostazioni(chiave text primary key, valore text);
"""


def db():
    if "db" not in g:
        os.makedirs(DATI, exist_ok=True)
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
        g.db.execute("pragma foreign_keys=on")
        g.db.execute("pragma journal_mode=wal")
        g.db.executescript(SCHEMA)
    return g.db


@app.teardown_appcontext
def _chiudi(_e):
    d = g.pop("db", None)
    if d is not None:
        d.close()


def chiave_segreta():
    d = db()
    r = d.execute("select valore from impostazioni where chiave='segreto'").fetchone()
    if not r:
        d.execute("insert into impostazioni values('segreto', ?)", (secrets.token_hex(32),))
        d.commit()
        r = d.execute("select valore from impostazioni where chiave='segreto'").fetchone()
    return r[0]


with app.app_context():
    app.secret_key = chiave_segreta()


def scrivi_registro(cosa, dettaglio=""):
    db().execute("insert into registro values(?,?,?,?)",
                 (datetime.now().isoformat(timespec="seconds"), session.get("utente"), cosa, dettaglio))
    db().commit()


# ---------------------------------------------------------------- accesso

TENTATIVI = {}


def troppi_tentativi(ip):
    ora = time.time()
    v = [t for t in TENTATIVI.get(ip, []) if ora - t < 600]
    TENTATIVI[ip] = v
    return len(v) >= 6


def ip_cliente():
    return (request.headers.get("X-Forwarded-For", request.remote_addr or "").split(",")[0]).strip()


def protetto(f):
    @wraps(f)
    def w(*a, **k):
        if not session.get("utente"):
            if request.path.startswith("/api/"):
                return jsonify(errore="Sessione scaduta: accedi di nuovo."), 401
            return redirect("/accesso")
        if request.method not in ("GET", "HEAD") and request.headers.get("X-Deleghe") != session.get("csrf"):
            return jsonify(errore="Richiesta non valida: ricarica la pagina."), 403
        return f(*a, **k)
    return w


@app.after_request
def intestazioni(r):
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["X-Frame-Options"] = "DENY"
    r.headers["Referrer-Policy"] = "no-referrer"
    r.headers["X-Robots-Tag"] = "noindex, nofollow, noarchive"
    r.headers["Content-Security-Policy"] = ("default-src 'self'; style-src 'self' 'unsafe-inline'; "
                                            "script-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'")
    if request.path.startswith("/api/") or session.get("utente"):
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
        if troppi_tentativi(ip):
            errore = "Troppi tentativi. Riprova fra dieci minuti."
        elif primo:
            codice = os.environ.get("DELEGHE_CODICE", "")
            if not codice or not secrets.compare_digest(request.form.get("codice", ""), codice):
                TENTATIVI.setdefault(ip, []).append(time.time())
                errore = "Codice di attivazione sbagliato."
            elif len(nome) < 3 or len(pw) < 10:
                errore = "Servono un nome di almeno 3 lettere e una password di almeno 10 caratteri."
            elif pw != request.form.get("password2"):
                errore = "Le due password non coincidono."
            else:
                d.execute("insert into utenti(nome, hash, creato) values(?,?,?)",
                          (nome, generate_password_hash(pw), datetime.now().isoformat(timespec="seconds")))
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
    return render_template("app.html", utente=session["utente"], csrf=session["csrf"])


# ---------------------------------------------------------------- dati

def nz(s):
    return (s or "").replace(" ", "").upper()


def elenchi():
    return [dict(r) for r in db().execute("select * from elenchi order by anno, mese")]


def righe_di(eid):
    return {r["matricola"]: dict(r) for r in db().execute("select * from righe where elenco=?", (eid,))}


def etichetta(e):
    return f"{MESI[e['mese']]} {e['anno']}"


def confronta(a, b):
    """Confronto matricola per matricola fra l'elenco a (prima) e b (dopo)."""
    A, B = righe_di(a["id"]), righe_di(b["id"])
    out = []
    for m in set(A) | set(B):
        x, y = A.get(m), B.get(m)
        r = y or x
        v = []
        if x and y:
            if nz(x["sede"]) != nz(y["sede"]):
                v.append("sede")
            if abs(x["trattenuta"] - y["trattenuta"]) > 0.004:
                v.append("trattenuta")
            if x["profilo"] != y["profilo"]:
                v.append("profilo")
        out.append({"m": m, "c": r["cognome"], "n": r["nome"], "q": r["profilo"],
                    "qo": x["profilo"] if x else None,
                    "so": x["sede"] if x else None, "sn": y["sede"] if y else None,
                    "to": x["trattenuta"] if x else None, "tn": y["trattenuta"] if y else None,
                    "st": "nuova" if not x else "cessata" if not y else "invariata", "v": v})
    out.sort(key=lambda r: (r["c"], r["n"]))
    return out


def trova(chiave):
    try:
        anno, mese = (int(x) for x in chiave.split("-"))
    except Exception:
        return None
    r = db().execute("select * from elenchi where anno=? and mese=?", (anno, mese)).fetchone()
    return dict(r) if r else None


@app.route("/api/panoramica")
@protetto
def panoramica():
    E = elenchi()
    d = db()
    mesi, prec = [], None
    for e in E:
        cur = {r[0] for r in d.execute("select matricola from righe where elenco=?", (e["id"],))}
        zero = d.execute("select count(*) from righe where elenco=? and trattenuta=0", (e["id"],)).fetchone()[0]
        consecutivo = bool(prec) and (prec["e"]["anno"] * 12 + prec["e"]["mese"] + 1 == e["anno"] * 12 + e["mese"])
        mesi.append({"k": f"{e['anno']}-{e['mese']:02d}", "anno": e["anno"], "mese": e["mese"], "nome": etichetta(e),
                     "righe": e["righe"], "somma": e["somma"], "dichiarato": e["dichiarato"], "zero": zero,
                     "caricato": e["caricato"], "da": e["da"], "file": e["file"], "id": e["id"],
                     "nuove": len(cur - prec["m"]) if prec else None,
                     "cessate": len(prec["m"] - cur) if prec else None,
                     "consecutivo": consecutivo})
        prec = {"e": e, "m": cur}
    anni = {}
    for m in mesi:
        a = anni.setdefault(m["anno"], {"anno": m["anno"], "mesi": 0, "incasso": 0.0, "nuove": 0, "cessate": 0,
                                        "inizio": m["righe"], "fine": m["righe"], "media": 0, "primo": m["nome"],
                                        "ultimo": m["nome"], "max": m["righe"], "min": m["righe"]})
        a["mesi"] += 1
        a["incasso"] = round(a["incasso"] + m["somma"], 2)
        a["nuove"] += m["nuove"] or 0
        a["cessate"] += m["cessate"] or 0
        a["fine"], a["ultimo"] = m["righe"], m["nome"]
        a["media"] += m["righe"]
        a["max"], a["min"] = max(a["max"], m["righe"]), min(a["min"], m["righe"])
    for a in anni.values():
        a["media"] = round(a["media"] / a["mesi"], 1)
        a["media_incasso"] = round(a["incasso"] / a["mesi"], 2)
    persone = d.execute("select count(distinct matricola) from righe").fetchone()[0]
    return jsonify(mesi=mesi, anni=sorted(anni.values(), key=lambda a: a["anno"]), persone=persone)


@app.route("/api/confronto")
@protetto
def api_confronto():
    a, b = trova(request.args.get("a", "")), trova(request.args.get("b", ""))
    if not a or not b:
        return jsonify(errore="Scegli due mesi caricati."), 400
    righe = confronta(a, b)
    note = {r["matricola"]: dict(r) for r in db().execute("select * from note")}
    for r in righe:
        if r["m"] in note:
            r["nota"] = {"esito": note[r["m"]]["esito"], "testo": note[r["m"]]["testo"]}
    return jsonify(a={"k": request.args["a"], "nome": etichetta(a), "righe": a["righe"], "somma": a["somma"]},
                   b={"k": request.args["b"], "nome": etichetta(b), "righe": b["righe"], "somma": b["somma"]}, righe=righe)


@app.route("/api/ripartizione")
@protetto
def ripartizione():
    campo = "sede" if request.args.get("per") == "sede" else "profilo"
    E = elenchi()
    tab = {}
    for i, e in enumerate(E):
        for r in db().execute(f"select {campo} k, count(*) n, sum(trattenuta) s from righe where elenco=? group by {campo}", (e["id"],)):
            # la stessa sede a volte è scritta con spazi diversi da un mese all'altro
            t = tab.setdefault(nz(r["k"]), {"k": "", "n": [0] * len(E), "s": [0.0] * len(E)})
            t["k"] = r["k"] or "(senza)"
            t["n"][i] += r["n"]
            t["s"][i] = round(t["s"][i] + r["s"], 2)
    return jsonify(mesi=[{"k": f"{e['anno']}-{e['mese']:02d}", "nome": etichetta(e)} for e in E],
                   voci=sorted(tab.values(), key=lambda t: -t["n"][-1] if E else 0))


@app.route("/api/cerca")
@protetto
def cerca():
    q = [p for p in (request.args.get("q") or "").upper().split() if p][:5]
    if not q:
        return jsonify(persone=[])
    cond = " and ".join(["(cognome||' '||nome||' '||matricola||' '||coalesce(sede,'')) like ?"] * len(q))
    sql = f"""select r.matricola, r.cognome, r.nome, r.profilo, r.sede, e.anno, e.mese,
              (select count(*) from righe x where x.matricola=r.matricola) mesi
              from righe r join elenchi e on e.id=r.elenco
              where r.elenco=(select max(x.elenco) from righe x join elenchi y on y.id=x.elenco where x.matricola=r.matricola
                              and y.anno*12+y.mese=(select max(z.anno*12+z.mese) from righe w join elenchi z on z.id=w.elenco where w.matricola=r.matricola))
              and {cond} order by r.cognome, r.nome limit 60"""
    ultimo = db().execute("select max(anno*12+mese) from elenchi").fetchone()[0]
    out = []
    for r in db().execute(sql, [f"%{p}%" for p in q]):
        d = dict(r)
        d["attiva"] = r["anno"] * 12 + r["mese"] == ultimo
        d["ultimo"] = f"{MESI[r['mese']]} {r['anno']}"
        out.append(d)
    return jsonify(persone=out)


@app.route("/api/persona/<matricola>")
@protetto
def persona(matricola):
    E = elenchi()
    pres = {r["elenco"]: dict(r) for r in db().execute("select * from righe where matricola=?", (matricola,))}
    if not pres:
        return jsonify(errore="Matricola non trovata."), 404
    storia = [{"k": f"{e['anno']}-{e['mese']:02d}", "nome": etichetta(e), "presente": e["id"] in pres,
               "sede": pres[e["id"]]["sede"] if e["id"] in pres else None,
               "profilo": pres[e["id"]]["profilo"] if e["id"] in pres else None,
               "trattenuta": pres[e["id"]]["trattenuta"] if e["id"] in pres else None} for e in E]
    ult = [pres[e["id"]] for e in E if e["id"] in pres][-1]
    nota = db().execute("select * from note where matricola=?", (matricola,)).fetchone()
    return jsonify(matricola=matricola, cognome=ult["cognome"], nome=ult["nome"], qualifica=ult["qualifica"], storia=storia,
                   versato=round(sum(p["trattenuta"] for p in pres.values()), 2), nota=dict(nota) if nota else None)


@app.route("/api/nota", methods=["POST"])
@protetto
def salva_nota():
    j = request.get_json(force=True)
    m = str(j.get("matricola") or "")
    if not db().execute("select 1 from righe where matricola=? limit 1", (m,)).fetchone():
        return jsonify(errore="Matricola non trovata."), 404
    db().execute("insert into note values(?,?,?,?,?) on conflict(matricola) do update set esito=excluded.esito, "
                 "testo=excluded.testo, aggiornata=excluded.aggiornata, da=excluded.da",
                 (m, (j.get("esito") or "")[:40], (j.get("testo") or "")[:2000],
                  datetime.now().isoformat(timespec="seconds"), session["utente"]))
    db().commit()
    return jsonify(ok=True)


@app.route("/api/carica", methods=["POST"])
@protetto
def carica():
    f = request.files.get("file")
    if not f or not f.filename.lower().endswith(".pdf"):
        return jsonify(errore="Scegli un file PDF."), 400
    with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
        f.save(tmp.name)
        try:
            d = elenco.leggi(tmp.name)
        except elenco.ErroreElenco as e:
            return jsonify(errore=str(e)), 400
    anno = int(request.form.get("anno") or d["anno"] or 0)
    mese = int(request.form.get("mese") or d["mese"] or 0)
    if not (2000 <= anno <= 2100 and 1 <= mese <= 12):
        return jsonify(errore="Non ho riconosciuto il mese dell'elenco: indicalo tu.", serve_mese=True), 400
    avvisi = []
    if d["totale_dichiarato"] is None:
        avvisi.append("Nel PDF non c'è la riga del totale: non ho potuto fare il controllo sulla somma.")
    elif abs(d["totale_dichiarato"] - d["somma"]) > 0.005:
        avvisi.append(f"La somma delle righe ({d['somma']:.2f} €) non coincide con il totale scritto nel PDF "
                      f"({d['totale_dichiarato']:.2f} €): controlla l'elenco.")
    con = db()
    gia = con.execute("select * from elenchi where anno=? and mese=?", (anno, mese)).fetchone()
    if gia and request.form.get("sostituisci") != "1":
        return jsonify(errore=f"{MESI[mese].capitalize()} {anno} è già in archivio ({gia['righe']} deleghe).",
                       gia_presente=True, anno=anno, mese=mese, righe=len(d["righe"]), somma=d["somma"]), 409
    if gia:
        con.execute("delete from elenchi where id=?", (gia["id"],))
    cur = con.execute("insert into elenchi(anno, mese, file, caricato, da, righe, somma, dichiarato) values(?,?,?,?,?,?,?,?)",
                      (anno, mese, os.path.basename(f.filename)[:200], datetime.now().isoformat(timespec="seconds"),
                       session["utente"], len(d["righe"]), d["somma"], d["totale_dichiarato"]))
    con.executemany("insert into righe values(?,?,?,?,?,?,?,?)",
                    [(cur.lastrowid, r["matricola"], r["cognome"], r["nome"], r["qualifica"], r["profilo"], r["sede"],
                      r["trattenuta"]) for r in d["righe"]])
    con.commit()
    scrivi_registro("sostituito elenco" if gia else "caricato elenco", f"{MESI[mese]} {anno}: {len(d['righe'])} deleghe, {d['somma']:.2f} €")
    return jsonify(ok=True, k=f"{anno}-{mese:02d}", nome=f"{MESI[mese]} {anno}", righe=len(d["righe"]), somma=d["somma"],
                   dichiarato=d["totale_dichiarato"], avvisi=avvisi, sostituito=bool(gia))


@app.route("/api/elenco/<chiave>", methods=["DELETE"])
@protetto
def elimina(chiave):
    e = trova(chiave)
    if not e:
        return jsonify(errore="Elenco non trovato."), 404
    db().execute("delete from elenchi where id=?", (e["id"],))
    db().commit()
    scrivi_registro("eliminato elenco", etichetta(e))
    return jsonify(ok=True)


def norm_sigla(x):
    return re.sub(r"\s+", " ", str(x or "").strip().upper())[:60]


@app.route("/api/sigle", methods=["GET", "POST"])
@protetto
def sigle():
    """Iscritti per sigla sindacale, mese per mese (dati aggregati dei tabulati aziendali)."""
    d = db()
    if request.method == "POST":
        j = request.get_json(force=True)
        try:
            anno, mese = int(j.get("anno")), int(j.get("mese"))
        except (TypeError, ValueError):
            anno = mese = 0
        if not (2000 <= anno <= 2100 and 1 <= mese <= 12):
            return jsonify(errore="Indica mese e anno del tabulato."), 400
        righe = {}
        for x in j.get("righe") or []:
            try:
                n, v = norm_sigla(x.get("sigla")), int(x.get("iscritti"))
            except (TypeError, ValueError, AttributeError):
                continue
            if n and 0 <= v < 1000000:
                righe[n] = v
        if not righe:
            return jsonify(errore="Non ho trovato righe valide: scrivi una sigla per riga, con il numero di iscritti."), 400
        ora = datetime.now().isoformat(timespec="seconds")
        d.execute("delete from sigle where anno=? and mese=?", (anno, mese))
        d.executemany("insert into sigle values(?,?,?,?,?,?)", [(anno, mese, n, v, ora, session["utente"]) for n, v in righe.items()])
        d.commit()
        scrivi_registro("salvato tabulato sigle", f"{MESI[mese]} {anno}: {len(righe)} sigle")
    mesi, tab = {}, {}
    for x in d.execute("select * from sigle order by anno, mese"):
        k = f"{x['anno']}-{x['mese']:02d}"
        mesi[k] = f"{MESI[x['mese']]} {x['anno']}"
        tab.setdefault(x["sigla"], {})[k] = x["iscritti"]
    return jsonify(mesi=[{"k": k, "nome": n} for k, n in mesi.items()], sigle=tab,
                   cisl_elenco={f"{e['anno']}-{e['mese']:02d}": e["righe"] for e in elenchi()})


@app.route("/api/sigle/<chiave>", methods=["DELETE"])
@protetto
def elimina_sigle(chiave):
    try:
        anno, mese = (int(x) for x in chiave.split("-"))
    except ValueError:
        return jsonify(errore="Mese non valido."), 400
    db().execute("delete from sigle where anno=? and mese=?", (anno, mese))
    db().commit()
    scrivi_registro("eliminato tabulato sigle", chiave)
    return jsonify(ok=True)


@app.route("/api/registro")
@protetto
def registro():
    return jsonify(voci=[dict(r) for r in db().execute("select * from registro order by quando desc limit 200")])


@app.route("/api/password", methods=["POST"])
@protetto
def cambia_password():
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
def utenti():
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
            d.execute("insert into utenti(nome, hash, creato) values(?,?,?)",
                      (nome, generate_password_hash(pw), datetime.now().isoformat(timespec="seconds")))
            d.commit()
            scrivi_registro("creato utente", nome)
    return jsonify(utenti=[dict(r) for r in d.execute("select nome, creato from utenti order by nome")])


@app.route("/api/esporta.csv")
@protetto
def esporta():
    a, b = trova(request.args.get("a", "")), trova(request.args.get("b", ""))
    if not a or not b:
        return jsonify(errore="Scegli due mesi caricati."), 400
    quali = request.args.get("vista", "tutti")
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";")
    w.writerow(["Stato", "Variazioni", "Matricola", "Cognome", "Nome", "Profilo", f"Sede {etichetta(a)}", f"Sede {etichetta(b)}",
                f"Trattenuta {etichetta(a)}", f"Trattenuta {etichetta(b)}"])
    for r in confronta(a, b):
        if quali in ("nuova", "cessata") and r["st"] != quali:
            continue
        if quali in ("sede", "trattenuta") and quali not in r["v"]:
            continue
        imp = lambda x: "" if x is None else f"{x:.2f}".replace(".", ",")
        w.writerow([r["st"], " + ".join(r["v"]), r["m"], r["c"], r["n"], r["q"], r["so"] or "", r["sn"] or "", imp(r["to"]), imp(r["tn"])])
    scrivi_registro("esportato CSV", f"{etichetta(a)} → {etichetta(b)} ({quali})")
    return Response("﻿" + buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=deleghe-{request.args['a']}-{request.args['b']}-{quali}.csv"})


@app.route("/api/copia")
@protetto
def copia():
    """Copia di sicurezza dell'intero archivio."""
    with tempfile.NamedTemporaryFile(suffix=".sqlite", delete=False) as tmp:
        pass
    dst = sqlite3.connect(tmp.name)
    db().backup(dst)
    dst.close()
    scrivi_registro("scaricata copia di sicurezza")
    data = open(tmp.name, "rb").read()
    os.unlink(tmp.name)
    return send_file(io.BytesIO(data), as_attachment=True, mimetype="application/octet-stream",
                     download_name=f"deleghe-{datetime.now():%Y-%m-%d}.sqlite")


@app.errorhandler(413)
def troppo_grande(_e):
    return jsonify(errore="Il file è troppo grande (massimo 25 MB)."), 413


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 8000)), debug=False)
