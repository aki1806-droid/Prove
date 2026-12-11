"""Deleghe CISL FP — archivio mensile degli elenchi e statistiche comparative.

Flask + SQLite. I PDF caricati vengono letti e poi buttati: nel database restano
solo i dati. Tutto è dietro accesso con password.
"""
import csv
import io
import json
import os
import re
import secrets
import sqlite3
import statistics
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
        if "ruolo" not in [c[1] for c in g.db.execute("pragma table_info(utenti)")]:
            g.db.execute("alter table utenti add column ruolo text default 'gestore'")
            g.db.commit()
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
    """Serve l'accesso. Chi ha il profilo di sola consultazione non può modificare nulla,
    tranne la propria password."""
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
            if request.headers.get("X-Deleghe") != session.get("csrf"):
                return jsonify(errore="Richiesta non valida: ricarica la pagina."), 403
            if g.ruolo != "gestore" and request.path != "/api/password":
                return jsonify(errore="Il tuo profilo è di sola consultazione."), 403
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
    return render_template("app.html", utente=session["utente"], csrf=session["csrf"], ruolo=g.ruolo)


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
    ob = d.execute("select valore from impostazioni where chiave='obiettivo'").fetchone()
    return jsonify(mesi=mesi, anni=sorted(anni.values(), key=lambda a: a["anno"]), persone=persone,
                   obiettivo=json.loads(ob[0]) if ob else None)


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


@app.route("/api/sigle/leggi", methods=["POST"])
@protetto
def leggi_sigle():
    """Legge il PDF di un tabulato e propone le righe: non salva nulla, si conferma dopo."""
    f = request.files.get("file")
    if not f or not f.filename.lower().endswith(".pdf"):
        return jsonify(errore="Scegli un file PDF."), 400
    with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
        f.save(tmp.name)
        try:
            d = elenco.leggi_tabulato(tmp.name)
        except elenco.ErroreElenco as e:
            return jsonify(errore=str(e)), 400
    for x in d["righe"]:
        x["sigla"] = norm_sigla(x["sigla"])
    return jsonify(d)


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


@app.route("/api/obiettivo", methods=["POST"])
@protetto
def obiettivo():
    j = request.get_json(force=True)
    d = db()
    if j.get("togli"):
        d.execute("delete from impostazioni where chiave='obiettivo'")
    else:
        try:
            v = {"numero": int(j["numero"]), "mese": int(j["mese"]), "anno": int(j["anno"])}
        except (KeyError, TypeError, ValueError):
            return jsonify(errore="Scrivi il numero di deleghe e scegli la scadenza."), 400
        if not (1 <= v["numero"] < 1000000 and 1 <= v["mese"] <= 12 and 2000 <= v["anno"] <= 2100):
            return jsonify(errore="Obiettivo non valido."), 400
        d.execute("insert into impostazioni values('obiettivo', ?) on conflict(chiave) do update set valore=excluded.valore", (json.dumps(v),))
        scrivi_registro("impostato obiettivo", f"{v['numero']} deleghe entro {MESI[v['mese']]} {v['anno']}")
    d.commit()
    return jsonify(ok=True)


@app.route("/api/avvisi")
@protetto
def avvisi():
    """Le cose da guardare dopo l'ultimo caricamento."""
    E = elenchi()
    if not E:
        return jsonify(avvisi=[])
    d, out, u = db(), [], E[-1]
    U = righe_di(u["id"])
    pers = lambda x, extra="": {"m": x["matricola"], "c": x["cognome"], "n": x["nome"], "x": extra or x["sede"]}
    if u["dichiarato"] is not None and abs(u["dichiarato"] - u["somma"]) > 0.005:
        out.append({"g": "alto", "t": f"In {etichetta(u)} la somma delle righe non coincide con il totale scritto nel PDF: controlla l'elenco."})
    if len(E) > 1:
        p = E[-2]
        Pp = righe_di(p["id"])
        esito = {x["matricola"]: x["esito"] for x in d.execute("select matricola, esito from note")}
        usciti = [x for m, x in Pp.items() if m not in U]
        nuovi = [x for m, x in U.items() if m not in Pp]
        sedi = {}
        for x in usciti:
            sedi.setdefault(nz(x["sede"]), []).append(x)
        for v in sorted(sedi.values(), key=len, reverse=True):
            if len(v) >= 2:
                out.append({"g": "alto", "t": f"{len(v)} uscite dalla stessa sede in {etichetta(u)}: {v[0]['sede']}.", "p": [pers(x) for x in v]})
        zero = [x for m, x in U.items() if x["trattenuta"] == 0 and m in Pp and Pp[m]["trattenuta"] > 0]
        if zero:
            out.append({"g": "medio", "t": f"{len(zero)} {'persona ha' if len(zero) == 1 else 'persone hanno'} la trattenuta scesa a zero rispetto a {etichetta(p)}.", "p": [pers(x) for x in zero]})
        aperti = [x for x in usciti if not esito.get(x["matricola"])]
        if aperti:
            out.append({"g": "medio", "t": f"{len(aperti)} {'uscita' if len(aperti) == 1 else 'uscite'} di {etichetta(u)} senza ancora un esito di contatto.", "p": [pers(x) for x in aperti]})
        senza = [x for x in nuovi if not esito.get(x["matricola"])]
        if senza:
            out.append({"g": "basso", "t": f"{len(senza)} {'nuovo iscritto' if len(senza) == 1 else 'nuovi iscritti'} da accogliere.", "p": [pers(x) for x in senza]})
    per = {}
    for x in U.values():
        if x["trattenuta"] > 0:
            per.setdefault(x["profilo"], []).append(x["trattenuta"])
    med = {k: statistics.median(v) for k, v in per.items() if len(v) >= 5}
    strane = [x for x in U.values() if x["trattenuta"] > 0 and x["profilo"] in med
              and not (0.5 * med[x["profilo"]] <= x["trattenuta"] <= 2 * med[x["profilo"]])]
    if strane:
        out.append({"g": "basso", "t": f"{len(strane)} trattenute molto diverse da quella tipica del profilo (meno della metà o più del doppio). Può essere un part-time: è solo da controllare.",
                    "p": [pers(x, f"{x['trattenuta']:.2f} € · tipica del profilo {med[x['profilo']]:.2f} €".replace(".", ",")) for x in sorted(strane, key=lambda x: x["trattenuta"])]})
    if len(E) >= 4:
        ult = E[-4:]
        if all(ult[i]["righe"] > ult[i + 1]["righe"] for i in range(3)):
            out.append({"g": "alto", "t": f"Le deleghe calano da tre mesi di fila: da {ult[0]['righe']} a {ult[3]['righe']}."})
        conta = {}
        for i, e in enumerate(ult):
            for x in d.execute("select profilo k, count(*) n from righe where elenco=? group by profilo", (e["id"],)):
                conta.setdefault(x["k"], [0] * 4)[i] = x["n"]
        for k, v in conta.items():
            if v[0] >= 10 and all(v[i] > v[i + 1] for i in range(3)):
                out.append({"g": "medio", "t": f"{k}: in calo da tre mesi di fila (da {v[0]} a {v[3]})."})
    if d.execute("select 1 from sigle limit 1").fetchone() and not d.execute("select 1 from sigle where anno=? and mese=?", (u["anno"], u["mese"])).fetchone():
        out.append({"g": "basso", "t": f"Manca il tabulato delle altre sigle per {etichetta(u)}."})
    ordine = {"alto": 0, "medio": 1, "basso": 2}
    return jsonify(avvisi=sorted(out, key=lambda a: ordine[a["g"]]), mese=etichetta(u))


@app.route("/api/fedelta")
@protetto
def fedelta():
    """Quanto restano gli iscritti: tenuta, anzianità in archivio, rientri, uscite precoci."""
    E = elenchi()
    n = len(E)
    if n < 2:
        return jsonify(mesi=n)
    idx = {e["id"]: i for i, e in enumerate(E)}
    pres, info = {}, {}
    for x in db().execute("select elenco, matricola, cognome, nome, profilo, sede from righe"):
        i = idx[x["elenco"]]
        pres.setdefault(x["matricola"], set()).add(i)
        if x["matricola"] not in info or i > info[x["matricola"]][0]:
            info[x["matricola"]] = (i, x)
    nome = lambda i: etichetta(E[i])
    chi = lambda m, **k: dict(m=m, c=info[m][1]["cognome"], n=info[m][1]["nome"], q=info[m][1]["profilo"], s=info[m][1]["sede"], **k)

    def fila(sx):
        c, i = 0, n - 1
        while i in sx:
            c, i = c + 1, i - 1
        return c
    fasce = [["nell'ultimo mese", 1, 1], ["da 2 a 5 mesi", 2, 5], ["da 6 a 11 mesi", 6, 11], ["da 12 a 23 mesi", 12, 23], ["da 24 mesi in su", 24, 10 ** 6]]
    conta, sempre = [0] * len(fasce), 0
    for m, sx in pres.items():
        if n - 1 in sx:
            f = fila(sx)
            sempre += f == n
            for j, (_, a, b) in enumerate(fasce):
                if a <= f <= b:
                    conta[j] += 1
    rientri, presto, durate = [], [], []
    for m, sx in pres.items():
        buchi = [i for i in range(min(sx), max(sx)) if i not in sx]
        if buchi:
            torna = min(i for i in sx if i > buchi[0])
            rientri.append(chi(m, uscita=nome(buchi[0]), rientro=nome(torna), fuori=torna - buchi[0], attiva=n - 1 in sx))
        if n - 1 not in sx:
            durate.append(len(sx))
            if min(sx) > 0 and len(sx) <= 3:
                presto.append(chi(m, entrata=nome(min(sx)), uscita=nome(max(sx) + 1), mesi=len(sx)))
    tenuta = []
    basi = [(0, n - 1, f"da {nome(0)} a oggi")]
    for a in sorted({e["anno"] for e in E}):
        ii = [i for i, e in enumerate(E) if e["anno"] == a]
        if len(ii) > 1 and (ii[0], ii[-1]) != (0, n - 1):
            basi.append((ii[0], ii[-1], f"nel {a}: da {nome(ii[0])} a {nome(ii[-1])}"))
    for a, b, t in basi:
        base = [m for m, sx in pres.items() if a in sx]
        rimasti = sum(1 for m in base if b in pres[m])
        tenuta.append({"periodo": t, "iniziali": len(base), "rimasti": rimasti, "persi": len(base) - rimasti,
                       "pct": round(100 * rimasti / len(base), 1) if base else None})
    return jsonify(mesi=n, primo=nome(0), ultimo=nome(n - 1), sempre=sempre, fasce=[[f[0], c] for f, c in zip(fasce, conta)],
                   rientri=sorted(rientri, key=lambda x: (x["c"], x["n"])), presto=sorted(presto, key=lambda x: (x["c"], x["n"])),
                   tenuta=tenuta, durata_media=round(sum(durate) / len(durate), 1) if durate else None, usciti=len(durate))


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
        ruolo = "lettore" if j.get("ruolo") == "lettore" else "gestore"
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
            d.execute("insert into utenti(nome, hash, creato, ruolo) values(?,?,?,?)",
                      (nome, generate_password_hash(pw), datetime.now().isoformat(timespec="seconds"), ruolo))
            d.commit()
            scrivi_registro("creato utente", f"{nome} ({'sola consultazione' if ruolo == 'lettore' else 'può modificare'})")
    return jsonify(utenti=[dict(r) for r in d.execute("select nome, creato, ruolo from utenti order by nome")])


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
    if g.ruolo != "gestore":
        return jsonify(errore="Il tuo profilo è di sola consultazione."), 403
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
