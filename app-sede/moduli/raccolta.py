"""Moduli online: il team costruisce un modulo con la sua pagina pubblica (/m/<indirizzo>), chi lo compila entra nei contatti.

Regole di questo file:
- la parte di gestione è solo del team; la pagina pubblica non chiede accesso, non ha script e si regge su un POST normale;
- la pagina pubblica si protegge da sola: campo trappola, limite per indirizzo IP, gettone firmato con l'ora (niente invii
  istantanei, niente doppioni), lunghezze massime, indirizzi non indovinabili e stessa risposta per «non esiste» e «in bozza»;
- un contatto che c'è già non viene mai sovrascritto: si riempiono solo i campi vuoti; quello che la persona ha scritto
  resta comunque nella risposta;
- nessun testo scritto dal team o dal pubblico diventa HTML tale e quale: la mini-formattazione passa da _formatta().
"""
import csv
import hashlib
import hmac
import io
import json
import re
import secrets
import sqlite3
import time
import unicodedata
from datetime import date, datetime, timedelta
from urllib.parse import urlsplit

from flask import Blueprint, Response, g, jsonify, redirect, render_template_string, request
from markupsafe import Markup, escape

import nucleo
from nucleo import app, db, errore, evento, innesco, oggi, ora, registro, righe, riquadro, schema, solo_team, testo, una

bp = Blueprint("raccolta", __name__)

schema("""
create table if not exists raccolta_moduli(id integer primary key, slug text unique not null, titolo text not null,
  stato text not null default 'bozza', config text not null, creato text not null, aggiornato text not null, creato_da text);
create table if not exists raccolta_risposte(id integer primary key, modulo_id int not null references raccolta_moduli(id) on delete cascade,
  contatto_id int, quando text not null, dati text not null, newsletter int not null default 0, nuovo int not null default 0,
  consenso text);
create index if not exists raccolta_risposte_modulo on raccolta_risposte(modulo_id, id);
create table if not exists raccolta_gettoni(nonce text primary key, scade int not null);
""")

innesco("modulo_compilato", "Un modulo online è stato compilato", ["modulo", "modulo_id"])

# Campi che finiscono nella scheda del contatto: tipo -> (etichetta proposta, lunghezza massima, type HTML, autocomplete)
CONTATTO = {"nome": ("Nome", 60, "text", "given-name"), "cognome": ("Cognome", 60, "text", "family-name"),
            "email": ("Mail", 120, "email", "email"), "telefono": ("Telefono", 30, "tel", "tel"),
            "uo": ("Unità operativa o servizio", 80, "text", "off"), "profilo": ("Profilo professionale", 80, "text", "off"),
            "matricola": ("Matricola", 30, "text", "off")}
# Domande libere: restano nella risposta.
DOMANDE = {"testo": "Risposta breve", "lungo": "Risposta lunga", "scelta": "Una scelta sola", "multipla": "Più scelte",
           "sino": "Sì o no", "data": "Data", "numero": "Numero"}
COLORI = {"verde": "Colore principale", "oro": "Colore d'accento", "blu": "Blu", "rosso": "Rosso"}
DOPO = {"grazie": "Mostra un messaggio di ringraziamento", "link": "Porta a un'altra pagina (link https)",
        "invito": "Invita a registrarsi sulla piattaforma"}
EMAIL = re.compile(r"[^@\s<>,;\"']+@[^@\s<>,;\"']+\.[A-Za-z]{2,}")
DATA = re.compile(r"\d{4}-\d{2}-\d{2}")
CONSENSO_PROPOSTO = ("Ho letto l'informativa sul trattamento dei dati personali e acconsento a che {sede} usi i dati "
                     "che ho scritto qui per rispondermi e per le finalità indicate in questa pagina.")
NEWSLETTER_PROPOSTO = "Voglio ricevere via mail notizie e aggiornamenti da {sede}. Posso cambiare idea quando voglio."
GRAZIE_PROPOSTO = "Abbiamo ricevuto la tua risposta. Grazie per il tempo che ci hai dedicato."

MIN_SECONDI = 3              # un invio più veloce di così non è di una persona
MAX_SECONDI = 12 * 3600      # una pagina aperta da più tempo va ricaricata
LIMITE = (60, 600)           # invii per indirizzo IP in dieci minuti (in ospedale molti escono dallo stesso indirizzo)
MAX_CORPO = 80_000           # byte di un invio
INVII = {}


def _adesso():
    return time.time()


def _json():
    j = request.get_json(silent=True)
    return j if isinstance(j, dict) else {}


# ---------------------------------------------------------------- testo sicuro

def _in_linea(t):
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", str(escape(t)))


def _formatta(t):
    """Mini-formattazione: paragrafi, elenchi con «- » e **grassetto**. Tutto il resto viene mostrato com'è scritto."""
    out, par, voci = [], [], []

    def chiudi():
        if par:
            out.append("<p>" + "<br>".join(par) + "</p>")
        if voci:
            out.append("<ul>" + "".join(f"<li>{v}</li>" for v in voci) + "</ul>")
        par.clear()
        voci.clear()
    for riga in str(t or "").replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        r = riga.strip()
        if r.startswith("- ") and r[2:].strip():
            if par:
                chiudi()
            voci.append(_in_linea(r[2:].strip()))
        elif not r:
            chiudi()
        else:
            if voci:
                chiudi()
            par.append(_in_linea(r))
    chiudi()
    return Markup("".join(out))


def _righe(t):
    """Come _formatta ma senza blocchi: va bene dentro un'etichetta (grassetto e a capo)."""
    return Markup("<br>".join(_in_linea(r.strip()) for r in str(t or "").replace("\r", "").split("\n") if r.strip()))


def _lungo(j, campo, n):
    """Testo su più righe: toglie i caratteri di controllo, tiene gli a capo."""
    t = str((j or {}).get(campo) or "").replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", t).strip()[:n]


def _https(v):
    v = str(v or "").strip()
    if len(v) > 500 or re.search(r"[\s<>\"'\\\x00-\x1f]", v):
        return ""
    try:
        u = urlsplit(v)
    except ValueError:
        return ""
    return v if u.scheme == "https" and "." in (u.hostname or "") and "@" not in u.netloc else ""


def _data_valida(v):
    if not DATA.fullmatch(v or ""):
        return False
    try:
        date.fromisoformat(v)
        return True
    except ValueError:
        return False


# ---------------------------------------------------------------- definizione del modulo

def _nuovo_slug(titolo):
    base = unicodedata.normalize("NFKD", titolo).encode("ascii", "ignore").decode().lower()
    base = re.sub(r"[^a-z0-9]+", "-", base).strip("-")[:36].strip("-")
    coda = "".join(secrets.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(8))  # la parte che non si indovina
    return (base + "-" if base else "") + coda


def _vuoto():
    sede = nucleo.imp("nome_sede")
    return dict(titolo="", intro="", colore="verde", bottone="Invia",
                campi=[dict(id="nome", tipo="nome", etichetta="Nome", obbligatorio=True, aiuto="", opzioni=[]),
                       dict(id="cognome", tipo="cognome", etichetta="Cognome", obbligatorio=True, aiuto="", opzioni=[]),
                       dict(id="email", tipo="email", etichetta="Mail", obbligatorio=True, aiuto="", opzioni=[])],
                consenso_testo=CONSENSO_PROPOSTO.format(sede=sede), newsletter=False,
                newsletter_testo=NEWSLETTER_PROPOSTO.format(sede=sede), newsletter_etichetta="Newsletter",
                dopo="grazie", grazie=GRAZIE_PROPOSTO, link="", livello_id=None, apre="", chiude="", massimo=0,
                indicizzabile=False, etichette=[])


def _pulisci(j):
    """Ripulisce un modulo arrivato dal browser. -> (dict, None) oppure (None, frase d'errore)."""
    j = j if isinstance(j, dict) else {}
    m = dict(titolo=testo(j, "titolo", 120), intro=_lungo(j, "intro", 3000),
             colore=j.get("colore") if j.get("colore") in COLORI else "verde", bottone=testo(j, "bottone", 40) or "Invia")
    if len(m["titolo"]) < 3:
        return None, "Dai un titolo al modulo (almeno 3 lettere): è la prima cosa che le persone leggono."
    campi, visti = [], set()
    grezzi = j.get("campi") if isinstance(j.get("campi"), list) else []
    if len(grezzi) > 40:
        return None, "Troppi campi: al massimo 40. Un modulo corto viene compilato più volentieri."
    for n, c in enumerate(grezzi, 1):
        c = c if isinstance(c, dict) else {}
        tipo = str(c.get("tipo") or "")
        if tipo in CONTATTO:
            if tipo in visti:
                return None, f"Il campo «{CONTATTO[tipo][0]}» c'è due volte: tienine uno solo."
            cid, et = tipo, testo(c, "etichetta", 120) or CONTATTO[tipo][0]
        elif tipo in DOMANDE:
            cid = str(c.get("id") or "")
            if not re.fullmatch(r"d[0-9a-f]{6}", cid) or cid in visti:
                cid = "d" + secrets.token_hex(3)
            et = testo(c, "etichetta", 200)
            if not et:
                return None, f"La domanda numero {n} non ha il testo: scrivilo o toglila."
        else:
            return None, f"Il campo numero {n} è di un tipo che non conosco."
        visti.add(cid)
        opzioni = []
        if tipo in ("scelta", "multipla"):
            for o in (c.get("opzioni") if isinstance(c.get("opzioni"), list) else [])[:30]:
                o = " ".join(str(o or "").split())[:120]
                if o and o not in opzioni:
                    opzioni.append(o)
            if len(opzioni) < 2:
                return None, f"«{et}»: servono almeno due risposte possibili, una per riga."
        campi.append(dict(id=cid, tipo=tipo, etichetta=et, obbligatorio=bool(c.get("obbligatorio")) or tipo == "email",
                          aiuto=testo(c, "aiuto", 200), opzioni=opzioni))
    if "email" not in visti:  # senza la mail non si può ritrovare il contatto
        campi.append(dict(id="email", tipo="email", etichetta="Mail", obbligatorio=True, aiuto="", opzioni=[]))
    m["campi"] = campi
    m["consenso_testo"] = _lungo(j, "consenso_testo", 1500)
    if len(m["consenso_testo"]) < 10:
        return None, "Scrivi il testo del consenso sul trattamento dei dati: senza, il modulo non può raccogliere niente."
    m["newsletter"] = bool(j.get("newsletter"))
    m["newsletter_testo"] = _lungo(j, "newsletter_testo", 500) or NEWSLETTER_PROPOSTO.format(sede=nucleo.imp("nome_sede"))
    m["newsletter_etichetta"] = testo(j, "newsletter_etichetta", 40) or "Newsletter"
    m["dopo"] = j.get("dopo") if j.get("dopo") in DOPO else "grazie"
    m["grazie"] = _lungo(j, "grazie", 1500) or GRAZIE_PROPOSTO
    m["link"] = _https(j.get("link"))
    if m["dopo"] == "link" and not m["link"]:
        return None, "Il link a cui portare le persone dopo l'invio deve cominciare con https:// ed essere un indirizzo completo."
    m["livello_id"] = None
    if m["dopo"] == "invito":
        liv = str(j.get("livello_id") or "").isdigit() and una("select id from livelli where id=?", (int(j["livello_id"]),))
        if not liv:
            return None, "Scegli a quale livello invitare chi compila il modulo."
        m["livello_id"] = liv["id"]
    for k in ("apre", "chiude"):
        m[k] = testo(j, k, 10)
        if m[k] and not _data_valida(m[k]):
            return None, "Le date di apertura e chiusura vanno scelte dal calendario."
    if m["apre"] and m["chiude"] and m["chiude"] < m["apre"]:
        return None, "La chiusura viene prima dell'apertura: controlla le due date."
    try:
        m["massimo"] = int(j.get("massimo") or 0)
    except (TypeError, ValueError):
        return None, "Il numero massimo di risposte deve essere un numero (lascia vuoto per non mettere limiti)."
    if not 0 <= m["massimo"] <= 100000:
        return None, "Il numero massimo di risposte deve stare fra 1 e 100.000 (lascia vuoto per non mettere limiti)."
    m["indicizzabile"] = bool(j.get("indicizzabile"))
    m["etichette"] = []
    for e in (j.get("etichette") if isinstance(j.get("etichette"), list) else [])[:10]:
        e = " ".join(str(e or "").split())[:40]
        if e and e not in m["etichette"]:
            m["etichette"].append(e)
    return m, None


def _leggi(riga):
    """Riga della tabella -> modulo completo (config + colonne)."""
    if not riga:
        return None
    try:
        c = json.loads(riga["config"])
    except ValueError:
        c = {}
    m = {**_vuoto(), **(c if isinstance(c, dict) else {})}
    m.update(id=riga["id"], slug=riga["slug"], titolo=riga["titolo"], stato=riga["stato"], creato=riga["creato"], aggiornato=riga["aggiornato"])
    return m


def _modulo(mid):
    return _leggi(una("select * from raccolta_moduli where id=?", (mid,)))


def _risposte_n(mid):
    return una("select count(*) n from raccolta_risposte where modulo_id=?", (mid,))["n"]


def _apertura(m, n=None):
    """'' se si può compilare, altrimenti 'presto', 'chiuso' o 'pieno'."""
    if m["apre"] and oggi() < m["apre"]:
        return "presto"
    if m["chiude"] and oggi() > m["chiude"]:
        return "chiuso"
    if m["massimo"] and (_risposte_n(m["id"]) if n is None else n) >= m["massimo"]:
        return "pieno"
    return ""


def _indirizzo(m):
    return f"{nucleo.indirizzo_base()}/m/{m['slug']}"


def _fuori(m, n=None):
    n = _risposte_n(m["id"]) if n is None else n
    liv = m.get("livello_id") and una("select nome from livelli where id=?", (m["livello_id"],))
    return {**m, "risposte": n, "apertura": _apertura(m, n), "indirizzo": _indirizzo(m), "livello_nome": (liv or {}).get("nome", ""),
            "consenso_da_verificare": m["consenso_testo"].strip() == CONSENSO_PROPOSTO.format(sede=nucleo.imp("nome_sede"))}


def _riferimenti():
    return dict(tipi_contatto=[[k, v[0]] for k, v in CONTATTO.items()], tipi_domanda=list(DOMANDE.items()), colori=list(COLORI.items()),
                dopo=list(DOPO.items()), livelli=righe("select id, nome, aperto from livelli order by ordine, id"),
                etichette=[r["nome"] for r in righe("select nome from etichette order by nome collate nocase")],
                vuoto=_vuoto(), sede=nucleo.imp("nome_sede"), iscrizioni_aperte=nucleo.imp("iscrizioni_aperte") == "1")


# ---------------------------------------------------------------- gestione (solo team)

@bp.route("/api/raccolta")
@solo_team
def api_elenco():
    conti = {r["modulo_id"]: r for r in righe("select modulo_id, count(*) n, max(quando) ultima from raccolta_risposte group by modulo_id")}
    out = []
    for r in righe("select * from raccolta_moduli order by stato desc, aggiornato desc, id desc"):
        m = _leggi(r)
        c = conti.get(m["id"], {})
        out.append(dict(id=m["id"], titolo=m["titolo"], stato=m["stato"], slug=m["slug"], colore=m["colore"], risposte=c.get("n", 0),
                        ultima=c.get("ultima"), apertura=_apertura(m, c.get("n", 0)), indirizzo=_indirizzo(m), aggiornato=m["aggiornato"],
                        chiude=m["chiude"], massimo=m["massimo"]))
    return jsonify(moduli=out, **_riferimenti())


@bp.route("/api/raccolta", methods=["POST"])
@solo_team
def api_crea():
    m, err = _pulisci(_json())
    if err:
        return errore(err)
    titolo = m.pop("titolo")
    cur = db().execute("insert into raccolta_moduli(slug, titolo, stato, config, creato, aggiornato, creato_da) values(?,?,?,?,?,?,?)",
                       (_nuovo_slug(titolo), titolo, "bozza", json.dumps(m, ensure_ascii=False), ora(), ora(), g.utente["nome"]))
    db().commit()
    return jsonify(ok=True, modulo=_fuori(_modulo(cur.lastrowid)))


@bp.route("/api/raccolta/<int:mid>")
@solo_team
def api_uno(mid):
    m = _modulo(mid)
    return jsonify(modulo=_fuori(m), **_riferimenti()) if m else errore("Questo modulo non c'è più: forse è stato eliminato.", 404)


@bp.route("/api/raccolta/<int:mid>", methods=["POST"])
@solo_team
def api_salva(mid):
    if not _modulo(mid):
        return errore("Questo modulo non c'è più: forse è stato eliminato.", 404)
    m, err = _pulisci(_json())
    if err:
        return errore(err)
    titolo = m.pop("titolo")
    db().execute("update raccolta_moduli set titolo=?, config=?, aggiornato=? where id=?", (titolo, json.dumps(m, ensure_ascii=False), ora(), mid))
    db().commit()
    return jsonify(ok=True, modulo=_fuori(_modulo(mid)))


@bp.route("/api/raccolta/<int:mid>/stato", methods=["POST"])
@solo_team
def api_stato(mid):
    m, stato = _modulo(mid), _json().get("stato")
    if not m:
        return errore("Questo modulo non c'è più.", 404)
    if stato not in ("bozza", "pubblicato"):
        return errore("Un modulo può essere in bozza oppure pubblicato.")
    if stato == "pubblicato" and m["dopo"] == "invito":
        liv = una("select aperto from livelli where id=?", (m["livello_id"] or 0,))
        if not liv or not liv["aperto"]:
            return errore("Il livello a cui invitare non c'è più o ha il link d'invito chiuso: scegline un altro prima di pubblicare.")
    db().execute("update raccolta_moduli set stato=?, aggiornato=? where id=?", (stato, ora(), mid))
    db().commit()
    registro("modulo online " + ("pubblicato" if stato == "pubblicato" else "riportato in bozza"), m["titolo"])
    return jsonify(ok=True, modulo=_fuori(_modulo(mid)))


@bp.route("/api/raccolta/<int:mid>/duplica", methods=["POST"])
@solo_team
def api_duplica(mid):
    r = una("select * from raccolta_moduli where id=?", (mid,))
    if not r:
        return errore("Questo modulo non c'è più.", 404)
    titolo = (r["titolo"][:112] + " (copia)")
    cur = db().execute("insert into raccolta_moduli(slug, titolo, stato, config, creato, aggiornato, creato_da) values(?,?,?,?,?,?,?)",
                       (_nuovo_slug(titolo), titolo, "bozza", r["config"], ora(), ora(), g.utente["nome"]))
    db().commit()
    return jsonify(ok=True, id=cur.lastrowid)


@bp.route("/api/raccolta/<int:mid>", methods=["DELETE"])
@solo_team
def api_elimina(mid):
    m = _modulo(mid)
    if not m:
        return errore("Questo modulo non c'è più.", 404)
    n = _risposte_n(mid)
    db().execute("delete from raccolta_risposte where modulo_id=?", (mid,))
    db().execute("delete from raccolta_moduli where id=?", (mid,))
    db().commit()
    registro("eliminato modulo online", f"{m['titolo']} ({n} risposte)")
    return jsonify(ok=True)


@bp.route("/api/raccolta/anteprima", methods=["POST"])
@solo_team
def api_anteprima():
    """La pagina pubblica com'è adesso nell'editor, senza salvare: il modulo non si può inviare."""
    j = _json()
    m, err = _pulisci({**j, "titolo": testo(j, "titolo", 120) if len(testo(j, "titolo", 120)) >= 3 else "Titolo del modulo",
                       "consenso_testo": _lungo(j, "consenso_testo", 1500) if len(_lungo(j, "consenso_testo", 1500)) >= 10 else "(testo del consenso da scrivere)",
                       "dopo": "grazie"})
    if err:
        return errore(err)
    m.update(id=0, slug="anteprima", stato="bozza")
    return jsonify(html=_html(m, "modulo", anteprima=True))


def _qr_svg(contenuto):
    """QR come SVG, disegnato qui: nessun servizio esterno."""
    from reportlab.graphics.barcode.qrencoder import QRCode, QRErrorCorrectLevel
    q = QRCode(None, QRErrorCorrectLevel.M)
    q.addData(contenuto)
    q.make()
    n, bordo = q.getModuleCount(), 4
    tratti = "".join(f"M{c + bordo} {r + bordo}h1v1h-1z" for r in range(n) for c in range(n) if q.isDark(r, c))
    lato = n + bordo * 2
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lato} {lato}" shape-rendering="crispEdges" role="img" '
            f'aria-label="Codice QR che porta al modulo"><rect width="{lato}" height="{lato}" fill="#fff"/>'
            f'<path d="{tratti}" fill="#000"/></svg>')


@bp.route("/api/raccolta/<int:mid>/qr.svg")
@solo_team
def api_qr(mid):
    m = _modulo(mid)
    if not m:
        return errore("Questo modulo non c'è più.", 404)
    r = Response(_qr_svg(_indirizzo(m)), mimetype="image/svg+xml")
    if request.args.get("scarica"):
        r.headers["Content-Disposition"] = f'attachment; filename="qr-{m["slug"]}.svg"'
    return r


# ---------------------------------------------------------------- risposte

def _mostra(c, v):
    """Valore di una risposta come testo da leggere."""
    if isinstance(v, list):
        return ", ".join(str(x) for x in v)
    if c["tipo"] == "sino":
        return {"si": "Sì", "no": "No"}.get(v, "")
    return "" if v is None else str(v)


def _risposte(m):
    out = righe("select r.id, r.quando, r.contatto_id, r.dati, r.newsletter, r.nuovo, c.nome, c.cognome, c.id esiste from raccolta_risposte r "
                "left join contatti c on c.id=r.contatto_id where r.modulo_id=? order by r.id desc", (m["id"],))
    for r in out:
        try:
            d = json.loads(r["dati"])
        except ValueError:
            d = {}
        r["dati"] = d if isinstance(d, dict) else {}
        r["valori"] = {c["id"]: _mostra(c, r["dati"].get(c["id"])) for c in m["campi"]}
        r["chi"] = f"{r.pop('cognome') or ''} {r.pop('nome') or ''}".strip() or r["valori"].get("email") or "Senza nome"
        if not r.pop("esiste"):  # il contatto è stato eliminato: la risposta resta, senza collegamento
            r["contatto_id"] = None
    return out


def _grafici(m, risposte):
    out = []
    for c in m["campi"]:
        vv = [r["dati"].get(c["id"]) for r in risposte]
        if c["tipo"] in ("scelta", "multipla", "sino"):
            nomi = [("si", "Sì"), ("no", "No")] if c["tipo"] == "sino" else [(o, o) for o in c["opzioni"]]
            conti = {k: 0 for k, _ in nomi}
            hanno = 0
            for v in vv:
                scelte = v if isinstance(v, list) else [v] if v else []
                hanno += 1 if scelte else 0
                for s in scelte:
                    if s in conti:
                        conti[s] += 1
            out.append(dict(id=c["id"], etichetta=c["etichetta"], tipo=c["tipo"], risposte=hanno,
                            voci=[dict(nome=t, n=conti[k], pct=round(conti[k] * 100 / hanno) if hanno else 0) for k, t in nomi]))
        elif c["tipo"] == "numero":
            nn = []
            for v in vv:
                try:
                    nn.append(float(str(v).replace(",", ".")))
                except (TypeError, ValueError):
                    pass
            if nn:
                f = lambda x: f"{x:.2f}".rstrip("0").rstrip(".").replace(".", ",")
                out.append(dict(id=c["id"], etichetta=c["etichetta"], tipo="numero", risposte=len(nn),
                                media=f(sum(nn) / len(nn)), minimo=f(min(nn)), massimo=f(max(nn)), voci=[]))
    return out


@bp.route("/api/raccolta/<int:mid>/risposte")
@solo_team
def api_risposte(mid):
    m = _modulo(mid)
    if not m:
        return errore("Questo modulo non c'è più: forse è stato eliminato.", 404)
    tutte = _risposte(m)
    grafici = _grafici(m, tutte)
    parole = [p.lower() for p in testo(request.args, "q", 80).split()[:6]]
    viste = [r for r in tutte if all(any(p in t for t in [r["chi"].lower()] + [str(v).lower() for v in r["valori"].values()]) for p in parole)]
    settimana = (datetime.now() - timedelta(days=7)).isoformat(timespec="seconds")
    sede = nucleo.imp("nome_sede")
    return jsonify(modulo=_fuori(m, len(tutte)), totale=len(tutte), trovate=len(viste), nuovi=sum(r["nuovo"] for r in tutte),
                   settimana=sum(1 for r in tutte if r["quando"] >= settimana), newsletter=sum(r["newsletter"] for r in tutte),
                   risposte=[dict(id=r["id"], quando=r["quando"], contatto_id=r["contatto_id"], chi=r["chi"],
                                  valori=r["valori"], newsletter=r["newsletter"], nuovo=r["nuovo"]) for r in viste[:500]],
                   grafici=grafici, colonne=[dict(id=c["id"], etichetta=c["etichetta"]) for c in m["campi"]],
                   testo_pronto=f"{m['titolo']}\nSi compila in un minuto dal telefono:\n{_indirizzo(m)}\n— {sede}")


@bp.route("/api/raccolta/risposte/<int:rid>", methods=["DELETE"])
@solo_team
def api_elimina_risposta(rid):
    r = una("select r.id, m.titolo from raccolta_risposte r join raccolta_moduli m on m.id=r.modulo_id where r.id=?", (rid,))
    if not r:
        return errore("Questa risposta non c'è più.", 404)
    db().execute("delete from raccolta_risposte where id=?", (rid,))
    db().commit()
    registro("eliminata una risposta a un modulo online", r["titolo"])
    return jsonify(ok=True)


def _cella(v):
    """Excel non deve scambiare un testo per una formula."""
    v = " ".join(str(v if v is not None else "").split())
    return "'" + v if v[:1] in ("=", "+", "-", "@") else v


@bp.route("/api/raccolta/<int:mid>/esporta.csv")
@solo_team
def api_esporta(mid):
    m = _modulo(mid)
    if not m:
        return errore("Questo modulo non c'è più.", 404)
    b = io.StringIO()
    w = csv.writer(b, delimiter=";", lineterminator="\r\n")
    w.writerow([_cella(x) for x in ["Quando"] + [c["etichetta"] for c in m["campi"]] + ["Newsletter", "Contatto nuovo"]])
    for r in reversed(_risposte(m)):
        w.writerow([_cella(x) for x in [r["quando"].replace("T", " ")] + [r["valori"][c["id"]] for c in m["campi"]]
                    + ["sì" if r["newsletter"] else "no", "sì" if r["nuovo"] else "no"]])
    registro("esportate le risposte di un modulo online", m["titolo"])
    return Response("﻿" + b.getvalue(), mimetype="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="risposte-{m["slug"]}-{oggi()}.csv"'})


# ---------------------------------------------------------------- pagina pubblica

PAGINA = """<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="{{ 'index, follow' if indicizzabile else 'noindex, nofollow' }}">
<title>{{ titolo }} — {{ sede }}</title>
<link rel="stylesheet" href="/static/app.css">
<style>
body.rp{--c:var(--verde);--c2:var(--verde2);--su:var(--card);--cs:color-mix(in srgb,var(--c) 72%,var(--ink));display:flex;flex-direction:column;min-height:100%;height:auto;font-size:16px;line-height:1.55}
body.t-oro{--c:var(--oro);--c2:var(--oro2);--su:var(--ink);--cs:color-mix(in srgb,var(--oro) 45%,var(--ink))}
body.t-blu{--c:var(--blu);--c2:var(--blu2)}body.t-rosso{--c:var(--rosso);--c2:var(--rosso2)}
.rp-salta{position:absolute;left:-9999px}.rp-salta:focus{left:12px;top:12px;z-index:9;background:var(--card);padding:8px 12px;border-radius:10px}
.rp-in{width:min(640px,100%);margin:0 auto;padding:0 18px}
.rp-cima{position:relative;overflow:hidden;padding:40px 0 96px;
  background:radial-gradient(70% 90% at 100% 0%,color-mix(in srgb,var(--c) 26%,transparent),transparent 70%),radial-gradient(60% 80% at 0% 100%,color-mix(in srgb,var(--oro) 16%,transparent),transparent 70%),linear-gradient(180deg,var(--c2),var(--bg))}
.rp-cima::before{content:"";position:absolute;right:-70px;top:-90px;width:270px;height:270px;border-radius:50%;border:34px solid color-mix(in srgb,var(--c) 11%,transparent)}
.rp-cima::after{content:"";position:absolute;left:-46px;bottom:26px;width:120px;height:120px;border-radius:50%;background:color-mix(in srgb,var(--c) 8%,transparent)}
.rp-cima .rp-in{position:relative;z-index:1}
.rp-sede{display:inline-flex;gap:9px;align-items:center;margin:0 0 22px;padding:5px 14px 5px 5px;border-radius:999px;background:color-mix(in srgb,var(--card) 78%,transparent);font-weight:600;font-size:14px;color:var(--ink);box-shadow:0 1px 2px color-mix(in srgb,var(--ink) 8%,transparent)}
.rp-sede i{width:28px;height:28px;border-radius:50%;display:grid;place-items:center;background:var(--c);color:var(--su);font-style:normal;font-weight:800;font-size:14px}
.rp h1{font-size:clamp(29px,7.4vw,42px);line-height:1.1;letter-spacing:-.03em;font-weight:800;margin:0;overflow-wrap:anywhere;text-wrap:balance}
.rp-intro{margin-top:14px;font-size:17px;color:color-mix(in srgb,var(--ink) 82%,var(--c));max-width:56ch;overflow-wrap:anywhere}
.rp-intro p{margin:0 0 10px}.rp-intro ul{margin:0 0 10px;padding-left:22px}.rp-intro li{margin:3px 0}.rp-intro li::marker{color:var(--c)}.rp-intro>:last-child{margin-bottom:0}
main.rp-in{padding-top:0;padding-bottom:20px;margin-top:-68px;position:relative;z-index:2;max-width:none;flex:1}
.rp-card{background:var(--card);border:1px solid var(--bordo);border-radius:24px;padding:26px 24px 24px;box-shadow:0 2px 4px color-mix(in srgb,var(--ink) 4%,transparent),0 22px 48px color-mix(in srgb,var(--c) 13%,transparent)}
.rp-nota{font-size:13.5px;color:var(--mut);margin:0 0 18px}
.rp-c{margin:0 0 20px;padding:0;border:0;min-width:0}
.rp-c>label,.rp-c>legend{display:block;font-weight:650;font-size:15.5px;margin:0 0 6px;padding:0;color:var(--ink);overflow-wrap:anywhere}
.rp-ob{color:var(--rosso)}.rp-vis{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.rp-aiuto{margin:-2px 0 8px;font-size:14px;color:var(--mut)}
.rp-c input[type=text],.rp-c input[type=email],.rp-c input[type=tel],.rp-c input[type=date],.rp-c textarea{display:block;width:100%;font-size:16px;padding:13px 14px;border-radius:13px;border:1.5px solid var(--bordo);background:var(--card);transition:border-color .15s,box-shadow .15s}
.rp-c textarea{min-height:120px}
.rp-c input:hover,.rp-c textarea:hover{border-color:color-mix(in srgb,var(--c) 45%,var(--bordo))}
.rp-c input:focus-visible,.rp-c textarea:focus-visible{outline:0;border-color:var(--c);box-shadow:0 0 0 4px color-mix(in srgb,var(--c) 22%,transparent)}
.rp-c.ko input[type=text],.rp-c.ko input[type=email],.rp-c.ko input[type=tel],.rp-c.ko input[type=date],.rp-c.ko textarea{border-color:var(--rosso)}
.rp-err{margin:7px 0 0;color:var(--rosso);font-size:14px;font-weight:600}
.rp-opz{display:grid;gap:8px}
.rp-o{display:flex;gap:12px;align-items:flex-start;padding:12px 14px;border:1.5px solid var(--bordo);border-radius:13px;cursor:pointer;transition:border-color .15s,background .15s;font-size:16px}
.rp-o:hover{border-color:color-mix(in srgb,var(--c) 45%,var(--bordo))}
.rp-o:has(input:checked){border-color:var(--c);background:var(--c2)}
.rp-o:has(input:focus-visible){box-shadow:0 0 0 4px color-mix(in srgb,var(--c) 22%,transparent)}
.rp-o input{flex:none;width:20px;height:20px;margin:2px 0 0;accent-color:var(--cs)}.rp-o input:focus-visible{outline:0}
.rp-o span{min-width:0;overflow-wrap:anywhere}
.rp-cons{margin:26px 0 0;padding:20px 0 0;border-top:1px solid var(--bordo);display:grid;gap:10px}
.rp-cons .rp-o{font-size:14.5px;line-height:1.5;border-style:dashed;background:var(--bg)}
.rp-cons .rp-o:has(input:checked){border-style:solid}
.rp-cons p{margin:0}.rp-cons p+p{margin-top:6px}
.rp-invia{display:flex;width:100%;justify-content:center;align-items:center;gap:8px;margin-top:22px;padding:16px 20px;border:0;border-radius:15px;background:var(--c);color:var(--su);font:inherit;font-size:17px;font-weight:700;cursor:pointer;box-shadow:0 10px 22px color-mix(in srgb,var(--c) 30%,transparent);transition:transform .12s,box-shadow .12s}
.rp-invia:hover{transform:translateY(-1px);box-shadow:0 14px 28px color-mix(in srgb,var(--c) 36%,transparent)}
.rp-invia:focus-visible{outline:3px solid var(--ink);outline-offset:3px}.rp-invia:disabled{opacity:.75;cursor:default;transform:none}
.rp-trappola{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.rp-errori{margin:0 0 20px;padding:14px 16px;border-radius:14px;background:var(--rosso2);color:var(--rosso)}
.rp-errori b{display:block}.rp-errori ul{margin:6px 0 0;padding-left:20px}.rp-errori a{color:inherit;font-weight:600}
.rp-esito{text-align:center;padding:40px 24px 34px}
.rp-esito .rp-segno{width:68px;height:68px;border-radius:50%;display:grid;place-items:center;margin:0 auto 18px;background:var(--c2);color:var(--cs)}
.rp-esito h2{font-size:25px;letter-spacing:-.02em;margin-bottom:8px}.rp-esito .rp-testo{color:var(--mut);font-size:16.5px;max-width:46ch;margin:0 auto;overflow-wrap:anywhere}
.rp-esito .rp-testo p{margin:0 0 8px}.rp-esito .rp-testo ul{text-align:left;display:inline-block;margin:0;padding-left:20px}
.rp-esito .rp-invia{width:auto;display:inline-flex;text-decoration:none;margin-top:24px;padding:14px 26px}
.rp-piede{text-align:center;color:var(--mut);font-size:13px;padding:6px 18px 28px}
@media(max-width:480px){.rp-cima{padding:28px 0 88px}.rp-card{padding:22px 18px 20px;border-radius:20px}.rp-in{padding:0 14px}}
@media(prefers-reduced-motion:reduce){.rp *{transition:none!important}}
</style>
<link rel="stylesheet" href="/tema.css">
</head>
<body class="rp t-{{ colore }}">
{% if stato == 'modulo' %}<a class="rp-salta" href="#modulo">Vai al modulo</a>{% endif %}
<header class="rp-cima"><div class="rp-in">
  <p class="rp-sede"><i aria-hidden="true">{{ sede[:1] }}</i>{{ sede }}</p>
  <h1>{{ titolo }}</h1>
  {% if stato == 'modulo' and intro %}<div class="rp-intro">{{ intro }}</div>{% endif %}
</div></header>
<main class="rp-in">
{% if stato == 'modulo' %}
  <form method="post" action="{{ azione }}" novalidate class="rp-card" id="modulo" aria-label="{{ titolo }}">
    {% if avviso %}<div class="rp-errori" role="alert"><b>{{ avviso }}</b></div>{% endif %}
    {% if errori %}<div class="rp-errori" role="alert"><b>{{ 'C’è una cosa da sistemare:' if errori|length == 1 else 'Ci sono ' ~ errori|length ~ ' cose da sistemare:' }}</b>
      <ul>{% for c in campi if c.errore %}<li><a href="#{{ c.ancora }}">{{ c.etichetta }}</a>: {{ c.errore }}</li>{% endfor %}{% if errori.get('consenso') %}<li><a href="#consenso">Consenso</a>: {{ errori.get('consenso') }}</li>{% endif %}</ul></div>{% endif %}
    <p class="rp-nota">I campi con <span class="rp-ob" aria-hidden="true">*</span><span class="rp-vis">l’asterisco</span> sono obbligatori.</p>
    <div class="rp-trappola" aria-hidden="true"><label>Non scrivere in questo campo<input type="text" name="sito" tabindex="-1" autocomplete="off"></label></div>
    <input type="hidden" name="gettone" value="{{ gettone }}">
    {% for c in campi %}
    {% if c.opz %}
    <fieldset class="rp-c{{ ' ko' if c.errore }}" id="{{ c.ancora }}"{% if c.errore %} aria-describedby="e_{{ c.id }}"{% endif %}>
      <legend>{{ c.etichetta }}{% if c.obbligatorio %}<span class="rp-ob" aria-hidden="true"> *</span><span class="rp-vis"> (obbligatorio)</span>{% endif %}</legend>
      {% if c.aiuto %}<p class="rp-aiuto">{{ c.aiuto }}</p>{% endif %}
      <div class="rp-opz">{% for o in c.opz %}<label class="rp-o"><input type="{{ 'checkbox' if c.tipo == 'multipla' else 'radio' }}" name="c_{{ c.id }}" value="{{ o.v }}"{{ ' checked' if o.v in c.scelti }}{{ ' disabled' if anteprima }}><span>{{ o.t }}</span></label>{% endfor %}</div>
      {% if c.errore %}<p class="rp-err" id="e_{{ c.id }}">{{ c.errore }}</p>{% endif %}
    </fieldset>
    {% else %}
    <div class="rp-c{{ ' ko' if c.errore }}">
      <label for="{{ c.ancora }}">{{ c.etichetta }}{% if c.obbligatorio %}<span class="rp-ob" aria-hidden="true"> *</span>{% endif %}</label>
      {% if c.aiuto %}<p class="rp-aiuto" id="a_{{ c.id }}">{{ c.aiuto }}</p>{% endif %}
      {% if c.tipo == 'lungo' %}<textarea id="{{ c.ancora }}" name="c_{{ c.id }}" rows="4" maxlength="{{ c.max }}"{{ ' required' if c.obbligatorio }}{% if c.errore %} aria-invalid="true"{% endif %}{% if c.descritto %} aria-describedby="{{ c.descritto }}"{% endif %}{{ ' disabled' if anteprima }}>{{ c.valore }}</textarea>
      {% else %}<input type="{{ c.html }}" id="{{ c.ancora }}" name="c_{{ c.id }}" value="{{ c.valore }}" maxlength="{{ c.max }}" autocomplete="{{ c.auto }}"{% if c.modo %} inputmode="{{ c.modo }}"{% endif %}{{ ' required' if c.obbligatorio }}{% if c.errore %} aria-invalid="true"{% endif %}{% if c.descritto %} aria-describedby="{{ c.descritto }}"{% endif %}{{ ' disabled' if anteprima }}>{% endif %}
      {% if c.errore %}<p class="rp-err" id="e_{{ c.id }}">{{ c.errore }}</p>{% endif %}
    </div>
    {% endif %}
    {% endfor %}
    <div class="rp-cons">
      <div id="consenso">
        <label class="rp-o"><input type="checkbox" name="consenso" value="1"{{ ' checked' if consenso_dato }} required{% if errori.get('consenso') %} aria-invalid="true" aria-describedby="e_consenso"{% endif %}{{ ' disabled' if anteprima }}><span>{{ consenso }}<span class="rp-ob" aria-hidden="true"> *</span></span></label>
        {% if errori.get('consenso') %}<p class="rp-err" id="e_consenso">{{ errori.get('consenso') }}</p>{% endif %}
      </div>
      {% if newsletter %}<label class="rp-o"><input type="checkbox" name="newsletter" value="1"{{ ' checked' if newsletter_data }}{{ ' disabled' if anteprima }}><span>{{ newsletter_testo }} <span class="mut">(facoltativo)</span></span></label>{% endif %}
    </div>
    <button class="rp-invia"{{ ' disabled' if anteprima }}>{{ bottone }}</button>
  </form>
{% else %}
  <div class="rp-card rp-esito" role="{{ 'status' if stato == 'grazie' else 'alert' }}">
    <div class="rp-segno" aria-hidden="true"><svg viewBox="0 0 24 24" width="32" height="32" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="{{ segno }}"/></svg></div>
    <h2>{{ esito_titolo }}</h2>
    <div class="rp-testo">{{ esito_testo }}</div>
    {% if invito %}<a class="rp-invia" href="{{ invito }}">Crea il tuo profilo</a>{% endif %}
  </div>
{% endif %}
</main>
<footer class="rp-piede">{{ sede }}</footer>
</body>
</html>
"""

SEGNI = {"ok": "M5 12.5l4.5 4.5L19 7.5", "orologio": "M12 7v5l3 2M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18", "stop": "M12 8v5M12 16.5v.5M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18"}
ESITI = {
    "assente": ("Modulo non disponibile", "Questo indirizzo non porta a un modulo aperto. Controlla il link che hai ricevuto, oppure chiedilo di nuovo a chi te l'ha mandato.", "stop"),
    "presto": ("Non è ancora aperto", "Questo modulo si potrà compilare dal {apre}. Torna a trovarci.", "orologio"),
    "chiuso": ("Il modulo è chiuso", "Il tempo per compilare questo modulo è finito. Se pensi sia un errore, scrivi alla sede.", "orologio"),
    "pieno": ("Posti esauriti", "Questo modulo ha raggiunto il numero massimo di risposte. Se ti interessa ancora, scrivi alla sede.", "stop"),
    "gia": ("Risposta già ricevuta", "Questo invio era già arrivato: non serve rifarlo. Se vuoi mandare un'altra risposta, riapri il link del modulo.", "ok"),
    "troppi": ("Un momento", "Da questo collegamento sono arrivati molti invii in poco tempo. Aspetta qualche minuto e riprova.", "orologio"),
    "grande": ("Risposta troppo lunga", "Il testo inviato è troppo lungo. Torna indietro, accorcia le risposte e riprova.", "stop"),
}


def _data_it(t):
    mesi = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]
    try:
        d = date.fromisoformat(t)
        return f"{d.day} {mesi[d.month - 1]} {d.year}"
    except (ValueError, TypeError):
        return t or ""


def _vista_campi(m, valori, errori):
    out = []
    for c in m["campi"]:
        v = valori.get(c["id"])
        d = dict(id=c["id"], tipo=c["tipo"], etichetta=c["etichetta"], obbligatorio=c["obbligatorio"], aiuto=c["aiuto"],
                 errore=errori.get(c["id"], ""), valore="" if isinstance(v, list) or v is None else v, opz=[], scelti=[],
                 html="text", auto="off", modo="", max=200)
        if c["tipo"] in CONTATTO:
            _, d["max"], d["html"], d["auto"] = CONTATTO[c["tipo"]]
        elif c["tipo"] == "lungo":
            d["max"] = 2000
        elif c["tipo"] == "data":
            d["html"], d["max"] = "date", 10
        elif c["tipo"] == "numero":
            d["modo"], d["max"] = "decimal", 20
        elif c["tipo"] == "sino":
            d["opz"] = [dict(v="si", t="Sì"), dict(v="no", t="No")]
        elif c["tipo"] in ("scelta", "multipla"):
            d["opz"] = [dict(v=o, t=o) for o in c["opzioni"]]
        if d["opz"]:
            d["scelti"] = v if isinstance(v, list) else [v] if v else []
        d["ancora"] = ("g_" if d["opz"] else "c_") + c["id"]
        d["descritto"] = " ".join(x for x in ("a_" + c["id"] if c["aiuto"] else "", "e_" + c["id"] if d["errore"] else "") if x)
        out.append(d)
    return out


def _html(m, stato, valori=None, errori=None, avviso="", gettone="", anteprima=False, f=None):
    sede = nucleo.imp("nome_sede")
    k = dict(stato=stato, sede=sede, colore="verde", titolo="Modulo", indicizzabile=False, anteprima=anteprima, intro="", invito="")
    if m:
        k.update(colore=m["colore"], titolo=m["titolo"], indicizzabile=m["indicizzabile"] and m["stato"] == "pubblicato")
    if stato == "modulo":
        k.update(intro=_formatta(m["intro"]), campi=_vista_campi(m, valori or {}, errori or {}), errori=errori or {}, avviso=avviso,
                 gettone=gettone, azione="" if anteprima else "/m/" + m["slug"], consenso=_righe(m["consenso_testo"]),
                 newsletter=m["newsletter"], newsletter_testo=m["newsletter_testo"], bottone=m["bottone"],
                 consenso_dato=bool(f and f.get("consenso") == "1"), newsletter_data=bool(f and f.get("newsletter") == "1"))
    elif stato == "grazie":
        k.update(esito_titolo="Grazie!", esito_testo=_formatta((m or {}).get("grazie") or GRAZIE_PROPOSTO), segno=SEGNI["ok"])
        if m and m["dopo"] == "invito" and nucleo.imp("iscrizioni_aperte") == "1":
            liv = una("select chiave from livelli where id=? and aperto=1", (m["livello_id"] or 0,))
            if liv:
                k["invito"] = "/invito/" + liv["chiave"]
                k["esito_testo"] = _formatta(((m.get("grazie") or GRAZIE_PROPOSTO) + "\n\nSe vuoi, puoi creare subito il tuo profilo sulla piattaforma di " + sede + "."))
    else:
        t, frase, segno = ESITI[stato]
        k.update(esito_titolo=t, esito_testo=frase.format(apre=_data_it((m or {}).get("apre"))), segno=SEGNI[segno])
        if stato == "assente":
            k.update(titolo="Modulo non disponibile", colore="verde", indicizzabile=False)
    return render_template_string(PAGINA, **k)


def _pagina(m, stato, codice=200, **k):
    r = Response(_html(m, stato, **k), status=codice, mimetype="text/html")
    if m and stato in ("modulo", "grazie") and m["indicizzabile"] and m["stato"] == "pubblicato":
        g.raccolta_indicizzabile = True
    return r


def _robots(r):
    """Il nucleo mette «noindex» su ogni risposta: per i moduli che il team ha segnato come indicizzabili lo togliamo."""
    if g.get("raccolta_indicizzabile"):
        r.headers["X-Robots-Tag"] = "all"
    return r


app.after_request_funcs.setdefault(None, []).insert(0, _robots)  # in testa alla lista = eseguito per ultimo


# ---- gettone firmato: dice quando è stata aperta la pagina e vale per un solo invio

def _firma(slug, ts, nonce):
    chiave = app.secret_key if isinstance(app.secret_key, bytes) else str(app.secret_key).encode()
    return hmac.new(chiave, f"raccolta|{slug}|{ts}|{nonce}".encode(), hashlib.sha256).hexdigest()[:40]


def _gettone(slug):
    ts, nonce = int(_adesso()), secrets.token_urlsafe(9)
    return f"{ts}.{nonce}.{_firma(slug, ts, nonce)}"


def _leggi_gettone(slug, t):
    """-> ('ok', nonce, scade) | ('falso',) | ('scaduto',) | ('presto',)"""
    p = str(t or "").split(".")
    if len(p) != 3 or not p[0].isdigit() or not re.fullmatch(r"[A-Za-z0-9_-]{8,20}", p[1]):
        return ("falso",)
    if not hmac.compare_digest(_firma(slug, int(p[0]), p[1]), p[2]):
        return ("falso",)
    eta = _adesso() - int(p[0])
    if eta > MAX_SECONDI or eta < -60:
        return ("scaduto",)
    if eta < MIN_SECONDI:
        return ("presto",)
    return ("ok", p[1], int(p[0]) + MAX_SECONDI + 60)


def _valida(m, f):
    """-> (valori {id: testo o lista}, errori {id: frase})"""
    valori, err = {}, {}
    for c in m["campi"]:
        cid, tipo, nome = c["id"], c["tipo"], "c_" + c["id"]
        if tipo == "multipla":
            v = [x for x in dict.fromkeys(f.getlist(nome)) if x in c["opzioni"]]
            if len(v) != len(set(f.getlist(nome))):
                err[cid] = "Scegli fra le risposte proposte."
            elif c["obbligatorio"] and not v:
                err[cid] = "Scegli almeno una risposta."
            valori[cid] = v
            continue
        grezzo = f.get(nome) or ""
        if tipo == "lungo":
            v = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", grezzo.replace("\r\n", "\n").replace("\r", "\n")).strip()
            massimo = 2000
        else:
            v = re.sub(r"[\x00-\x1f\x7f]", " ", grezzo)
            v = " ".join(v.split())
            massimo = CONTATTO[tipo][1] if tipo in CONTATTO else 200
        valori[cid] = v[:massimo]
        if len(v) > massimo:
            err[cid] = f"Troppo lungo: al massimo {massimo} caratteri."
        elif not v:
            if c["obbligatorio"]:
                err[cid] = "Scegli una risposta." if tipo in ("scelta", "sino") else "Questo campo è obbligatorio."
        elif tipo == "email":
            valori[cid] = v = v.lower()
            if not EMAIL.fullmatch(v):
                err[cid] = "Controlla la mail: servono la chiocciola e il dominio, per esempio nome@esempio.it."
        elif tipo == "telefono":
            if not re.fullmatch(r"\+?[0-9][0-9 ./-]{5,28}", v):
                err[cid] = "Scrivi il numero con le sole cifre, per esempio 049 1234567."
        elif tipo in ("nome", "cognome"):
            if not re.search(r"[^\W\d_]", v):
                err[cid] = "Scrivi il " + tipo + " con le lettere."
        elif tipo == "scelta":
            if v not in c["opzioni"]:
                err[cid], valori[cid] = "Scegli una delle risposte proposte.", ""
        elif tipo == "sino":
            if v not in ("si", "no"):
                err[cid], valori[cid] = "Scegli sì oppure no.", ""
        elif tipo == "data":
            if not _data_valida(v):
                err[cid] = "Scegli una data valida dal calendario (giorno, mese e anno)."
        elif tipo == "numero":
            if not re.fullmatch(r"-?\d{1,12}([.,]\d{1,6})?", v):
                err[cid] = "Qui va scritto un numero, per esempio 12 oppure 3,5."
    if f.get("consenso") != "1":
        err["consenso"] = "Per inviare serve la tua conferma sul trattamento dei dati."
    return valori, err


def _registra_risposta(m, valori, vuole_newsletter):
    """Trova o crea il contatto, riempie solo i campi vuoti, salva la risposta. -> 'ok' oppure 'pieno'."""
    d = db()
    email = valori.get("email", "")
    prima = una("select * from contatti where lower(email)=?", (email,))
    dati_contatto = {k: (valori.get(k) or "") for k in CONTATTO if k != "email" and isinstance(valori.get(k, ""), str)}
    cid = nucleo.contatto_per_email(email, dati_contatto.get("nome", ""), dati_contatto.get("cognome", ""), fonte=f"modulo: {m['titolo']}"[:120],
                                    **{k: dati_contatto.get(k) for k in ("telefono", "matricola", "uo", "profilo")})
    if prima:  # un contatto che c'era già: solo i campi rimasti vuoti, mai sopra a quello che c'è
        nuovi = {k: v for k, v in dati_contatto.items() if v and not (prima.get(k) or "").strip()}
        if nuovi:
            d.execute(f"update contatti set {', '.join(k + '=?' for k in nuovi)}, aggiornato=? where id=?", list(nuovi.values()) + [ora(), cid])
    cur = d.execute("insert into raccolta_risposte(modulo_id, contatto_id, quando, dati, newsletter, nuovo, consenso) "
                    "select ?,?,?,?,?,?,? where ? = 0 or (select count(*) from raccolta_risposte where modulo_id=?) < ?",
                    (m["id"], cid, ora(), json.dumps(valori, ensure_ascii=False), 1 if vuole_newsletter else 0, 0 if prima else 1,
                     m["consenso_testo"], m["massimo"], m["id"], m["massimo"]))
    d.commit()
    if not cur.rowcount:
        return "pieno"
    for e in m["etichette"]:
        nucleo.metti_etichetta(cid, e)
    if vuole_newsletter:
        nucleo.metti_etichetta(cid, m["newsletter_etichetta"])
    evento("modulo_compilato", cid, modulo_id=m["id"], modulo=m["titolo"])
    return "ok"


@bp.route("/m/<slug>", methods=["GET", "POST"])
def pubblica(slug):
    m = None
    if re.fullmatch(r"[a-z0-9-]{8,60}", slug):
        m = _leggi(una("select * from raccolta_moduli where slug=? and stato='pubblicato'", (slug,)))
    if not m:  # inesistente o in bozza: stessa identica risposta
        return _pagina(None, "assente", 404)
    chiusura = _apertura(m)
    if chiusura:
        return _pagina(m, chiusura, 403 if chiusura == "presto" else 410)
    if request.method == "GET":
        return _pagina(m, "modulo", gettone=_gettone(slug))
    ip = nucleo.ip_cliente()
    if nucleo.troppi(INVII, ip, *LIMITE):
        return _pagina(m, "troppi", 429)
    INVII.setdefault(ip, []).append(time.time())
    if (request.content_length or 0) > MAX_CORPO:
        return _pagina(m, "grande", 413)
    f = request.form
    if f.get("sito"):  # il campo trappola: a un robot si risponde «grazie» e non si salva niente
        return _pagina({**m, "dopo": "grazie"}, "grazie")
    valori, err = _valida(m, f)
    esito = _leggi_gettone(slug, f.get("gettone"))
    if esito[0] in ("falso", "scaduto"):
        return _pagina(m, "modulo", 400, valori=valori, errori={}, f=f, gettone=_gettone(slug),
                       avviso="La pagina è rimasta aperta troppo a lungo. Le tue risposte sono ancora qui sotto: controllale e premi di nuovo il bottone.")
    if esito[0] == "presto":
        return _pagina(m, "modulo", 400, valori=valori, errori={}, f=f, gettone=f.get("gettone"),
                       avviso="Hai fatto molto in fretta. Controlla le risposte e premi di nuovo il bottone fra qualche secondo.")
    if err:
        return _pagina(m, "modulo", 400, valori=valori, errori=err, f=f, gettone=f.get("gettone"))
    d = db()
    try:
        d.execute("insert into raccolta_gettoni(nonce, scade) values(?,?)", (esito[1], esito[2]))
        d.execute("delete from raccolta_gettoni where scade < ?", (int(_adesso()),))
        d.commit()
    except sqlite3.IntegrityError:
        d.rollback()
        return _pagina(m, "gia", 409)
    if _registra_risposta(m, valori, m["newsletter"] and f.get("newsletter") == "1") == "pieno":
        return _pagina(m, "pieno", 410)
    if m["dopo"] == "link" and m["link"]:
        return redirect(m["link"], 303)
    return _pagina(m, "grazie")


# ---------------------------------------------------------------- cruscotto

@riquadro
def _riquadri():
    mese = (datetime.now() - timedelta(days=30)).isoformat(timespec="seconds")
    pubblicati = una("select count(*) n from raccolta_moduli where stato='pubblicato'")["n"]
    recenti = una("select count(*) n, coalesce(sum(nuovo), 0) nuovi from raccolta_risposte where quando >= ?", (mese,))
    return [dict(titolo="Moduli pubblicati", valore=pubblicati, nota="pagine aperte al pubblico", vista="raccolta"),
            dict(titolo="Risposte negli ultimi 30 giorni", valore=recenti["n"], vista="raccolta", tono="bene" if recenti["n"] else "",
                 nota=f"{recenti['nuovi']} contatti nuovi" if recenti["nuovi"] else "")]
