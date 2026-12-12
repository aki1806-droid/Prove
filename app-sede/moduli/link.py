"""Link e QR — link tracciati con indirizzo breve (/l/<codice>), codici QR da stampare, conteggio dei clic. Solo per il team.

Scelte fatte qui:
- /l/<codice> reindirizza soltanto alla destinazione salvata dal team (mai a un indirizzo preso dalla richiesta): niente open redirect;
- il link personale /l/<codice>/<gettone> porta il numero del contatto e una firma HMAC fatta con una chiave che sta nelle
  impostazioni (creata al primo uso): non serve una riga per ogni coppia link-contatto. Un gettone sbagliato non blocca la
  persona: va alla destinazione lo stesso, ma il clic resta anonimo;
- dell'indirizzo IP non si salva niente: solo un'impronta che cambia ogni giorno (hash con la chiave), per contare gli unici;
- i programmi che aprono i link da soli (anteprime di WhatsApp, motori di ricerca, filtri) vengono reindirizzati ma non contati;
- l'evento link_cliccato parte al massimo una volta al giorno per la stessa persona sullo stesso link, così un'automazione non
  riparte a ogni clic ripetuto.
"""
import csv
import hashlib
import hmac
import io
import re
import secrets
import time
from datetime import date, timedelta
from html import escape
from urllib.parse import urlsplit

from flask import Blueprint, Response, jsonify, redirect, request

import nucleo
from nucleo import (schema, db, righe, una, ora, oggi, testo, errore, registro, imp, solo_team, evento, innesco, riquadro,
                    troppi, ip_cliente)

bp = Blueprint("link", __name__)
schema("""
create table if not exists link_cartelle(id integer primary key, nome text not null, creata text not null);
create table if not exists link_link(id integer primary key, nome text not null, destinazione text not null, codice text unique not null,
  cartella_id int, attivo int not null default 1, scadenza text, creato text not null, creato_da text);
create table if not exists link_clic(id integer primary key, link_id int not null, quando text not null, giorno text not null,
  contatto_id int, dispositivo text not null default 'computer', impronta text not null default '');
create index if not exists link_clic_link on link_clic(link_id, giorno);
create table if not exists link_qr(id integer primary key, nome text not null, contenuto text not null, cartella_id int, creato text not null);
""")
innesco("link_cliccato", "Una persona ha cliccato un link tracciato", ["link"])

CODICE = re.compile(r"[a-z0-9][a-z0-9-]{1,38}[a-z0-9]")
SEGNAPOSTO = re.compile(r"\{\{\s*link\.([A-Za-z0-9-]{3,40})\s*\}\}")
ALFABETO = "abcdefghjkmnpqrstuvwxyz23456789"   # senza 0, o, 1, l, i: si detta senza sbagliare
AUTOMI = re.compile(r"bot\b|bot/|crawl|spider|preview|facebookexternalhit|whatsapp|slurp|monitor|curl/|wget/|python-requests|headless", re.I)
DISPOSITIVI = {"telefono": "Telefono", "tablet": "Tablet", "computer": "Computer"}
QR_MAX = 600
FRENO = {}


# ---------------------------------------------------------------- attrezzi

def _base():
    """Indirizzo della piattaforma. Fuori da una richiesta (lavori in sottofondo) vale solo quello scritto nelle impostazioni."""
    try:
        return nucleo.indirizzo_base()
    except RuntimeError:
        return imp("indirizzo")


def _chiave():
    return nucleo.segreto("link_chiave").encode()


def _firma(link_id, contatto_id):
    return hmac.new(_chiave(), f"{int(link_id)}:{int(contatto_id)}".encode(), hashlib.sha256).hexdigest()[:20]


def _gettone(link_id, contatto_id):
    return f"{int(contatto_id):x}-{_firma(link_id, contatto_id)}"


def _contatto_del_gettone(link_id, gettone):
    """-> id del contatto, oppure None se il gettone non è stato fatto da noi per questo link."""
    m = re.fullmatch(r"([0-9a-f]{1,12})-([0-9a-f]{20})", gettone or "")
    if not m:
        return None
    cid = int(m.group(1), 16)
    if not hmac.compare_digest(m.group(2), _firma(link_id, cid)):
        return None
    return cid if una("select 1 from contatti where id=?", (cid,)) else None


def _pubblico(l):
    return f"{_base()}/l/{l['codice']}"


def personale(link_id, contatto_id):
    """Indirizzo del link per una persona precisa: il suo clic verrà attribuito a lei. -> url ('' se il link non c'è)."""
    l = una("select id, codice from link_link where id=?", (link_id,))
    if not l:
        return ""
    if not contatto_id:
        return _pubblico(l)
    return f"{_pubblico(l)}/{_gettone(l['id'], contatto_id)}"


def sostituisci(testo_, contatto_id=None):
    """Mette al posto di {{link.CODICE}} l'indirizzo del link (personale se c'è il contatto). I codici che non esistono restano come sono."""
    def cambia(m):
        l = una("select id, codice from link_link where codice=?", (m.group(1).lower(),))
        if not l:
            return m.group(0)
        return personale(l["id"], contatto_id) if contatto_id else _pubblico(l)
    return SEGNAPOSTO.sub(cambia, str(testo_ or ""))


def _destinazione(t):
    """Controlla l'indirizzo di arrivo. -> (indirizzo, None) oppure (None, frase d'errore)."""
    t = str(t or "").strip()
    if not t:
        return None, "Scrivi l'indirizzo a cui deve portare il link."
    if len(t) > 2000 or re.search(r"[\s\x00-\x1f\x7f<>\"\\]", t):
        return None, "L'indirizzo di arrivo non è valido: niente spazi né caratteri strani, al massimo 2000 caratteri."
    try:
        u = urlsplit(t)
        host, _ = u.hostname, u.port
    except ValueError:
        return None, "L'indirizzo di arrivo non è scritto bene: controllalo."
    if u.scheme.lower() not in ("http", "https"):
        return None, "L'indirizzo di arrivo deve cominciare con https:// oppure http://."
    if not host or u.username is not None or u.password is not None or not (":" in host or re.fullmatch(r"[\w.-]+", host)):
        return None, "L'indirizzo di arrivo non è valido: serve un sito, ad esempio https://www.esempio.it/pagina."
    nostro = urlsplit(_base() or "")
    if nostro.hostname and host.lower() == nostro.hostname.lower() and (u.port == nostro.port) and re.match(r"/l/", u.path):
        return None, "Un link tracciato non può portare a un altro link tracciato di questa piattaforma."
    return t, None


def _codice_nuovo():
    while True:
        c = "".join(secrets.choice(ALFABETO) for _ in range(6))
        if not una("select 1 from link_link where codice=?", (c,)):
            return c


def _scadenza(t):
    """'' -> (None, None); data valida -> (aaaa-mm-gg, None); altrimenti errore."""
    t = str(t or "").strip()
    if not t:
        return None, None
    try:
        return date.fromisoformat(t[:10]).isoformat(), None
    except ValueError:
        return None, "La data di scadenza non è valida."


def _cartella(v):
    """-> id di una cartella che esiste, oppure None."""
    return int(v) if str(v or "").isdigit() and una("select 1 from link_cartelle where id=?", (int(v),)) else None


def _stato(l):
    if not l["attivo"]:
        return "spento"
    if l["scadenza"] and l["scadenza"] < oggi():
        return "scaduto"
    return "attivo"


def _dispositivo(ua):
    ua = (ua or "").lower()
    if "ipad" in ua or "tablet" in ua or ("android" in ua and "mobile" not in ua):
        return "tablet"
    if "mobi" in ua or "iphone" in ua or "android" in ua:
        return "telefono"
    return "computer"


def _impronta(ip, ua):
    """Cambia ogni giorno e non si può riportare all'indirizzo IP: serve solo a contare le persone diverse."""
    return hmac.new(_chiave(), f"{oggi()}|{ip}|{ua}".encode("utf-8", "replace"), hashlib.sha256).hexdigest()[:16]


def _nome_contatto(c):
    return (" ".join(x for x in (c.get("nome"), c.get("cognome")) if x) or c.get("email") or f"Contatto {c['id']}") if c else ""


# ---------------------------------------------------------------- pagina pubblica

PAGINA = """<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>{titolo}</title>
<style>body{{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#f4f6f4;color:#101815;margin:0;padding:24px}}
main{{max-width:460px;margin:12vh auto 0;background:#fff;border:1px solid #e1e6e2;border-radius:16px;padding:28px}}
h1{{font-size:22px;margin:0 0 10px}}p{{margin:0 0 10px;line-height:1.5;color:#414b46}}small{{color:#5f6b65}}</style></head>
<body><main><h1>{titolo}</h1><p>{testo}</p><small>{sede}</small></main></body></html>"""


def _pagina(titolo, testo_, codice):
    return Response(PAGINA.format(titolo=escape(titolo), testo=escape(testo_), sede=escape(imp("nome_sede"))), status=codice, mimetype="text/html")


@bp.route("/l/<codice>")
@bp.route("/l/<codice>/<gettone>")
def apri(codice, gettone=None):
    """Pubblica: conta il clic e manda alla destinazione salvata dal team. Nessun parametro della richiesta decide dove si va."""
    l = una("select * from link_link where codice=?", (codice.lower()[:40],))
    if not l:
        return _pagina("Questo link non esiste", "L'indirizzo non è completo oppure il link è stato tolto. Controlla di averlo copiato tutto, o chiedi alla sede.", 404)
    stato = _stato(l)
    if stato == "scaduto":
        return _pagina("Questo link è scaduto", "Il link non è più valido: era a tempo. Se ti serve ancora, chiedi alla sede quello nuovo.", 410)
    if stato == "spento":
        return _pagina("Questo link non è più attivo", "La sede lo ha disattivato. Se ti serve ancora, chiedi quello nuovo.", 410)
    ua = request.headers.get("User-Agent", "")[:400]
    if request.method == "GET" and not AUTOMI.search(ua) and ua:
        try:
            _conta(l, gettone, ua)
        except Exception:          # contare non deve mai impedire alla persona di arrivare
            pass
    return redirect(l["destinazione"], 302)


def _conta(l, gettone, ua):
    ip = ip_cliente()
    impronta = _impronta(ip, ua)
    if troppi(FRENO, impronta, 30, 60):    # la stessa persona che ricarica senza sosta: arriva, ma non si conta più
        return
    FRENO.setdefault(impronta, []).append(time.time())
    if len(FRENO) > 5000:
        FRENO.clear()
    cid = _contatto_del_gettone(l["id"], gettone) if gettone else None
    gia = cid and una("select 1 from link_clic where link_id=? and contatto_id=? and giorno=?", (l["id"], cid, oggi()))
    d = db()
    d.execute("insert into link_clic(link_id, quando, giorno, contatto_id, dispositivo, impronta) values(?,?,?,?,?,?)",
              (l["id"], ora(), oggi(), cid, _dispositivo(ua), impronta))
    d.commit()
    if cid and not gia:
        evento("link_cliccato", cid, link=l["codice"], titolo=l["nome"])


# ---------------------------------------------------------------- elenco e gestione

def _con_numeri(ll):
    if not ll:
        return ll
    da = (date.today() - timedelta(days=6)).isoformat()
    n = {r["link_id"]: r for r in righe("select link_id, count(*) clic, count(distinct impronta) unici, sum(giorno>=?) sette, max(quando) ultimo "
                                        "from link_clic group by link_id", (da,))}
    for l in ll:
        x = n.get(l["id"]) or {}
        l.update(clic=x.get("clic") or 0, unici=x.get("unici") or 0, sette=x.get("sette") or 0, ultimo=x.get("ultimo"),
                 stato=_stato(l), indirizzo=_pubblico(l))
    return ll


def _tutto():
    return dict(cartelle=righe("select id, nome from link_cartelle order by nome collate nocase"),
                link=_con_numeri(righe("select * from link_link order by id desc")),
                qr=righe("select * from link_qr order by id desc"), base=_base())


@bp.route("/api/link")
@solo_team
def api_elenco():
    return jsonify(**_tutto())


def _leggi_link(j, vecchio=None):
    """Dai campi della finestra ai valori da salvare. -> (dict, None) oppure (None, frase d'errore)."""
    nome = testo(j, "nome", 120)
    if len(nome) < 2:
        return None, "Dai un nome al link: serve a riconoscerlo nell'elenco."
    dest, err = _destinazione(j.get("destinazione"))
    if err:
        return None, err
    codice = str(j.get("codice") or "").strip().lower()
    if not codice:
        codice = vecchio["codice"] if vecchio else _codice_nuovo()
    elif not CODICE.fullmatch(codice):
        return None, "Il codice breve può avere solo lettere minuscole, numeri e trattini, da 3 a 40 caratteri (esempio: assemblea-maggio)."
    elif una("select 1 from link_link where codice=? and id<>?", (codice, vecchio["id"] if vecchio else 0)):
        return None, "Questo codice breve è già usato da un altro link: scegline un altro."
    scad, err = _scadenza(j.get("scadenza"))
    if err:
        return None, err
    return dict(nome=nome, destinazione=dest, codice=codice, scadenza=scad, cartella_id=_cartella(j.get("cartella_id"))), None


@bp.route("/api/link", methods=["POST"])
@solo_team
def api_crea():
    v, err = _leggi_link(request.get_json(silent=True) or {})
    if err:
        return errore(err)
    cur = db().execute("insert into link_link(nome, destinazione, codice, cartella_id, scadenza, creato, creato_da) values(?,?,?,?,?,?,?)",
                       (v["nome"], v["destinazione"], v["codice"], v["cartella_id"], v["scadenza"], ora(), nucleo.g.utente["nome"]))
    db().commit()
    registro("link tracciato creato", f"{v['nome']} → {v['destinazione'][:200]}")
    return jsonify(ok=True, id=cur.lastrowid, **_tutto())


def _link(lid):
    return una("select * from link_link where id=?", (lid,))


@bp.route("/api/link/<int:lid>", methods=["POST"])
@solo_team
def api_modifica(lid):
    l = _link(lid)
    if not l:
        return errore("Questo link non c'è più: aggiorna la pagina.", 404)
    v, err = _leggi_link(request.get_json(silent=True) or {}, l)
    if err:
        return errore(err)
    db().execute("update link_link set nome=?, destinazione=?, codice=?, cartella_id=?, scadenza=? where id=?",
                 (v["nome"], v["destinazione"], v["codice"], v["cartella_id"], v["scadenza"], lid))
    db().commit()
    if v["destinazione"] != l["destinazione"] or v["codice"] != l["codice"]:
        registro("link tracciato modificato", f"{v['nome']}: /l/{v['codice']} → {v['destinazione'][:200]}")
    return jsonify(ok=True, id=lid, **_tutto())


@bp.route("/api/link/<int:lid>/stato", methods=["POST"])
@solo_team
def api_stato(lid):
    l = _link(lid)
    if not l:
        return errore("Questo link non c'è più: aggiorna la pagina.", 404)
    attivo = 1 if (request.get_json(silent=True) or {}).get("attivo") else 0
    db().execute("update link_link set attivo=? where id=?", (attivo, lid))
    db().commit()
    registro("link tracciato " + ("riattivato" if attivo else "disattivato"), l["nome"])
    return jsonify(ok=True, **_tutto())


@bp.route("/api/link/<int:lid>", methods=["DELETE"])
@solo_team
def api_elimina(lid):
    l = _link(lid)
    if not l:
        return errore("Questo link non c'è più: aggiorna la pagina.", 404)
    d = db()
    d.execute("delete from link_clic where link_id=?", (lid,))
    d.execute("delete from link_link where id=?", (lid,))
    d.commit()
    registro("link tracciato eliminato", f"{l['nome']} (/l/{l['codice']})")
    return jsonify(ok=True, **_tutto())


# ---------------------------------------------------------------- analisi

def _analisi(l, giorni=30):
    lid = l["id"]
    tot = una("select count(*) clic, count(distinct impronta) unici, count(distinct contatto_id) persone from link_clic where link_id=?", (lid,))
    primo = date.today() - timedelta(days=giorni - 1)
    per = {r["giorno"]: r for r in righe("select giorno, count(*) clic, count(distinct impronta) unici from link_clic "
                                         "where link_id=? and giorno>=? group by giorno", (lid, primo.isoformat()))}
    serie = []
    for i in range(giorni):
        g_ = (primo + timedelta(days=i)).isoformat()
        serie.append(dict(giorno=g_, clic=(per.get(g_) or {}).get("clic", 0), unici=(per.get(g_) or {}).get("unici", 0)))
    disp = {r["dispositivo"]: r["n"] for r in righe("select dispositivo, count(*) n from link_clic where link_id=? group by dispositivo", (lid,))}
    ultimi = righe("select k.quando, k.dispositivo, k.contatto_id, c.nome, c.cognome, c.email from link_clic k "
                   "left join contatti c on c.id=k.contatto_id where k.link_id=? order by k.id desc limit 50", (lid,))
    for u in ultimi:
        u["contatto"] = _nome_contatto(dict(u, id=u["contatto_id"])) if u["contatto_id"] else ""
        for k in ("nome", "cognome", "email"):
            u.pop(k)
    return dict(clic=tot["clic"], unici=tot["unici"], persone=tot["persone"], giorni=serie,
                dispositivi=[dict(id=k, nome=n, clic=disp.get(k, 0)) for k, n in DISPOSITIVI.items()], ultimi=ultimi)


@bp.route("/api/link/<int:lid>")
@solo_team
def api_uno(lid):
    l = _link(lid)
    if not l:
        return errore("Questo link non c'è più: torna all'elenco.", 404)
    _con_numeri([l])
    return jsonify(link=l, analisi=_analisi(l), cartelle=righe("select id, nome from link_cartelle order by nome collate nocase"),
                   segnaposto="{{link." + l["codice"] + "}}")


def _cella(v):
    """Per il foglio di calcolo: un testo che comincia con = + - @ non deve diventare una formula."""
    v = "" if v is None else str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


@bp.route("/api/link/<int:lid>/clic.csv")
@solo_team
def api_csv(lid):
    l = _link(lid)
    if not l:
        return errore("Questo link non c'è più: torna all'elenco.", 404)
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";")
    w.writerow(["Data e ora", "Contatto", "Mail", "Dispositivo"])
    for r in righe("select k.quando, k.dispositivo, k.contatto_id, c.nome, c.cognome, c.email from link_clic k "
                   "left join contatti c on c.id=k.contatto_id where k.link_id=? order by k.id desc", (lid,)):
        w.writerow([r["quando"].replace("T", " "), _cella(_nome_contatto(dict(r, id=r["contatto_id"])) if r["contatto_id"] else ""),
                    _cella(r["email"] or ""), DISPOSITIVI.get(r["dispositivo"], r["dispositivo"])])
    return Response("﻿" + buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="clic-{l["codice"]}.csv"'})


@bp.route("/api/link/contatti")
@solo_team
def api_contatti():
    """Ricerca veloce di un contatto, per preparare il suo link personale."""
    parole = testo(request.args, "q", 60).split()[:4]
    if not parole:
        return jsonify(contatti=[])
    dove, par = [], []
    for p in parole:
        p = "%" + p.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        dove.append("(nome like ? escape '\\' or cognome like ? escape '\\' or email like ? escape '\\')")
        par += [p, p, p]
    cc = righe(f"select id, nome, cognome, email from contatti where {' and '.join(dove)} order by cognome, nome limit 8", par)
    return jsonify(contatti=[dict(id=c["id"], nome=_nome_contatto(c), email=c["email"] or "") for c in cc])


@bp.route("/api/link/<int:lid>/personale/<int:cid>")
@solo_team
def api_personale(lid, cid):
    if not _link(lid):
        return errore("Questo link non c'è più: torna all'elenco.", 404)
    c = una("select id, nome, cognome, email from contatti where id=?", (cid,))
    if not c:
        return errore("Questo contatto non c'è più.", 404)
    return jsonify(indirizzo=personale(lid, cid), contatto=_nome_contatto(c))


# ---------------------------------------------------------------- codici QR

def _matrice(contenuto):
    from reportlab.graphics.barcode import qrencoder
    q = qrencoder.QRCode(None, qrencoder.QRErrorCorrectLevel.M)
    q.addData(contenuto)
    q.make()
    n = q.getModuleCount()
    return [[q.isDark(r, c) for c in range(n)] for r in range(n)]


def _png(contenuto, lato=1600):
    """PNG in bianco e nero, grande abbastanza per la stampa (a 300 punti per pollice sono circa 13 cm)."""
    from PIL import Image, ImageDraw
    m = _matrice(contenuto)
    bordo = 4
    passo = max(4, lato // (len(m) + 2 * bordo))
    im = Image.new("1", (passo * (len(m) + 2 * bordo),) * 2, 1)
    d = ImageDraw.Draw(im)
    for r, riga in enumerate(m):
        for c, scuro in enumerate(riga):
            if scuro:
                x, y = (c + bordo) * passo, (r + bordo) * passo
                d.rectangle((x, y, x + passo - 1, y + passo - 1), fill=0)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True, dpi=(300, 300))
    return buf.getvalue()


def _risposta_png(contenuto, nome_file):
    try:
        lato = 420 if request.args.get("piccolo") else 1600
        dati = _png(contenuto, lato)
    except ImportError:
        return errore("Su questo server non si possono creare immagini: chiedi a chi lo gestisce di installare Pillow.", 501)
    except Exception:
        return errore("Non riesco a fare il codice QR: il contenuto è troppo lungo. Accorcialo.", 400)
    r = Response(dati, mimetype="image/png")
    if request.args.get("scarica"):
        r.headers["Content-Disposition"] = f'attachment; filename="{nome_file}.png"'
    return r


@bp.route("/api/link/<int:lid>/qr.png")
@solo_team
def api_qr_link(lid):
    l = _link(lid)
    if not l:
        return errore("Questo link non c'è più: torna all'elenco.", 404)
    return _risposta_png(_pubblico(l), "qr-" + l["codice"])


def _leggi_qr(j):
    nome = testo(j, "nome", 120)
    contenuto = str(j.get("contenuto") or "").replace("\r\n", "\n").strip()
    if len(nome) < 2:
        return None, "Dai un nome al codice QR: serve a ritrovarlo."
    if not contenuto:
        return None, "Scrivi che cosa deve contenere il codice QR: un indirizzo oppure un testo."
    if len(contenuto) > QR_MAX:
        return None, f"Il contenuto è troppo lungo per un codice QR che si legga bene: al massimo {QR_MAX} caratteri."
    try:
        _matrice(contenuto)
    except Exception:
        return None, "Con questo contenuto non riesco a fare il codice QR: accorcialo."
    return dict(nome=nome, contenuto=contenuto, cartella_id=_cartella(j.get("cartella_id"))), None


@bp.route("/api/link/qr", methods=["POST"])
@solo_team
def api_qr_crea():
    v, err = _leggi_qr(request.get_json(silent=True) or {})
    if err:
        return errore(err)
    cur = db().execute("insert into link_qr(nome, contenuto, cartella_id, creato) values(?,?,?,?)", (v["nome"], v["contenuto"], v["cartella_id"], ora()))
    db().commit()
    return jsonify(ok=True, id=cur.lastrowid, **_tutto())


@bp.route("/api/link/qr/<int:qid>", methods=["POST"])
@solo_team
def api_qr_modifica(qid):
    if not una("select 1 from link_qr where id=?", (qid,)):
        return errore("Questo codice QR non c'è più: aggiorna la pagina.", 404)
    v, err = _leggi_qr(request.get_json(silent=True) or {})
    if err:
        return errore(err)
    db().execute("update link_qr set nome=?, contenuto=?, cartella_id=? where id=?", (v["nome"], v["contenuto"], v["cartella_id"], qid))
    db().commit()
    return jsonify(ok=True, id=qid, **_tutto())


@bp.route("/api/link/qr/<int:qid>", methods=["DELETE"])
@solo_team
def api_qr_elimina(qid):
    if not db().execute("delete from link_qr where id=?", (qid,)).rowcount:
        return errore("Questo codice QR non c'è più: aggiorna la pagina.", 404)
    db().commit()
    return jsonify(ok=True, **_tutto())


@bp.route("/api/link/qr/<int:qid>/png")
@solo_team
def api_qr_png(qid):
    q = una("select * from link_qr where id=?", (qid,))
    if not q:
        return errore("Questo codice QR non c'è più: aggiorna la pagina.", 404)
    return _risposta_png(q["contenuto"], f"qr-{qid}")


# ---------------------------------------------------------------- cartelle

@bp.route("/api/link/cartelle", methods=["POST"])
@solo_team
def api_cartella_crea():
    nome = testo(request.get_json(silent=True) or {}, "nome", 60)
    if len(nome) < 2:
        return errore("Scrivi il nome della cartella.")
    if una("select 1 from link_cartelle where lower(nome)=lower(?)", (nome,)):
        return errore("Una cartella con questo nome c'è già.", 409)
    cur = db().execute("insert into link_cartelle(nome, creata) values(?,?)", (nome, ora()))
    db().commit()
    return jsonify(ok=True, id=cur.lastrowid, **_tutto())


@bp.route("/api/link/cartelle/<int:cid>", methods=["POST"])
@solo_team
def api_cartella_rinomina(cid):
    nome = testo(request.get_json(silent=True) or {}, "nome", 60)
    if len(nome) < 2:
        return errore("Scrivi il nome della cartella.")
    if una("select 1 from link_cartelle where lower(nome)=lower(?) and id<>?", (nome, cid)):
        return errore("Una cartella con questo nome c'è già.", 409)
    if not db().execute("update link_cartelle set nome=? where id=?", (nome, cid)).rowcount:
        return errore("Questa cartella non c'è più: aggiorna la pagina.", 404)
    db().commit()
    return jsonify(ok=True, **_tutto())


@bp.route("/api/link/cartelle/<int:cid>", methods=["DELETE"])
@solo_team
def api_cartella_elimina(cid):
    """Toglie la cartella; link e QR che conteneva restano, senza cartella."""
    d = db()
    if not d.execute("delete from link_cartelle where id=?", (cid,)).rowcount:
        return errore("Questa cartella non c'è più: aggiorna la pagina.", 404)
    d.execute("update link_link set cartella_id=null where cartella_id=?", (cid,))
    d.execute("update link_qr set cartella_id=null where cartella_id=?", (cid,))
    d.commit()
    return jsonify(ok=True, **_tutto())


# ---------------------------------------------------------------- cruscotto

@riquadro
def _riquadri():
    if not una("select 1 from link_link limit 1"):
        return []
    da = (date.today() - timedelta(days=6)).isoformat()
    n = una("select count(*) clic, count(distinct impronta) unici from link_clic where giorno>=?", (da,))
    return [dict(titolo="Clic sui link", valore=n["clic"], nota=f"negli ultimi 7 giorni · {n['unici']} " + ("persona" if n["unici"] == 1 else "persone"),
                 vista="link", tono="bene" if n["clic"] else "")]
