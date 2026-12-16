"""Smistamento Calendari — elenchi filtrati in PDF e registro delle consegne."""
import os
import secrets
import tempfile
import time
from functools import wraps

from flask import (Flask, abort, flash, jsonify, redirect, render_template, request,
                   send_file, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash
import io

import db as dbm
from db import get_db, log
from parser import parse_pdf
import pdfgen

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
    MAX_CONTENT_LENGTH=20 * 1024 * 1024,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "1") == "1",
    PERMANENT_SESSION_LIFETIME=60 * 60 * 12,
)
app.teardown_appcontext(dbm.close_db)

STATI = {"in_attesa": "In attesa", "attivo": "Attivo", "disattivato": "Disattivato"}


# ---------------------------------------------------------------- avvio
def bootstrap():
    dbm.init_db()
    email = os.environ.get("ADMIN_EMAIL", "").strip().lower()
    pwd = os.environ.get("ADMIN_PASSWORD", "")
    if email and pwd:
        con = dbm.connect()
        if not con.execute("SELECT 1 FROM utenti WHERE email=?", (email,)).fetchone():
            con.execute("INSERT INTO utenti (email,nome,password_hash,ruolo,stato) VALUES (?,?,?,?,?)",
                        (email, os.environ.get("ADMIN_NOME", "Amministratore"),
                         generate_password_hash(pwd), "admin", "attivo"))
            con.commit()
        con.close()


bootstrap()


# ---------------------------------------------------------------- sicurezza
@app.before_request
def csrf_protect():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    if request.method == "POST":
        tok = request.form.get("csrf") or request.headers.get("X-CSRF")
        if not tok or not secrets.compare_digest(tok, session["csrf"]):
            abort(400, "Sessione scaduta: ricarica la pagina.")


@app.after_request
def headers(resp):
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "same-origin"
    resp.headers["Cache-Control"] = "no-store"
    return resp


_tentativi = {}


def troppi_tentativi(chiave):
    ora = time.time()
    lst = [t for t in _tentativi.get(chiave, []) if ora - t < 900]
    _tentativi[chiave] = lst
    return len(lst) >= 8


def utente():
    uid = session.get("uid")
    if not uid:
        return None
    if "_utente" not in request.environ:
        u = get_db().execute("SELECT * FROM utenti WHERE id=?", (uid,)).fetchone()
        request.environ["_utente"] = u if u and u["stato"] == "attivo" else None
    return request.environ["_utente"]


def login_richiesto(f):
    @wraps(f)
    def w(*a, **k):
        if not utente():
            session.pop("uid", None)
            return redirect(url_for("login", next=request.path))
        return f(*a, **k)
    return w


def solo_admin(f):
    @wraps(f)
    @login_richiesto
    def w(*a, **k):
        if utente()["ruolo"] != "admin":
            abort(403)
        return f(*a, **k)
    return w


@app.context_processor
def ctx():
    return {"me": utente(), "csrf": session.get("csrf", ""), "STATI": STATI}


# ---------------------------------------------------------------- helper dati
def reparti_di(u):
    """None = tutti i reparti (admin); altrimenti lista sedi assegnate."""
    if u["ruolo"] == "admin":
        return None
    return [r["sede"] for r in get_db().execute(
        "SELECT sede FROM utenti_reparti WHERE utente_id=? ORDER BY sede", (u["id"],))]


def tutte_le_sedi():
    return [r["sede"] for r in get_db().execute(
        "SELECT DISTINCT sede FROM iscritti WHERE attivo=1 ORDER BY sede")]


def aree():
    return [r["qualifica"] for r in get_db().execute(
        "SELECT qualifica, COUNT(*) n FROM iscritti WHERE attivo=1 GROUP BY qualifica ORDER BY n DESC")]


def leggi_filtri(src):
    return {
        "sedi": [s for s in src.getlist("sede") if s],
        "qualifiche": [q for q in src.getlist("qualifica") if q],
        "q": (src.get("q") or "").strip(),
        "stato": src.get("stato") or "tutti",
        "lettera_da": (src.get("lettera_da") or "").strip().upper()[:1],
        "lettera_a": (src.get("lettera_a") or "").strip().upper()[:1],
        "ordine": src.get("ordine") or "sede",
    }


def cerca(u, f):
    consentite = reparti_di(u)
    sql = ["SELECT i.*, c.consegnato_il, c.nota, ut.nome AS consegnato_da_nome FROM iscritti i",
           "LEFT JOIN consegne c ON c.matricola=i.matricola",
           "LEFT JOIN utenti ut ON ut.id=c.consegnato_da WHERE i.attivo=1"]
    par = []
    sedi = f["sedi"]
    if consentite is not None:
        sedi = [s for s in sedi if s in consentite] if sedi else consentite
        if not sedi:
            return []
    if sedi:
        sql.append("AND i.sede IN (%s)" % ",".join("?" * len(sedi)))
        par += sedi
    if f["qualifiche"]:
        sql.append("AND i.qualifica IN (%s)" % ",".join("?" * len(f["qualifiche"])))
        par += f["qualifiche"]
    if f["q"]:
        sql.append("AND (i.cognome LIKE ? OR i.nome LIKE ? OR i.matricola LIKE ? OR i.sede LIKE ?)")
        par += ["%" + f["q"] + "%"] * 4
    if f["stato"] == "consegnati":
        sql.append("AND c.matricola IS NOT NULL")
    elif f["stato"] == "da_consegnare":
        sql.append("AND c.matricola IS NULL")
    if f["lettera_da"]:
        sql.append("AND upper(substr(i.cognome,1,1)) >= ?")
        par.append(f["lettera_da"])
    if f["lettera_a"]:
        sql.append("AND upper(substr(i.cognome,1,1)) <= ?")
        par.append(f["lettera_a"])
    if f["ordine"] == "cognome":
        sql.append("ORDER BY i.cognome, i.nome")
    else:
        sql.append("ORDER BY i.sede, i.cognome, i.nome")
    return get_db().execute(" ".join(sql), par).fetchall()


def puo_toccare(u, matricola):
    r = get_db().execute("SELECT sede FROM iscritti WHERE matricola=? AND attivo=1",
                         (matricola,)).fetchone()
    if not r:
        return False
    consentite = reparti_di(u)
    return consentite is None or r["sede"] in consentite


# ---------------------------------------------------------------- accesso
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        chiave = request.remote_addr + "|" + email
        if troppi_tentativi(chiave):
            flash("Troppi tentativi. Riprova fra 15 minuti.", "err")
            return render_template("login.html"), 429
        u = get_db().execute("SELECT * FROM utenti WHERE email=?", (email,)).fetchone()
        if u and check_password_hash(u["password_hash"], request.form.get("password", "")):
            if u["stato"] == "in_attesa":
                flash("La tua iscrizione è in attesa di approvazione da parte di un amministratore.", "info")
            elif u["stato"] != "attivo":
                flash("Account disattivato.", "err")
            else:
                session.clear()
                session.permanent = True
                session["uid"] = u["id"]
                session["csrf"] = secrets.token_hex(16)
                nxt = request.args.get("next") or ""
                return redirect(nxt if nxt.startswith("/") and not nxt.startswith("//") else url_for("elenco"))
        else:
            _tentativi.setdefault(chiave, []).append(time.time())
            flash("Email o password errati.", "err")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/iscrizione", methods=["GET", "POST"])
def iscrizione():
    sedi = tutte_le_sedi()
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        email = request.form.get("email", "").strip().lower()
        tel = request.form.get("telefono", "").strip()
        pwd = request.form.get("password", "")
        reparto = request.form.get("reparto", "")
        errori = []
        if len(nome) < 3:
            errori.append("Inserisci nome e cognome.")
        if "@" not in email or "." not in email:
            errori.append("Email non valida.")
        if len(pwd) < 8:
            errori.append("La password deve avere almeno 8 caratteri.")
        if pwd != request.form.get("password2", ""):
            errori.append("Le due password non coincidono.")
        if reparto not in sedi:
            errori.append("Scegli il reparto di cui ti occupi.")
        db = get_db()
        if db.execute("SELECT 1 FROM utenti WHERE email=?", (email,)).fetchone():
            errori.append("Esiste già un account con questa email.")
        if errori:
            for e in errori:
                flash(e, "err")
            return render_template("iscrizione.html", sedi=sedi, form=request.form)
        cur = db.execute("INSERT INTO utenti (email,nome,telefono,password_hash,ruolo,stato,reparto_richiesto)"
                         " VALUES (?,?,?,?, 'delegato','in_attesa',?)",
                         (email, nome, tel, generate_password_hash(pwd), reparto))
        db.execute("INSERT INTO utenti_reparti (utente_id, sede) VALUES (?,?)", (cur.lastrowid, reparto))
        log(cur.lastrowid, "iscrizione", reparto)
        db.commit()
        flash("Iscrizione inviata. Un amministratore la approverà e ti confermerà il reparto assegnato.", "ok")
        return redirect(url_for("login"))
    return render_template("iscrizione.html", sedi=sedi, form={})


@app.route("/profilo", methods=["GET", "POST"])
@login_richiesto
def profilo():
    u = utente()
    if request.method == "POST":
        if not check_password_hash(u["password_hash"], request.form.get("attuale", "")):
            flash("La password attuale non è corretta.", "err")
        elif len(request.form.get("nuova", "")) < 8:
            flash("La nuova password deve avere almeno 8 caratteri.", "err")
        elif request.form.get("nuova") != request.form.get("nuova2"):
            flash("Le due password non coincidono.", "err")
        else:
            get_db().execute("UPDATE utenti SET password_hash=? WHERE id=?",
                             (generate_password_hash(request.form["nuova"]), u["id"]))
            get_db().commit()
            flash("Password aggiornata.", "ok")
        return redirect(url_for("profilo"))
    return render_template("profilo.html", reparti=reparti_di(u))


# ---------------------------------------------------------------- elenco e consegne
@app.route("/")
@login_richiesto
def elenco():
    u = utente()
    f = leggi_filtri(request.args)
    righe = cerca(u, f)
    consentite = reparti_di(u)
    sedi = consentite if consentite is not None else tutte_le_sedi()
    tot = len(righe)
    cons = sum(1 for r in righe if r["consegnato_il"])
    return render_template("elenco.html", righe=righe, f=f, sedi=sedi, aree=aree(),
                           tot=tot, cons=cons, querystring=request.query_string.decode())


@app.route("/consegna", methods=["POST"])
@login_richiesto
def consegna():
    u = utente()
    matricole = request.form.getlist("matricola")
    valore = request.form.get("valore") == "1"
    db = get_db()
    fatti = 0
    for m in matricole:
        if not puo_toccare(u, m):
            continue
        if valore:
            db.execute("INSERT OR IGNORE INTO consegne (matricola, consegnato_da) VALUES (?,?)", (m, u["id"]))
        else:
            db.execute("DELETE FROM consegne WHERE matricola=?", (m,))
        fatti += 1
    if fatti:
        log(u["id"], "consegna" if valore else "annulla_consegna", ",".join(matricole[:50]))
    db.commit()
    if request.headers.get("X-Requested-With") == "fetch":
        r = db.execute("SELECT c.consegnato_il, ut.nome FROM consegne c LEFT JOIN utenti ut "
                       "ON ut.id=c.consegnato_da WHERE matricola=?", (matricole[0],)).fetchone() if matricole else None
        return jsonify(ok=bool(fatti), consegnato_il=r["consegnato_il"] if r else None,
                       da=r["nome"] if r else None)
    flash(f"Aggiornati {fatti} iscritti.", "ok")
    return redirect(request.referrer or url_for("elenco"))


@app.route("/pdf")
@login_richiesto
def pdf():
    u = utente()
    f = leggi_filtri(request.args)
    righe = cerca(u, f)
    raggruppa = f["ordine"] != "cognome"
    parti = []
    if f["sedi"]:
        parti.append(f"{len(f['sedi'])} reparti" if len(f["sedi"]) > 3 else ", ".join(f["sedi"]))
    if f["qualifiche"]:
        parti.append("qualifiche: " + ", ".join(pdfgen._qual_breve(q) for q in f["qualifiche"]))
    if f["stato"] != "tutti":
        parti.append({"consegnati": "solo consegnati", "da_consegnare": "solo da consegnare"}[f["stato"]])
    if f["lettera_da"] or f["lettera_a"]:
        parti.append(f"cognomi {f['lettera_da'] or 'A'}–{f['lettera_a'] or 'Z'}")
    if f["q"]:
        parti.append(f"ricerca «{f['q']}»")
    titolo = request.args.get("titolo") or "Smistamento calendari — elenco di consegna"
    dati = pdfgen.genera(righe, titolo, " · ".join(parti), raggruppa=raggruppa,
                         nuova_pagina=request.args.get("pagina") == "1",
                         colonna_firma=request.args.get("firma", "1") == "1",
                         mostra_qualifica=request.args.get("qual", "1") == "1")
    log(u["id"], "pdf", " · ".join(parti)[:300])
    get_db().commit()
    return send_file(io.BytesIO(dati), mimetype="application/pdf", as_attachment=False,
                     download_name="smistamento-calendari.pdf")


@app.route("/riepilogo")
@login_richiesto
def riepilogo():
    u = utente()
    consentite = reparti_di(u)
    sql = ("SELECT i.sede, COUNT(*) tot, COUNT(c.matricola) cons FROM iscritti i "
           "LEFT JOIN consegne c ON c.matricola=i.matricola WHERE i.attivo=1 ")
    par = []
    if consentite is not None:
        if not consentite:
            return render_template("riepilogo.html", righe=[], tot=0, cons=0, delegati={})
        sql += "AND i.sede IN (%s) " % ",".join("?" * len(consentite))
        par = consentite
    righe = get_db().execute(sql + "GROUP BY i.sede ORDER BY i.sede", par).fetchall()
    delegati = {}
    for r in get_db().execute("SELECT ur.sede, u.nome FROM utenti_reparti ur JOIN utenti u ON u.id=ur.utente_id "
                              "WHERE u.stato='attivo' ORDER BY u.nome"):
        delegati.setdefault(r["sede"], []).append(r["nome"])
    return render_template("riepilogo.html", righe=righe, tot=sum(r["tot"] for r in righe),
                           cons=sum(r["cons"] for r in righe), delegati=delegati)


# ---------------------------------------------------------------- amministrazione
@app.route("/admin/utenti")
@solo_admin
def admin_utenti():
    db = get_db()
    utenti = db.execute("SELECT * FROM utenti ORDER BY CASE stato WHEN 'in_attesa' THEN 0 ELSE 1 END, nome").fetchall()
    rep = {}
    for r in db.execute("SELECT * FROM utenti_reparti ORDER BY sede"):
        rep.setdefault(r["utente_id"], []).append(r["sede"])
    return render_template("admin_utenti.html", utenti=utenti, rep=rep, sedi=tutte_le_sedi())


@app.route("/admin/utenti/<int:uid>", methods=["POST"])
@solo_admin
def admin_utente_salva(uid):
    db = get_db()
    me = utente()
    u = db.execute("SELECT * FROM utenti WHERE id=?", (uid,)).fetchone()
    if not u:
        abort(404)
    azione = request.form.get("azione")
    if azione == "elimina":
        if uid == me["id"]:
            flash("Non puoi eliminare te stesso.", "err")
        else:
            db.execute("DELETE FROM utenti WHERE id=?", (uid,))
            log(me["id"], "elimina_utente", u["email"])
            flash(f"Utente {u['nome']} eliminato.", "ok")
        db.commit()
        return redirect(url_for("admin_utenti"))
    ruolo = request.form.get("ruolo", u["ruolo"])
    stato = request.form.get("stato", u["stato"])
    if uid == me["id"] and (ruolo != "admin" or stato != "attivo"):
        flash("Non puoi togliere a te stesso il ruolo di amministratore.", "err")
        return redirect(url_for("admin_utenti"))
    if ruolo not in ("admin", "delegato") or stato not in STATI:
        abort(400)
    db.execute("UPDATE utenti SET ruolo=?, stato=? WHERE id=?", (ruolo, stato, uid))
    sedi = [s for s in request.form.getlist("reparti") if s]
    db.execute("DELETE FROM utenti_reparti WHERE utente_id=?", (uid,))
    for s in sedi:
        db.execute("INSERT OR IGNORE INTO utenti_reparti (utente_id, sede) VALUES (?,?)", (uid, s))
    if request.form.get("nuova_password"):
        if len(request.form["nuova_password"]) < 8:
            flash("Password troppo corta (minimo 8).", "err")
        else:
            db.execute("UPDATE utenti SET password_hash=? WHERE id=?",
                       (generate_password_hash(request.form["nuova_password"]), uid))
    log(me["id"], "modifica_utente", f"{u['email']} {ruolo} {stato} {';'.join(sedi)}")
    db.commit()
    flash(f"Utente {u['nome']} aggiornato.", "ok")
    return redirect(url_for("admin_utenti"))


@app.route("/admin/utenti/nuovo", methods=["POST"])
@solo_admin
def admin_utente_nuovo():
    db = get_db()
    email = request.form.get("email", "").strip().lower()
    pwd = request.form.get("password", "")
    if "@" not in email or len(pwd) < 8:
        flash("Email valida e password di almeno 8 caratteri.", "err")
    elif db.execute("SELECT 1 FROM utenti WHERE email=?", (email,)).fetchone():
        flash("Email già registrata.", "err")
    else:
        ruolo = request.form.get("ruolo") if request.form.get("ruolo") in ("admin", "delegato") else "delegato"
        cur = db.execute("INSERT INTO utenti (email,nome,password_hash,ruolo,stato) VALUES (?,?,?,?, 'attivo')",
                         (email, request.form.get("nome", email), generate_password_hash(pwd), ruolo))
        for s in request.form.getlist("reparti"):
            if s:
                db.execute("INSERT OR IGNORE INTO utenti_reparti VALUES (?,?)", (cur.lastrowid, s))
        log(utente()["id"], "crea_utente", email)
        db.commit()
        flash("Utente creato.", "ok")
    return redirect(url_for("admin_utenti"))


@app.route("/admin/importa", methods=["GET", "POST"])
@solo_admin
def admin_importa():
    db = get_db()
    if request.method == "POST":
        fh = request.files.get("file")
        if not fh or not fh.filename.lower().endswith(".pdf"):
            flash("Carica il PDF delle deleghe.", "err")
            return redirect(url_for("admin_importa"))
        with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
            fh.save(tmp.name)
            try:
                titolo, righe = parse_pdf(tmp.name)
            except Exception as e:  # noqa: BLE001
                flash(f"Il PDF non si legge: {e}", "err")
                return redirect(url_for("admin_importa"))
        if len(righe) < 1:
            flash("Nel PDF non ho trovato righe di iscritti nel formato atteso.", "err")
            return redirect(url_for("admin_importa"))
        esistenti = {r["matricola"] for r in db.execute("SELECT matricola FROM iscritti WHERE attivo=1")}
        nuove = {r["matricola"] for r in righe}
        sostituisci = request.form.get("modo") == "sostituisci"
        for r in righe:
            db.execute("""INSERT INTO iscritti (matricola,numero,cognome,nome,qualifica,sede,sindacato,trattenuta,attivo,elenco,aggiornato_il)
                          VALUES (:matricola,:numero,:cognome,:nome,:qualifica,:sede,:sindacato,:trattenuta,1,:elenco,datetime('now','localtime'))
                          ON CONFLICT(matricola) DO UPDATE SET numero=excluded.numero, cognome=excluded.cognome,
                          nome=excluded.nome, qualifica=excluded.qualifica, sede=excluded.sede,
                          sindacato=excluded.sindacato, trattenuta=excluded.trattenuta, attivo=1,
                          elenco=excluded.elenco, aggiornato_il=excluded.aggiornato_il""",
                       dict(r, elenco=titolo))
        usciti = esistenti - nuove
        if sostituisci and usciti:
            db.executemany("UPDATE iscritti SET attivo=0 WHERE matricola=?", [(m,) for m in usciti])
        if request.form.get("azzera") == "1":
            db.execute("DELETE FROM consegne")
        nuovi = len(nuove - esistenti)
        db.execute("INSERT INTO importazioni (titolo,file,righe,nuovi,usciti,utente_id) VALUES (?,?,?,?,?,?)",
                   (titolo, fh.filename, len(righe), nuovi, len(usciti) if sostituisci else 0, utente()["id"]))
        log(utente()["id"], "importa", f"{titolo} {len(righe)} righe")
        db.commit()
        flash(f"Importati {len(righe)} iscritti da «{titolo}»: {nuovi} nuovi"
              + (f", {len(usciti)} non più presenti tolti dagli elenchi" if sostituisci else "") + ".", "ok")
        return redirect(url_for("admin_importa"))
    storico = db.execute("SELECT im.*, u.nome FROM importazioni im LEFT JOIN utenti u ON u.id=im.utente_id "
                         "ORDER BY im.id DESC LIMIT 20").fetchall()
    n = db.execute("SELECT COUNT(*) FROM iscritti WHERE attivo=1").fetchone()[0]
    return render_template("admin_importa.html", storico=storico, n=n)


@app.route("/admin/registro")
@solo_admin
def admin_registro():
    righe = get_db().execute("SELECT r.*, u.nome FROM registro r LEFT JOIN utenti u ON u.id=r.utente_id "
                             "ORDER BY r.id DESC LIMIT 300").fetchall()
    return render_template("admin_registro.html", righe=righe)


@app.errorhandler(403)
def e403(_):
    return render_template("errore.html", msg="Non hai i permessi per questa pagina."), 403


@app.errorhandler(400)
def e400(e):
    return render_template("errore.html", msg=getattr(e, "description", "Richiesta non valida.")), 400


@app.route("/salute")
def salute():
    return "ok"


if __name__ == "__main__":
    app.run(debug=True, port=5000)
