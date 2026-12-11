"""Sede digitale — accesso, registrazione dei soci, guscio dell'app e rotte comuni."""
import importlib
import os
import pkgutil
import re
import secrets
import time

from flask import jsonify, redirect, render_template, request, send_from_directory, session
from werkzeug.security import check_password_hash, generate_password_hash

import moduli
import nucleo
from nucleo import (accesso, app, db, errore, evento, g, imp, ip_cliente, metti_imp, ora, registro, righe, segreto, solo_admin,
                    solo_team, testo, troppi, una, TENTATIVI)

MODULI = []
for _m in sorted(pkgutil.iter_modules(moduli.__path__), key=lambda m: m.name):
    mod = importlib.import_module("moduli." + _m.name)
    if hasattr(mod, "bp"):
        app.register_blueprint(mod.bp)
    MODULI.append(_m.name)

with app.app_context():
    app.secret_key = segreto("segreto")
    segreto("chiave_invito", 9)

EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[a-z]{2,}")


def _apri_sessione(u):
    session.clear()
    session.permanent = True
    session.update(uid=u, csrf=secrets.token_hex(16))
    db().execute("update utenti set ultimo=? where id=?", (ora(), u))
    db().commit()


@app.route("/accesso", methods=["GET", "POST"])
def pagina_accesso():
    d = db()
    primo = d.execute("select count(*) from utenti").fetchone()[0] == 0
    err = None
    if request.method == "POST":
        ip = ip_cliente()
        email, pw = testo(request.form, "email", 120).lower(), request.form.get("password") or ""
        if troppi(TENTATIVI, ip, 6, 600):
            err = "Troppi tentativi. Riprova fra dieci minuti."
        elif primo:
            codice = os.environ.get("SEDE_CODICE", "")
            if not codice or not secrets.compare_digest(request.form.get("codice", ""), codice):
                TENTATIVI.setdefault(ip, []).append(time.time())
                err = "Codice di attivazione sbagliato."
            elif not EMAIL.fullmatch(email) or len(testo(request.form, "nome", 80)) < 3 or len(pw) < 10:
                err = "Servono nome, una mail valida e una password di almeno 10 caratteri."
            elif pw != request.form.get("password2"):
                err = "Le due password non coincidono."
            else:
                cur = d.execute("insert into utenti(email, nome, hash, ruolo, creato) values(?,?,?,'admin',?)",
                                (email, testo(request.form, "nome", 80), generate_password_hash(pw), ora()))
                d.commit()
                _apri_sessione(cur.lastrowid)
                return redirect("/")
        else:
            u = una("select * from utenti where email=? and attivo=1", (email,))
            if u and check_password_hash(u["hash"], pw):
                _apri_sessione(u["id"])
                return redirect("/")
            TENTATIVI.setdefault(ip, []).append(time.time())
            err = "Mail o password sbagliate."
    return render_template("accesso.html", primo=primo, errore=err, app_nome=imp("nome_app"), sede=imp("nome_sede"))


@app.route("/invito/<chiave>", methods=["GET", "POST"])
def invito(chiave):
    """Registrazione dei soci: si entra solo con il link d'invito dato dal team."""
    if not secrets.compare_digest(chiave, segreto("chiave_invito", 9)) or imp("iscrizioni_aperte") != "1":
        return render_template("accesso.html", chiuso=True, app_nome=imp("nome_app"), sede=imp("nome_sede")), 404
    err, f = None, request.form
    if request.method == "POST":
        ip = ip_cliente()
        email, nome, cognome, pw = testo(f, "email", 120).lower(), testo(f, "nome", 60), testo(f, "cognome", 60), f.get("password") or ""
        if f.get("sito"):
            return redirect("/accesso")
        if troppi(TENTATIVI, "reg" + ip, 5, 3600):
            err = "Troppe registrazioni da questo collegamento: riprova più tardi."
        elif not EMAIL.fullmatch(email) or len(nome) < 2 or len(cognome) < 2:
            err = "Scrivi nome, cognome e una mail valida."
        elif len(pw) < 10:
            err = "La password deve avere almeno 10 caratteri."
        elif f.get("consenso") != "1":
            err = "Serve la conferma sul trattamento dei dati."
        elif una("select 1 from utenti where email=?", (email,)):
            err = "Con questa mail esiste già un profilo: entra dalla pagina di accesso."
        else:
            TENTATIVI.setdefault("reg" + ip, []).append(time.time())
            cid = nucleo.contatto_per_email(email, nome, cognome, fonte="registrazione", uo=testo(f, "uo", 80), telefono=testo(f, "telefono", 30))
            cur = db().execute("insert into utenti(email, nome, hash, ruolo, contatto_id, creato) values(?,?,?,'socio',?,?)",
                               (email, f"{nome} {cognome}", generate_password_hash(pw), cid, ora()))
            db().commit()
            _apri_sessione(cur.lastrowid)
            g.utente = dict(id=cur.lastrowid, nome=f"{nome} {cognome}")
            evento("socio_registrato", cid)
            return redirect("/")
    return render_template("accesso.html", invito=True, errore=err, d=f, app_nome=imp("nome_app"), sede=imp("nome_sede"))


@app.route("/esci")
def esci():
    session.clear()
    return redirect("/accesso")


@app.route("/")
@accesso
def home():
    js = [m for m in MODULI if os.path.exists(os.path.join(app.static_folder, m + ".js"))]
    v = str(int(max(os.path.getmtime(os.path.join(app.static_folder, x)) for x in os.listdir(app.static_folder))))
    return render_template("app.html", u=g.utente, team=g.team, csrf=session["csrf"], moduli=js, v=v,
                           app_nome=imp("nome_app"), sede=imp("nome_sede"))


@app.route("/api/io")
@accesso
def api_io():
    return jsonify(utente=g.utente, team=g.team, app_nome=imp("nome_app"), sede=imp("nome_sede"),
                   invito=f"{nucleo.indirizzo_base()}/invito/{segreto('chiave_invito', 9)}" if g.team else None,
                   iscrizioni_aperte=imp("iscrizioni_aperte") == "1")


@app.route("/api/cruscotto")
@solo_team
def api_cruscotto():
    out = []
    for f in nucleo.RIQUADRI:
        try:
            out += f() or []
        except Exception as e:
            out.append(dict(titolo=f.__module__, valore="—", nota=f"errore: {e}", tono="attenzione"))
    eventi = righe("select e.quando, e.nome, e.contatto_id, trim(c.nome || ' ' || c.cognome) chi from eventi e "
                   "left join contatti c on c.id=e.contatto_id order by e.id desc limit 25")
    for x in eventi:
        x["etichetta"] = nucleo.INNESCHI.get(x["nome"], {}).get("etichetta", x["nome"])
    return jsonify(riquadri=out, eventi=eventi)


@app.route("/api/password", methods=["POST"])
@accesso
def api_password():
    j = request.get_json(force=True)
    u = una("select * from utenti where id=?", (g.utente["id"],))
    if not check_password_hash(u["hash"], j.get("vecchia") or ""):
        return errore("La password attuale non è giusta.")
    if len(j.get("nuova") or "") < 10:
        return errore("La nuova password deve avere almeno 10 caratteri.")
    db().execute("update utenti set hash=? where id=?", (generate_password_hash(j["nuova"]), u["id"]))
    db().commit()
    registro("cambiata password")
    return jsonify(ok=True)


@app.route("/api/utenti", methods=["GET", "POST"])
@solo_admin
def api_utenti():
    """Profili che entrano nella piattaforma. POST: crea un profilo del team, cambia ruolo, sospende o riattiva."""
    if request.method == "POST":
        j = request.get_json(force=True)
        if j.get("id"):
            u = una("select * from utenti where id=?", (j["id"],))
            if not u or u["id"] == g.utente["id"]:
                return errore("Non puoi modificare il profilo con cui sei entrato.")
            if j.get("ruolo") in ("admin", "team", "socio"):
                db().execute("update utenti set ruolo=? where id=?", (j["ruolo"], u["id"]))
            if "attivo" in j:
                db().execute("update utenti set attivo=? where id=?", (1 if j["attivo"] else 0, u["id"]))
            db().commit()
            registro("modificato profilo", f"{u['email']}: {j}")
        else:
            email, nome, pw = testo(j, "email", 120).lower(), testo(j, "nome", 80), j.get("password") or ""
            if not EMAIL.fullmatch(email) or len(nome) < 3 or len(pw) < 10:
                return errore("Servono nome, una mail valida e una password di almeno 10 caratteri.")
            if una("select 1 from utenti where email=?", (email,)):
                return errore("Esiste già un profilo con questa mail.")
            db().execute("insert into utenti(email, nome, hash, ruolo, creato) values(?,?,?,?,?)",
                         (email, nome, generate_password_hash(pw), "admin" if j.get("ruolo") == "admin" else "team", ora()))
            db().commit()
            registro("creato profilo del team", email)
    return jsonify(utenti=righe("select id, email, nome, ruolo, attivo, creato, ultimo from utenti order by ruolo, nome"))


IMPOSTAZIONI = {"nome_sede": "Nome della sede", "nome_app": "Nome della piattaforma", "indirizzo": "Indirizzo pubblico (https://…)",
                "iscrizioni_aperte": "Registrazione dei soci aperta (1 sì, 0 no)"}


@app.route("/api/impostazioni", methods=["GET", "POST"])
@solo_admin
def api_impostazioni():
    if request.method == "POST":
        j = request.get_json(force=True)
        for k in IMPOSTAZIONI:
            if k in j:
                metti_imp(k, testo(j, k, 200))
        if j.get("rigenera_invito"):
            metti_imp("chiave_invito", secrets.token_urlsafe(9))
        registro("impostazioni", ", ".join(j))
    return jsonify(valori={k: imp(k) for k in IMPOSTAZIONI}, etichette=IMPOSTAZIONI,
                   registro=righe("select * from registro order by rowid desc limit 60"))


def _scelte(p):
    s = p.get("scelte")
    if not callable(s):
        return s
    try:
        return s()
    except Exception:
        return []


@app.route("/api/automazioni/catalogo")
@solo_team
def api_catalogo():
    """Inneschi e azioni disponibili, dichiarati dai moduli."""
    az = []
    for a in nucleo.AZIONI.values():
        par = [{**p, "scelte": _scelte(p)} for p in a["parametri"]]
        az.append(dict(nome=a["nome"], etichetta=a["etichetta"], parametri=par))
    return jsonify(inneschi=list(nucleo.INNESCHI.values()), azioni=az)


@app.errorhandler(404)
def non_trovata(_e):
    return (jsonify(errore="Non trovato."), 404) if request.path.startswith("/api/") else (redirect("/"), 302)[0]


@app.errorhandler(413)
def troppo_grande(_e):
    return jsonify(errore="File troppo grande (massimo 40 MB)."), 413


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORTA", 8767)))
