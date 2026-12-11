"""Tessera — la tessera digitale della persona, con una pagina pubblica di verifica.

Che cosa attesta lo decide il team: la sola registrazione alla piattaforma (predefinito) oppure
l'iscrizione al sindacato (allora vale solo per chi ha la scheda contatto nello stato «iscritto»).
Non è la tessera ufficiale del sindacato e non lo lascia intendere.
La pagina pubblica /t/<codice lungo> mostra soltanto: valida o no, nome e iniziale del cognome,
livello, sede, giorno e ora del controllo. Dell'indirizzo di chi controlla resta solo un'impronta
che cambia ogni giorno e serve a frenare chi prova codici a raffica.
"""
import hashlib
import io
import re
import secrets
from datetime import date, datetime, timedelta

from flask import Blueprint, Response, g, jsonify, render_template_string, request

import nucleo
from nucleo import (accesso, db, errore, evento, imp, innesco, metti_imp, ora, registro, righe, riquadro, schema,
                    solo_admin, solo_team, testo, una)

bp = Blueprint("tessera", __name__)
nucleo.area("tessera", "Tessera")

schema("""
create table if not exists tessera_tessere(utente_id int primary key, token text unique not null, codice text unique not null,
  numero text not null, sospesa int not null default 0, nota text not null default '', creata text not null, rigenerata text);
create table if not exists tessera_verifiche(id integer primary key, quando text not null, utente_id int, esito text not null,
  modo text not null, impronta text);
create index if not exists tessera_verifiche_impronta on tessera_verifiche(impronta, quando);
create table if not exists tessera_convenzioni(id integer primary key, titolo text not null, descrizione text not null default '',
  come text not null default '', link text not null default '', attiva int not null default 1, creata text not null);
""")

innesco("tessera_verificata", "La tessera di un socio è stata verificata", ["esito"])

ALFABETO = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # senza 0, O, 1, I: si legge e si detta senza sbagliare
RIGA = "Tessera digitale della piattaforma"
ATTESTA = {"registrazione": "Solo la registrazione alla piattaforma", "iscrizione": "L'iscrizione al sindacato"}
NON_TEAM = "u.ruolo not in ('admin','team')"
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]
ESA = re.compile(r"#[0-9a-fA-F]{6}")


def _attesta():
    return "iscrizione" if imp("tessera_attesta") == "iscrizione" else "registrazione"


def _riga():
    return imp("tessera_riga") or RIGA


def _codice():
    return "".join(secrets.choice(ALFABETO) for _ in range(8))


def _bello(codice):
    return f"{codice[:4]}-{codice[4:]}"


def _data(iso):
    try:
        d = date.fromisoformat((iso or "")[:10])
        return f"{d.day} {MESI[d.month - 1]} {d.year}"
    except ValueError:
        return ""


def _persona(uid):
    return una("select u.id, u.nome, u.ruolo, u.attivo, u.creato, u.contatto_id, u.livello_id, c.nome cnome, c.cognome ccognome, c.stato cstato "
               f"from utenti u left join contatti c on c.id=u.contatto_id where u.id=? and {NON_TEAM}", (uid,))


def _tessera(u):
    """La tessera della persona: nasce la prima volta che serve."""
    t = una("select * from tessera_tessere where utente_id=?", (u["id"],))
    if not t:
        db().execute("insert or ignore into tessera_tessere(utente_id, token, codice, numero, creata) values(?,?,?,?,?)",
                     (u["id"], secrets.token_urlsafe(32), _codice(), f"{(u['creato'] or ora())[:4]}-{u['id']:05d}", ora()))
        db().commit()
        t = una("select * from tessera_tessere where utente_id=?", (u["id"],))
    return t


def _nome_breve(u):
    """Nome e iniziale del cognome: è tutto quello che si mostra fuori."""
    nome, cognome = (u.get("cnome") or "").strip(), (u.get("ccognome") or "").strip()
    if not nome:
        pezzi = (u["nome"] or "").split()
        nome, cognome = (pezzi[0] if pezzi else ""), (pezzi[-1] if len(pezzi) > 1 else "")
    return f"{nome} {cognome[0].upper()}." if cognome else nome


def _livello(u):
    l = nucleo.livello(dict(ruolo=u["ruolo"], livello_id=u["livello_id"]))
    return (l or {}).get("nome", ""), (l or {}).get("colore", "verde")


def _stato(u, t):
    """valida · sospesa · profilo (la sede attesta l'iscrizione e questa persona non risulta iscritta)"""
    if not u["attivo"] or t["sospesa"]:
        return "sospesa"
    if _attesta() == "iscrizione" and u.get("cstato") != "iscritto":
        return "profilo"
    return "valida"


def _matrice(testo_):
    from reportlab.graphics.barcode import qrencoder
    q = qrencoder.QRCode(None, qrencoder.QRErrorCorrectLevel.M)
    q.addData(testo_)
    q.make()
    n = q.getModuleCount()
    return ["".join("1" if q.isDark(r, c) else "0" for c in range(n)) for r in range(n)]


def _indirizzo(t):
    return f"{nucleo.indirizzo_base()}/t/{t['token']}"


def _scheda(u, t, con_qr):
    stato, (liv, colore) = _stato(u, t), _livello(u)
    out = dict(utente_id=u["id"], stato=stato, nome=u["nome"], nome_breve=_nome_breve(u), livello=liv, colore=colore, dal=_data(u["creato"]),
               numero=t["numero"], sede=imp("nome_sede"), riga=_riga(), attesta=_attesta(), nota=t["nota"] if t["sospesa"] else "",
               profilo_sospeso=not u["attivo"], tessera_sospesa=bool(t["sospesa"]), rigenerata=t["rigenerata"])
    if stato == "valida":
        out["codice"] = _bello(t["codice"])
        if con_qr:
            out.update(indirizzo=_indirizzo(t), qr=_matrice(_indirizzo(t)))
    return out


def _convenzioni(tutte=False):
    out = []
    for c in righe("select * from tessera_convenzioni order by attiva desc, titolo"):
        if tutte:
            c["livelli"] = nucleo.livelli_di("convenzione", c["id"])
        elif not c["attiva"] or not nucleo.puo("convenzione", c["id"]):
            continue
        out.append(c)
    return out


# ---------------------------------------------------------------- pagina della persona

@bp.route("/api/tessera")
@accesso
def api_mia():
    if g.team:
        return jsonify(team=True, admin=g.utente["ruolo"] == "admin", attesta=_attesta(), riga=_riga(), sede=imp("nome_sede"), scelte=ATTESTA,
                       livelli=righe("select id, nome from livelli order by ordine, id"))
    u = _persona(g.utente["id"])
    s = _scheda(u, _tessera(u), True)
    return jsonify(tessera=s, convenzioni=_convenzioni() if s["stato"] == "valida" else [])


def _chi(j=None):
    """La persona su cui si lavora: sé stessi, oppure quella scelta dal team."""
    uid = (j or {}).get("utente_id") or request.args.get("utente")
    if g.team:
        return _persona(uid) if str(uid or "").isdigit() else None
    return _persona(g.utente["id"])


@bp.route("/api/tessera/rigenera", methods=["POST"])
@accesso
def api_rigenera():
    u = _chi(request.get_json(silent=True) or {})
    if not u:
        return errore("Scegli la persona a cui rigenerare il codice.", 404)
    _tessera(u)
    db().execute("update tessera_tessere set token=?, codice=?, rigenerata=? where utente_id=?", (secrets.token_urlsafe(32), _codice(), ora(), u["id"]))
    db().commit()
    registro("tessera: codice rigenerato", u["nome"])
    return jsonify(ok=True, tessera=_scheda(u, _tessera(u), not g.team))


def _tinte():
    v, o = imp("colore_principale").strip(), imp("colore_accento").strip()
    return (v if ESA.fullmatch(v) else "#0f6b4a"), (o if ESA.fullmatch(o) else "#e0a526")


def _pronta():
    """-> (persona, tessera, scheda) oppure una risposta d'errore: si scarica solo una tessera valida."""
    u = _chi()
    if not u:
        return None, errore("Persona non trovata.", 404)
    t = _tessera(u)
    s = _scheda(u, t, True)
    if s["stato"] != "valida":
        return None, errore("La tessera si può scaricare solo quando è valida: per chiarimenti parla con la sede.", 409)
    return s, None


@bp.route("/api/tessera/pdf")
@accesso
def api_pdf():
    s, err = _pronta()
    if err:
        return err
    return Response(_pdf(s), mimetype="application/pdf", headers={"Content-Disposition": f'attachment; filename="tessera-{s["numero"]}.pdf"'})


@bp.route("/api/tessera/png")
@accesso
def api_png():
    s, err = _pronta()
    if err:
        return err
    try:
        dati = _png(s)
    except ImportError:
        return errore("Su questo server non si possono creare immagini: scarica il PDF.", 501)
    return Response(dati, mimetype="image/png", headers={"Content-Disposition": f'attachment; filename="tessera-{s["numero"]}.png"'})


# ---------------------------------------------------------------- verifica

def _impronta(chiave=None):
    """Impronta dell'indirizzo di chi controlla: cambia ogni giorno, non permette di risalire all'indirizzo."""
    return hashlib.sha256(f"{nucleo.segreto('segreto')}|{date.today().isoformat()}|{chiave or nucleo.ip_cliente()}".encode()).hexdigest()[:16]


def _troppe(impronta, quante, minuti=10):
    da = (datetime.now() - timedelta(minutes=minuti)).isoformat(timespec="seconds")
    return una("select count(*) n from tessera_verifiche where impronta=? and quando>=?", (impronta, da))["n"] >= quante


def _verifica(t, modo, impronta):
    """Controlla una tessera (t può essere None se il codice non esiste), lo scrive nel registro e avvisa le automazioni."""
    u = t and _persona(t["utente_id"])
    valida = bool(u) and _stato(u, t) == "valida"
    db().execute("insert into tessera_verifiche(quando, utente_id, esito, modo, impronta) values(?,?,?,?,?)",
                 (ora(), u["id"] if u else None, "valida" if valida else ("non_valida" if u else "sconosciuta"), modo, impronta))
    db().commit()
    if u:
        evento("tessera_verificata", u["contatto_id"], esito="valida" if valida else "non_valida", modo=modo)
    adesso = datetime.now()
    out = dict(valida=valida, sede=imp("nome_sede"), quando=f"{adesso.day} {MESI[adesso.month - 1]} {adesso.year}, ore {adesso:%H:%M}", riga=_riga())
    if valida:
        out.update(nome=_nome_breve(u), livello=_livello(u)[0],
                   attesta="l'iscrizione al sindacato" if _attesta() == "iscrizione" else "la registrazione alla piattaforma")
    return out


PAGINA = """<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Verifica della tessera · {{ v.sede }}</title>
<link rel="stylesheet" href="/static/app.css">
<link rel="stylesheet" href="/tema.css">
<style>
body{display:grid;place-items:center;min-height:100%;padding:24px 16px;background:radial-gradient(90% 60% at 50% 0%,color-mix(in srgb,var(--verde) 12%,transparent),transparent 70%),var(--bg)}
.v{width:min(420px,100%);background:var(--card);border:1px solid var(--bordo);border-radius:26px;padding:32px 24px 22px;text-align:center;box-shadow:0 24px 60px -24px color-mix(in srgb,var(--verde) 40%,transparent),0 2px 6px rgba(16,24,21,.05)}
.sigillo{width:92px;height:92px;border-radius:50%;margin:0 auto 16px;display:grid;place-items:center;color:#fff;background:linear-gradient(145deg,color-mix(in srgb,var(--c) 60%,#fff),var(--c) 55%,color-mix(in srgb,var(--c) 80%,#000));box-shadow:0 12px 26px -8px color-mix(in srgb,var(--c) 55%,transparent),inset 0 2px 0 rgba(255,255,255,.35)}
.si{--c:var(--verde)}.no{--c:var(--rosso)}.piano{--c:var(--mut)}
h1{font-size:25px;margin-bottom:4px}.nome{font-size:21px;font-weight:700;margin:16px 0 8px;overflow-wrap:anywhere}
.quando{margin:18px 0 0;padding-top:14px;border-top:1px solid var(--grigio2);font-size:13.5px;color:var(--mut)}.quando b{color:var(--ink);display:block;font-size:15px}
.piede{font-size:12px;color:var(--mut);margin:14px 0 0}
</style>
</head>
<body>
<main class="v">
{% if frena %}
  <div class="sigillo piano" aria-hidden="true"><svg viewBox="0 0 24 24" width="44" height="44" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M12 7v6M12 17h.01"/></svg></div>
  <h1>Troppe verifiche</h1>
  <p class="mut">Da questo collegamento sono partite troppe verifiche in pochi minuti. Aspetta dieci minuti e riprova.</p>
{% elif v.valida %}
  <div class="sigillo si" aria-hidden="true"><svg viewBox="0 0 24 24" width="48" height="48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></div>
  <h1>Tessera valida</h1>
  <p class="mut">Attesta {{ v.attesta }}.</p>
  <p class="nome">{{ v.nome }}</p>
  {% if v.livello %}<p><span class="pill verde">{{ v.livello }}</span></p>{% endif %}
{% else %}
  <div class="sigillo no" aria-hidden="true"><svg viewBox="0 0 24 24" width="44" height="44" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M7 7l10 10M17 7L7 17"/></svg></div>
  <h1>Tessera non valida</h1>
  <p class="mut">Questo codice non corrisponde a una tessera valida: può essere stato rigenerato, sospeso o scritto male.</p>
{% endif %}
{% if not frena %}
  <p class="quando"><b>{{ v.sede }}</b>Verifica del {{ v.quando }}</p>
  <p class="piede">{{ v.riga }}. Questa pagina mostra solo l'esito della verifica.</p>
{% endif %}
</main>
</body>
</html>"""


@bp.route("/t/<token>")
def pubblica(token):
    """Pagina pubblica di verifica: nessun accesso, nessuno script, solo l'esito."""
    imp_ = _impronta()
    if _troppe(imp_, 30):
        return render_template_string(PAGINA, frena=True, v=dict(sede=imp("nome_sede"))), 429
    t = una("select * from tessera_tessere where token=?", (token,)) if 20 <= len(token) <= 80 else None
    v = _verifica(t, "qr", imp_)
    return render_template_string(PAGINA, frena=False, v=v), (200 if v["valida"] else 404)


@bp.route("/api/tessera/verifica", methods=["POST"])
@solo_team
def api_verifica():
    codice = re.sub(r"[^A-Z0-9]", "", str((request.get_json(force=True) or {}).get("codice") or "").upper())
    if len(codice) != 8:
        return errore("Il codice di verifica ha 8 caratteri, per esempio ABCD-2345: lo trovi sul retro della tessera.")
    imp_ = _impronta(f"utente {g.utente['id']}")
    if _troppe(imp_, 60):
        return errore("Troppe verifiche in pochi minuti: aspetta un momento e riprova.", 429)
    return jsonify(verifica=_verifica(una("select * from tessera_tessere where codice=?", (codice,)), "codice", imp_))


@bp.route("/api/tessera/verifiche")
@solo_team
def api_verifiche():
    out = righe("select v.quando, v.esito, v.modo, v.utente_id, u.nome, u.ruolo, u.livello_id, u.contatto_id, c.nome cnome, c.cognome ccognome "
                "from tessera_verifiche v left join utenti u on u.id=v.utente_id left join contatti c on c.id=u.contatto_id order by v.id desc limit 100")
    return jsonify(verifiche=[dict(quando=x["quando"], esito=x["esito"], modo=x["modo"], nome=_nome_breve(x) if x["utente_id"] and x["nome"] else "") for x in out])


# ---------------------------------------------------------------- team

@bp.route("/api/tessera/elenco")
@solo_team
def api_elenco():
    q = f"%{testo(request.args, 'q', 60).lower()}%"
    out = []
    for u in righe("select u.id, u.nome, u.ruolo, u.attivo, u.creato, u.contatto_id, u.livello_id, c.nome cnome, c.cognome ccognome, c.stato cstato "
                   f"from utenti u left join contatti c on c.id=u.contatto_id where {NON_TEAM} and lower(u.nome) like ? order by u.nome limit 200", (q,)):
        t = una("select * from tessera_tessere where utente_id=?", (u["id"],)) or dict(sospesa=0, numero="", nota="")
        out.append(dict(id=u["id"], nome=u["nome"], livello=_livello(u)[0], numero=t["numero"], stato=_stato(u, t), dal=u["creato"]))
    return jsonify(persone=out, attesta=_attesta())


@bp.route("/api/tessera/persona/<int:uid>")
@solo_team
def api_persona(uid):
    u = _persona(uid)
    if not u:
        return errore("Questa persona non c'è o fa parte del team (il team non ha una tessera).", 404)
    return jsonify(tessera=_scheda(u, _tessera(u), False),
                   verifiche=righe("select quando, esito, modo from tessera_verifiche where utente_id=? order by id desc limit 10", (uid,)))


@bp.route("/api/tessera/sospendi", methods=["POST"])
@solo_team
def api_sospendi():
    j = request.get_json(force=True) or {}
    u = _chi(j)
    if not u:
        return errore("Scegli la persona.", 404)
    _tessera(u)
    si = 1 if j.get("sospesa") else 0
    db().execute("update tessera_tessere set sospesa=?, nota=? where utente_id=?", (si, testo(j, "nota", 200) if si else "", u["id"]))
    db().commit()
    registro("tessera: sospesa" if si else "tessera: riattivata", f"{u['nome']} {testo(j, 'nota', 200)}".strip())
    return jsonify(ok=True, tessera=_scheda(u, _tessera(u), False))


@bp.route("/api/tessera/convenzioni", methods=["GET", "POST"])
@solo_team
def api_convenzioni():
    if request.method == "POST":
        j = request.get_json(force=True) or {}
        titolo, link = testo(j, "titolo", 80), testo(j, "link", 300)
        if len(titolo) < 3:
            return errore("Dai un titolo alla convenzione (almeno 3 lettere).")
        if link and not re.fullmatch(r"https://[^\s<>\"']{4,}", link):
            return errore("Il link deve cominciare con https:// (oppure lascialo vuoto).")
        v = (titolo, testo(j, "descrizione", 400), testo(j, "come", 400), link, 0 if j.get("attiva") is False else 1)
        d = db()
        if j.get("id"):
            if not d.execute("update tessera_convenzioni set titolo=?, descrizione=?, come=?, link=?, attiva=? where id=?", v + (j["id"],)).rowcount:
                return errore("Convenzione non trovata.", 404)
            cid = int(j["id"])
        else:
            cid = d.execute("insert into tessera_convenzioni(titolo, descrizione, come, link, attiva, creata) values(?,?,?,?,?,?)", v + (ora(),)).lastrowid
        d.commit()
        nucleo.metti_livelli("convenzione", cid, j.get("livelli") or [])
        registro("tessera: convenzione salvata", titolo)
    return jsonify(convenzioni=_convenzioni(True), livelli=righe("select id, nome from livelli order by ordine, id"))


@bp.route("/api/tessera/convenzioni/<int:cid>", methods=["DELETE"])
@solo_team
def api_convenzione_elimina(cid):
    c = una("select titolo from tessera_convenzioni where id=?", (cid,))
    if not c:
        return errore("Convenzione non trovata.", 404)
    nucleo.metti_livelli("convenzione", cid, [])
    db().execute("delete from tessera_convenzioni where id=?", (cid,))
    db().commit()
    registro("tessera: convenzione eliminata", c["titolo"])
    return jsonify(ok=True)


@bp.route("/api/tessera/impostazioni", methods=["POST"])
@solo_admin
def api_impostazioni():
    j = request.get_json(force=True) or {}
    if "attesta" in j:
        if j["attesta"] not in ATTESTA:
            return errore("Scegli che cosa attesta la tessera: la registrazione alla piattaforma oppure l'iscrizione al sindacato.")
        metti_imp("tessera_attesta", j["attesta"])
    if "riga" in j:
        metti_imp("tessera_riga", testo(j, "riga", 60) or RIGA)
    registro("tessera: impostazioni", f"attesta {_attesta()} · {_riga()}")
    return jsonify(ok=True, attesta=_attesta(), riga=_riga())


@riquadro
def _riquadri():
    iscr = "and c.stato='iscritto'" if _attesta() == "iscrizione" else ""
    attive = una(f"select count(*) n from utenti u left join contatti c on c.id=u.contatto_id left join tessera_tessere t on t.utente_id=u.id "
                 f"where {NON_TEAM} and u.attivo=1 and coalesce(t.sospesa, 0)=0 {iscr}")["n"]
    m30 = (datetime.now() - timedelta(days=30)).isoformat(timespec="seconds")
    return [dict(titolo="Tessere attive", valore=attive, nota="attestano l'iscrizione" if iscr else "una per ogni persona registrata", vista="tessera"),
            dict(titolo="Verifiche", valore=una("select count(*) n from tessera_verifiche where quando>=?", (m30,))["n"], nota="negli ultimi 30 giorni", vista="tessera")]


# ---------------------------------------------------------------- file da scaricare

def _latino(s):
    return str(s or "").encode("cp1252", "replace").decode("cp1252")


def _pdf(s):
    """A4 con fronte e retro della tessera in misura vera (85,6 × 54 mm) e i segni di taglio."""
    from reportlab.graphics import renderPDF
    from reportlab.graphics.barcode.qr import QrCodeWidget
    from reportlab.graphics.shapes import Drawing
    from reportlab.lib.colors import Color, HexColor, white
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas

    verde, oro = (HexColor(x) for x in _tinte())
    scuro = Color(verde.red * .72, verde.green * .72, verde.blue * .72)
    chiaro = Color(verde.red + (1 - verde.red) * .22, verde.green + (1 - verde.green) * .22, verde.blue + (1 - verde.blue) * .22)
    inchiostro, grigio = HexColor("#101815"), HexColor("#5f6b65")
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setTitle(_latino(f"Tessera {s['numero']} - {s['sede']}"))
    c.setAuthor(_latino(s["sede"]))
    W, H = A4
    w, h, r = 85.6 * mm, 54 * mm, 3.2 * mm
    x = (W - w) / 2

    def segni(y):
        c.setStrokeColor(inchiostro)
        c.setLineWidth(.25)
        for px, dx in ((x, -1), (x + w, 1)):
            for py, dy in ((y, -1), (y + h, 1)):
                c.line(px + dx * 2 * mm, py, px + dx * 7 * mm, py)
                c.line(px, py + dy * 2 * mm, px, py + dy * 7 * mm)

    def dentro(y):
        p = c.beginPath()
        p.roundRect(x, y, w, h, r)
        c.clipPath(p, stroke=0, fill=0)

    c.setFillColor(grigio)
    c.setFont("Helvetica", 9)
    c.drawCentredString(W / 2, H - 22 * mm, _latino(f"{s['sede']} · {s['riga']}"))
    c.drawCentredString(W / 2, H - 27 * mm, "Ritaglia lungo i segni: sopra il fronte, sotto il retro. Misura di una carta: 85,6 × 54 mm.")

    # fronte
    y = H - 100 * mm
    segni(y)
    c.saveState()
    dentro(y)
    c.linearGradient(x, y + h, x + w, y, (chiaro, verde, scuro), (0, .5, 1))
    c.setFillColor(Color(1, 1, 1, alpha=.08))
    c.circle(x + w - 8 * mm, y + h + 2 * mm, 26 * mm, stroke=0, fill=1)
    c.setFillColor(Color(oro.red, oro.green, oro.blue, alpha=.20))
    c.circle(x - 6 * mm, y - 10 * mm, 24 * mm, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 10.5)
    c.drawString(x + 6 * mm, y + h - 9 * mm, _latino(s["sede"])[:44])
    c.setFillColor(Color(1, 1, 1, alpha=.8))
    c.setFont("Helvetica", 6.5)
    c.drawString(x + 6 * mm, y + h - 12.6 * mm, _latino(s["riga"]))
    c.setFillColor(white)
    nome = _latino(s["nome"])
    corpo = 17
    while corpo > 9 and c.stringWidth(nome, "Helvetica-Bold", corpo) > w - 12 * mm:
        corpo -= .5
    c.setFont("Helvetica-Bold", corpo)
    c.drawString(x + 6 * mm, y + 24 * mm, nome)
    if s["livello"]:
        liv = _latino(s["livello"]).upper()
        lw = c.stringWidth(liv, "Helvetica-Bold", 7) + 8 * mm
        c.setFillColor(oro)
        c.rect(x + w - lw, y + 14.5 * mm, lw, 5.6 * mm, stroke=0, fill=1)
        c.setFillColor(HexColor("#2a1d00"))
        c.setFont("Helvetica-Bold", 7)
        c.drawString(x + w - lw + 4 * mm, y + 16.4 * mm, liv)
    c.setFillColor(Color(1, 1, 1, alpha=.75))
    c.setFont("Helvetica", 5.6)
    c.drawString(x + 6 * mm, y + 9.4 * mm, "SULLA PIATTAFORMA DAL")
    c.drawRightString(x + w - 6 * mm, y + 9.4 * mm, "TESSERA N.")
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(x + 6 * mm, y + 5.6 * mm, _latino(s["dal"]))
    c.drawRightString(x + w - 6 * mm, y + 5.6 * mm, s["numero"])
    c.restoreState()

    # retro
    y = H - 175 * mm
    segni(y)
    c.saveState()
    dentro(y)
    c.setFillColor(HexColor("#fbfcfb"))
    c.rect(x, y, w, h, stroke=0, fill=1)
    c.setFillColor(verde)
    c.rect(x, y + h - 7 * mm, w, 7 * mm, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 7)
    c.drawString(x + 6 * mm, y + h - 4.6 * mm, _latino(s["sede"])[:60])
    lato = 34 * mm
    qr = QrCodeWidget(s["indirizzo"], barLevel="M", barBorder=2)
    b = qr.getBounds()
    dis = Drawing(lato, lato, transform=[lato / (b[2] - b[0]), 0, 0, lato / (b[3] - b[1]), 0, 0])
    dis.add(qr)
    renderPDF.draw(dis, c, x + 5 * mm, y + 6 * mm)
    tx = x + 5 * mm + lato + 4 * mm
    c.setFillColor(grigio)
    c.setFont("Helvetica", 5.8)
    c.drawString(tx, y + 35 * mm, "CODICE DI VERIFICA")
    c.setFillColor(inchiostro)
    c.setFont("Courier-Bold", 13)
    c.drawString(tx, y + 29.5 * mm, s["codice"])
    c.setFillColor(grigio)
    c.setFont("Helvetica", 6.2)
    for i, riga in enumerate(("Inquadra il codice per controllare", "che la tessera sia valida.", "", _latino(s["riga"]) + ".", "Attesta " + ("l'iscrizione al sindacato." if s["attesta"] == "iscrizione" else "la registrazione"),
                              "" if s["attesta"] == "iscrizione" else "alla piattaforma.")):
        c.drawString(tx, y + 23 * mm - i * 2.9 * mm, riga)
    c.restoreState()
    c.setStrokeColor(HexColor("#d5dbd7"))
    c.setLineWidth(.4)
    c.roundRect(x, y, w, h, r, stroke=1, fill=0)
    c.showPage()
    c.save()
    return buf.getvalue()


def _png(s):
    """Fronte e retro in un'immagine sola, da tenere tra le foto del telefono."""
    from PIL import Image, ImageDraw, ImageFont

    def font(n):
        try:
            return ImageFont.load_default(size=n)
        except TypeError:
            return ImageFont.load_default()

    def rgb(esa, k=1.0, verso=None):
        v = [int(esa[i:i + 2], 16) for i in (1, 3, 5)]
        if verso is not None:
            return tuple(int(a + (verso - a) * k) for a in v)
        return tuple(int(a * k) for a in v)

    verde, oro = _tinte()
    W, H, R, M = 1012, 638, 44, 40
    im = Image.new("RGB", (W + 2 * M, 2 * H + 3 * M), "#f4f6f4")
    forma = Image.new("L", (W, H), 0)
    ImageDraw.Draw(forma).rounded_rectangle((0, 0, W - 1, H - 1), R, fill=255)

    # fronte: sfumatura in diagonale e due aloni
    sfum = Image.new("L", (2, 2))
    sfum.putdata([255, 150, 150, 0])
    sfum = sfum.resize((W, H), Image.BILINEAR)
    fronte = Image.composite(Image.new("RGB", (W, H), rgb(verde, .28, 255)), Image.new("RGB", (W, H), rgb(verde, .68)), sfum).convert("RGBA")
    aloni = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    da = ImageDraw.Draw(aloni)
    da.ellipse((W - 420, -330, W + 200, 290), fill=(255, 255, 255, 22))
    da.ellipse((-300, H - 240, 290, H + 350), fill=rgb(oro) + (50,))
    fronte = Image.alpha_composite(fronte, aloni)
    d = ImageDraw.Draw(fronte)
    d.text((70, 62), s["sede"][:44], font=font(40), fill="white")
    d.text((70, 116), s["riga"], font=font(24), fill=(255, 255, 255, 215))
    corpo = 66
    while corpo > 34 and d.textlength(s["nome"], font=font(corpo)) > W - 140:
        corpo -= 2
    d.text((70, 300 - corpo), s["nome"], font=font(corpo), fill="white")
    if s["livello"]:
        liv, f = s["livello"].upper(), font(26)
        lw = int(d.textlength(liv, font=f)) + 90
        d.rectangle((W - lw, 400, W, 462), fill=rgb(oro))
        d.text((W - lw + 44, 416), liv, font=f, fill="#2a1d00")
    d.text((70, 508), "SULLA PIATTAFORMA DAL", font=font(20), fill=(255, 255, 255, 200))
    d.text((70, 538), s["dal"], font=font(32), fill="white")
    num = "N. " + s["numero"]
    d.text((W - 70 - d.textlength("TESSERA", font=font(20)), 508), "TESSERA", font=font(20), fill=(255, 255, 255, 200))
    d.text((W - 70 - d.textlength(num, font=font(32)), 538), num, font=font(32), fill="white")
    im.paste(fronte.convert("RGB"), (M, M), forma)

    # retro: chiaro, con il codice da inquadrare
    retro = Image.new("RGB", (W, H), "#fbfcfb")
    d = ImageDraw.Draw(retro)
    d.rectangle((0, 0, W, 84), fill=rgb(verde))
    d.text((70, 26), s["sede"][:60], font=font(28), fill="white")
    q, lato = s["qr"], 470
    passo = lato // (len(q) + 4)
    ox, oy = 70 + 2 * passo, 128 + 2 * passo
    d.rounded_rectangle((70, 128, 70 + passo * (len(q) + 4), 128 + passo * (len(q) + 4)), 18, fill="white", outline="#e1e6e2")
    for r_, riga in enumerate(q):
        for c_, v in enumerate(riga):
            if v == "1":
                d.rectangle((ox + c_ * passo, oy + r_ * passo, ox + (c_ + 1) * passo - 1, oy + (r_ + 1) * passo - 1), fill="#101815")
    tx = 70 + passo * (len(q) + 4) + 50
    d.text((tx, 190), "CODICE DI VERIFICA", font=font(22), fill="#5f6b65")
    d.text((tx, 224), s["codice"], font=font(56), fill="#101815")
    for i, riga in enumerate(("Inquadra il codice per controllare", "che la tessera sia valida.", "", s["riga"] + ".",
                              "Attesta " + ("l'iscrizione al sindacato." if s["attesta"] == "iscrizione" else "la registrazione"),
                              "" if s["attesta"] == "iscrizione" else "alla piattaforma.")):
        d.text((tx, 330 + i * 34), riga[:34], font=font(22), fill="#5f6b65")
    im.paste(retro, (M, H + 2 * M), forma)
    ImageDraw.Draw(im).rounded_rectangle((M, H + 2 * M, M + W - 1, 2 * H + 2 * M - 1), R, outline="#d5dbd7", width=2)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return buf.getvalue()
