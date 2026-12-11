"""Campagne: mail a gruppi di contatti, spedite dalla casella SMTP impostata in «Integrazioni».

Regole di questo file:
- si scrive solo a chi ha una mail e non si è disiscritto; i disiscritti stanno in una tabella nostra e ogni mail porta
  il link personale /disiscrivi/<gettone> (pagina pubblica, un clic confermato con un POST, niente script);
- l'invio parte solo dopo una conferma in due passi con il numero esatto dei destinatari; gira in un thread a piccoli
  gruppi con una pausa, lo stato è tutto nel database: si può mettere in pausa, riprendere, fermare; dopo un riavvio del
  server le campagne in corso passano «in pausa» e non ripartono mai da sole;
- una mail è segnata «in invio» PRIMA di partire: se il server cade in quel momento resta «incerta» e non viene rimandata.
  Così la stessa campagna non arriva mai due volte allo stesso indirizzo;
- niente pixel e niente link tracciati: non sappiamo chi apre o clicca. Le sole cifre sono inviate, errori, disiscritti;
- tutta la posta passa da _consegna(): nelle prove si sostituisce quella.
"""
import json
import math
import re
import secrets
import threading
import time
from datetime import date, datetime, timedelta
from email.headerregistry import Address
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from urllib.parse import urlsplit

from flask import Blueprint, g, has_app_context, jsonify, render_template_string, request
from markupsafe import escape

import nucleo
from nucleo import app, db, errore, evento, innesco, oggi, ora, registro, righe, riquadro, schema, solo_team, testo, una

bp = Blueprint("campagne", __name__)

schema("""
create table if not exists campagne(id integer primary key, oggetto text not null, preintestazione text not null default '',
  corpo text not null default '', bottone_testo text not null default '', bottone_link text not null default '',
  riserva text not null default '', filtri text not null default '{}', lotto int not null default 20, pausa int not null default 30,
  stato text not null default 'bozza', totale int not null default 0, creato text not null, creato_da text, aggiornato text not null,
  avviata text, avviata_da text, finita text, mittente text, nota text, prossimo text);
create table if not exists campagne_destinatari(id integer primary key, campagna_id int not null references campagne(id) on delete cascade,
  contatto_id int, email text not null, nome text not null default '', cognome text not null default '',
  stato text not null default 'in coda', motivo text, quando text, gettone text unique not null);
create unique index if not exists campagne_destinatari_una on campagne_destinatari(campagna_id, email);
create index if not exists campagne_destinatari_coda on campagne_destinatari(campagna_id, stato, id);
create index if not exists campagne_destinatari_contatto on campagne_destinatari(contatto_id);
create table if not exists campagne_segmenti(id integer primary key, nome text not null, filtri text not null, creato text not null, creato_da text);
create table if not exists campagne_disiscritti(email text primary key, quando text not null, origine text not null default 'persona',
  campagna_id int, chi text, nota text);
""")

innesco("campagna_inviata", "Una campagna di mail è arrivata in fondo", ["campagna"])

EMAIL = re.compile(r"[^@\s<>,;:\"'()\[\]\\]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
DATA = re.compile(r"\d{4}-\d{2}-\d{2}")
ESA = re.compile(r"#[0-9a-fA-F]{6}")
LINK = re.compile(r"\[([^\]\n]{1,200})\]\((https://[^\s()<>\"'\\]{4,500})\)")
STATI = {"bozza": "Bozza", "in corso": "In corso", "in pausa": "In pausa", "fermata": "Fermata", "finita": "Inviata"}
ESITI = {"in coda": "In attesa", "in invio": "In partenza", "inviata": "Inviata", "errore": "Errore", "saltata": "Saltata", "incerta": "Incerta"}
LOTTO, PAUSA = 20, 30            # mail per gruppo e secondi di pausa: valori proposti, ogni campagna può cambiarli
ERRORI_DI_FILA = 5               # dopo tanti errori uno dietro l'altro la campagna si mette in pausa da sola
LIMITE_DIS = (40, 600)           # aperture della pagina di disiscrizione per IP in dieci minuti
SINCRONO = False                 # le prove lo mettono a True: l'invio gira subito, senza thread
TENTATIVI, LUCCHETTI, PRONTO = {}, {}, {"fatto": False}
_L = threading.Lock()


def _json():
    j = request.get_json(silent=True)
    return j if isinstance(j, dict) else {}


def _riga(t, n=200):
    """Una riga sola e senza caratteri di controllo: quello che va in un'intestazione della mail non deve poter andare a capo."""
    return " ".join(re.sub(r"[\x00-\x1f\x7f\u2028\u2029]", " ", str(t or "")).split())[:n]


def _lungo(t, n):
    t = str(t or "").replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", t).strip()[:n]


def _norm(email):
    return str(email or "").strip().lower()


def _https(v):
    v = str(v or "").strip()
    if len(v) > 500 or re.search(r"[\s<>\"'\\\x00-\x1f]", v):
        return ""
    try:
        u = urlsplit(v)
    except ValueError:
        return ""
    return v if u.scheme == "https" and "." in (u.hostname or "") and "@" not in u.netloc else ""


def _contesto(f):
    """Per le funzioni che altri moduli chiamano: funzionano anche fuori da una richiesta."""
    def w(*a, **k):
        if has_app_context():
            return f(*a, **k)
        with app.app_context():
            return f(*a, **k)
    w.__name__, w.__doc__ = f.__name__, f.__doc__
    return w


# ---------------------------------------------------------------- per gli altri moduli

@_contesto
def disiscritto(email):
    """True se questo indirizzo ha chiesto di non ricevere più mail (maiuscole e spazi non contano)."""
    return bool(una("select 1 from campagne_disiscritti where email=?", (_norm(email),)))


@_contesto
def campagne_di(contatto_id, limite=30):
    """Le campagne mandate a un contatto, dalla più recente: lista di dict(campagna_id, oggetto, esito, quando).
    esito: inviata, errore, saltata (disiscritto), incerta, in coda."""
    return righe("select d.campagna_id, c.oggetto, d.stato esito, coalesce(d.quando, c.avviata) quando, d.motivo "
                 "from campagne_destinatari d join campagne c on c.id=d.campagna_id where d.contatto_id=? order by d.id desc limit ?",
                 (contatto_id, limite))


# ---------------------------------------------------------------- la posta

def _posta():
    """Com'è messa la casella: pronta sì/no e da quale indirizzo partono le mail. Nessun segreto."""
    try:
        from moduli import integrazioni
        c = integrazioni._conf_posta()
        return dict(pronta=bool(c["host"] and c["mittente"]), mittente=c["mittente"], server=c["host"])
    except Exception:
        return dict(pronta=False, mittente="", server="")


def _consegna(messaggio):
    """La sola funzione che spedisce davvero: apre la sessione SMTP di «Integrazioni» e consegna un messaggio.
    Se non parte solleva un'eccezione con una frase da mostrare."""
    from moduli import integrazioni
    integrazioni._con_posta(lambda s, _c: s.send_message(messaggio))


def _dormi(secondi):
    time.sleep(secondi)


# ---------------------------------------------------------------- dal testo alla mail

def _grassetto(t, html):
    t = str(escape(t)) if html else t
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>" if html else r"\1", t)


def _in_linea(t, html, colore):
    out, pos = [], 0
    for m in LINK.finditer(t):
        out.append(_grassetto(t[pos:m.start()], html))
        if html:
            out.append(f'<a href="{escape(m.group(2))}" style="color:{colore};text-decoration:underline">{_grassetto(m.group(1), True)}</a>')
        else:
            out.append(f"{_grassetto(m.group(1), False)} ({m.group(2)})")
        pos = m.end()
    out.append(_grassetto(t[pos:], html))
    return "".join(out)


def _corpo(t, colore="#0f6b4a"):
    """Mini-formattazione -> (html, testo semplice). Titoli con # e ##, elenchi con «- », **grassetto**, [testo](https://…).
    Qualunque altra cosa (HTML compreso) viene mostrata com'è scritta."""
    html, txt, par, voci = [], [], [], []

    def chiudi():
        if par:
            html.append('<p style="margin:0 0 16px">' + "<br>".join(_in_linea(r, True, colore) for r in par) + "</p>")
            txt.append("\n".join(_in_linea(r, False, colore) for r in par))
        if voci:
            html.append('<ul style="margin:0 0 16px;padding-left:22px">' + "".join(f'<li style="margin:4px 0">{_in_linea(v, True, colore)}</li>' for v in voci) + "</ul>")
            txt.append("\n".join("- " + _in_linea(v, False, colore) for v in voci))
        par.clear()
        voci.clear()
    for riga in str(t or "").replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        r = riga.strip()
        if r.startswith("## ") and r[3:].strip():
            chiudi()
            html.append(f'<h3 style="margin:22px 0 8px;font-size:18px;line-height:1.3;color:#101815">{_in_linea(r[3:].strip(), True, colore)}</h3>')
            txt.append(_in_linea(r[3:].strip(), False, colore))
        elif r.startswith("# ") and r[2:].strip():
            chiudi()
            html.append(f'<h2 style="margin:6px 0 14px;font-size:24px;line-height:1.25;letter-spacing:-.01em;color:#101815">{_in_linea(r[2:].strip(), True, colore)}</h2>')
            txt.append(_in_linea(r[2:].strip(), False, colore).upper())
        elif r.startswith("- ") and r[2:].strip():
            if par:
                chiudi()
            voci.append(r[2:].strip())
        elif not r:
            chiudi()
        else:
            if voci:
                chiudi()
            par.append(r)
    chiudi()
    return "".join(html), "\n\n".join(txt)


def _segnaposto(t, p, riserva, html):
    """{nome} e {cognome}: se il nome manca si usa la parola di riserva scelta dal team."""
    nome, cognome = _riga(p.get("nome"), 60) or riserva, _riga(p.get("cognome"), 60)
    if html:
        nome, cognome = str(escape(nome)), str(escape(cognome))
    for chiave, valore in (("{nome}", nome), ("{cognome}", cognome)):
        # se il valore manca va via anche lo spazio che lo precede: «Ciao {nome},» diventa «Ciao,»
        t = t.replace(chiave, valore) if valore else t.replace(" " + chiave, "").replace(chiave, "")
    return t


def _colore():
    v = nucleo.imp("colore_principale").strip()
    return v if ESA.fullmatch(v) else "#0f6b4a"


def _prepara(c, p, link_dis):
    """-> dict(oggetto, html, testo) per una persona p = dict(nome, cognome, email)."""
    sede, col, riserva = _riga(nucleo.imp("nome_sede"), 120), _colore(), _riga(c.get("riserva"), 40)
    oggetto = _riga(_segnaposto(_riga(c.get("oggetto"), 150), p, riserva, False), 200)
    pre = _riga(_segnaposto(_riga(c.get("preintestazione"), 150), p, riserva, False), 200)
    html, txt = _corpo(c.get("corpo"), col)
    html, txt = _segnaposto(html, p, riserva, True), _segnaposto(txt, p, riserva, False)
    bt, bl = _riga(c.get("bottone_testo"), 60), _https(c.get("bottone_link"))
    bottone = ""
    if bt and bl:
        bottone = (f'<table role="presentation" cellpadding="0" cellspacing="0" style="margin:8px 0 6px"><tr><td style="background:{col};border-radius:10px">'
                   f'<a href="{escape(bl)}" style="display:inline-block;padding:13px 24px;font:700 16px Arial,Helvetica,sans-serif;color:#ffffff;text-decoration:none">{escape(bt)}</a></td></tr></table>')
        txt += f"\n\n{bt}: {bl}"
    es, el = escape(sede), escape(link_dis)
    pagina = (f'<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
              f'<title>{escape(oggetto)}</title></head><body style="margin:0;padding:0;background:#f4f6f4">'
              f'<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:#f4f6f4">{escape(pre)}</div>'
              f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f4f6f4"><tr><td align="center" style="padding:24px 12px">'
              f'<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:#ffffff;border:1px solid #e1e6e2;border-radius:14px">'
              f'<tr><td style="padding:22px 28px 0;font:700 14px Arial,Helvetica,sans-serif;color:{col}">{es}</td></tr>'
              f'<tr><td style="padding:16px 28px 24px;font:16px/1.6 Arial,Helvetica,sans-serif;color:#101815;word-break:break-word">{html}{bottone}</td></tr></table>'
              f'<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px"><tr>'
              f'<td style="padding:16px 28px;font:12.5px/1.55 Arial,Helvetica,sans-serif;color:#5f6b65;text-align:center">'
              f'Ricevi questa mail da {es} perché sei fra i suoi contatti.<br>'
              f'<a href="{el}" style="color:#5f6b65;text-decoration:underline">Non voglio più ricevere queste mail</a></td></tr></table>'
              f'</td></tr></table></body></html>')
    txt += f"\n\n-- \n{sede}\nRicevi questa mail perché sei fra i contatti di {sede}.\nPer non riceverne più: {link_dis}\n"
    return dict(oggetto=oggetto, html=pagina, testo=txt)


def _componi(c, p, link_dis, prova=False):
    """Il messaggio pronto da consegnare. Solleva ValueError se l'indirizzo non è una mail."""
    email = _norm(p.get("email"))
    if not EMAIL.fullmatch(email):
        raise ValueError("l'indirizzo non è una mail valida")
    conf = _posta()
    pezzi = _prepara(c, p, link_dis)
    m = EmailMessage()
    utente, _, dominio = conf["mittente"].rpartition("@")
    m["From"] = Address(display_name=_riga(nucleo.imp("nome_sede"), 80), username=utente, domain=dominio)
    utente_a, _, dominio_a = email.rpartition("@")
    m["To"] = Address(display_name=_riga(f"{p.get('nome') or ''} {p.get('cognome') or ''}", 100), username=utente_a, domain=dominio_a)
    m["Subject"] = ("[PROVA] " if prova else "") + (pezzi["oggetto"] or "(senza oggetto)")
    m["Date"] = formatdate(localtime=True)
    m["Message-ID"] = make_msgid(domain=dominio or None)
    if not prova:
        m["List-Unsubscribe"] = f"<{link_dis}>"
        m["List-Unsubscribe-Post"] = "List-Unsubscribe=One-Click"
    m.set_content(pezzi["testo"])
    m.add_alternative(pezzi["html"], subtype="html")
    return m


def _link(gettone):
    return f"{_base()}/disiscrivi/{gettone}"


def _base():
    b = nucleo.imp("indirizzo")
    if b:
        return b.rstrip("/")
    try:
        return request.url_root.rstrip("/")
    except RuntimeError:  # dentro il thread non c'è una richiesta: vale l'indirizzo ricordato all'avvio dell'invio
        return g.get("campagne_base", "")


# ---------------------------------------------------------------- «A chi»: filtri e pubblico

def _interi(v, n=60):
    return [int(x) for x in (v if isinstance(v, list) else [])[:n] if str(x).isdigit()]


def _testi(v, n=60, lung=80):
    out = []
    for x in (v if isinstance(v, list) else [])[:n]:
        x = _riga(x, lung)
        if x and x not in out:
            out.append(x)
    return out


def _pulisci_filtri(j):
    j = j if isinstance(j, dict) else {}
    f = dict(stati=[s for s in _testi(j.get("stati")) if s in nucleo.STATI_CONTATTO], etichette=_interi(j.get("etichette")),
             etichette_modo=j.get("etichette_modo") if j.get("etichette_modo") in ("una", "tutte", "nessuna") else "una",
             escludi=_interi(j.get("escludi")), uo=_testi(j.get("uo")), profilo=_testi(j.get("profilo")), livelli=_interi(j.get("livelli")),
             registrato=j.get("registrato") if j.get("registrato") in ("si", "no") else "", dal="", al="")
    for k in ("dal", "al"):
        v = str(j.get(k) or "")[:10]
        try:
            f[k] = date.fromisoformat(v).isoformat() if DATA.fullmatch(v) else ""
        except ValueError:
            f[k] = ""
    return f


def _dove(f):
    dove, par = [], []
    segni = lambda v: ",".join("?" * len(v))
    if f["stati"]:
        dove.append(f"c.stato in ({segni(f['stati'])})")
        par += f["stati"]
    if f["etichette"]:
        if f["etichette_modo"] == "tutte":
            for e in f["etichette"]:
                dove.append("c.id in (select contatto_id from contatti_etichette where etichetta_id=?)")
                par.append(e)
        else:
            dove.append(f"c.id {'not ' if f['etichette_modo'] == 'nessuna' else ''}in (select contatto_id from contatti_etichette where etichetta_id in ({segni(f['etichette'])}))")
            par += f["etichette"]
    if f["escludi"]:
        dove.append(f"c.id not in (select contatto_id from contatti_etichette where etichetta_id in ({segni(f['escludi'])}))")
        par += f["escludi"]
    for campo in ("uo", "profilo"):
        if f[campo]:
            dove.append(f"trim(coalesce(c.{campo}, '')) collate nocase in ({segni(f[campo])})")
            par += f[campo]
    if f["registrato"]:
        dove.append(("" if f["registrato"] == "si" else "not ") + "exists(select 1 from utenti u where u.contatto_id=c.id)")
    if f["livelli"]:
        pred = una("select id from livelli order by predefinito desc, ordine, id limit 1")
        dove.append("exists(select 1 from utenti u where u.contatto_id=c.id and u.ruolo not in ('admin','team') "
                    f"and coalesce(u.livello_id, ?) in ({segni(f['livelli'])}))")
        par += [pred["id"] if pred else 0] + f["livelli"]
    if f["dal"]:
        dove.append("substr(c.creato, 1, 10) >= ?")
        par.append(f["dal"])
    if f["al"]:
        dove.append("substr(c.creato, 1, 10) <= ?")
        par.append(f["al"])
    return (" where " + " and ".join(dove) if dove else ""), par


def _pubblico(filtri):
    """Chi riceverebbe la mail adesso. persone: una per indirizzo, con mail valida e non disiscritta."""
    dove, par = _dove(_pulisci_filtri(filtri))
    tutti = righe(f"select c.id, c.nome, c.cognome, c.email from contatti c{dove} order by c.cognome collate nocase, c.nome collate nocase, c.id", par)
    fuori = {r["email"] for r in righe("select email from campagne_disiscritti")}
    visti, persone, saltati, senza, doppi = set(), [], [], 0, 0
    for c in tutti:
        m = _norm(c["email"])
        if not EMAIL.fullmatch(m):
            senza += 1
        elif m in visti:
            doppi += 1
        else:
            visti.add(m)
            c["email"] = m
            (saltati if m in fuori else persone).append(c)
    return dict(persone=persone, saltati=saltati, trovati=len(tutti), senza_mail=senza, doppioni=doppi, disiscritti=len(saltati))


def _nome(p):
    return f"{p.get('cognome') or ''} {p.get('nome') or ''}".strip() or p.get("email") or ""


def _riepilogo(p):
    return dict(conta=len(p["persone"]), trovati=p["trovati"], senza_mail=p["senza_mail"], doppioni=p["doppioni"], disiscritti=p["disiscritti"],
                campione=[dict(nome=_nome(x), email=x["email"]) for x in p["persone"][:10]])


def _riferimenti():
    return dict(stati=list(nucleo.STATI_CONTATTO.items()),
                etichette=righe("select e.id, e.nome, count(ce.contatto_id) n from etichette e left join contatti_etichette ce on ce.etichetta_id=e.id "
                                "group by e.id order by e.nome collate nocase"),
                uo=[r["v"] for r in righe("select trim(uo) v from contatti where trim(coalesce(uo,''))<>'' group by trim(uo) collate nocase order by 1 collate nocase limit 300")],
                profili=[r["v"] for r in righe("select trim(profilo) v from contatti where trim(coalesce(profilo,''))<>'' group by trim(profilo) collate nocase order by 1 collate nocase limit 300")],
                livelli=righe("select id, nome from livelli order by ordine, id"))


# ---------------------------------------------------------------- campagne: bozza, anteprima, prova

def _pulisci_campagna(j):
    """-> (dict, None) oppure (None, frase d'errore). Una bozza può essere incompleta: basta l'oggetto."""
    j = j if isinstance(j, dict) else {}
    c = dict(oggetto=_riga(j.get("oggetto"), 150), preintestazione=_riga(j.get("preintestazione"), 150), corpo=_lungo(j.get("corpo"), 20000),
             bottone_testo=_riga(j.get("bottone_testo"), 60), bottone_link=str(j.get("bottone_link") or "").strip()[:500],
             riserva=_riga(j.get("riserva"), 40), filtri=_pulisci_filtri(j.get("filtri")))
    if len(c["oggetto"]) < 3:
        return None, "Scrivi l'oggetto della mail (almeno 3 lettere): è quello che le persone vedono per primo."
    if c["bottone_link"] and not _https(c["bottone_link"]):
        return None, "Il link del bottone deve cominciare con https:// ed essere un indirizzo completo."
    if bool(c["bottone_testo"]) != bool(c["bottone_link"]):
        return None, "Per il bottone servono tutti e due: la scritta e il link. Oppure lasciali vuoti entrambi."
    cattivi = re.findall(r"\]\((?!https://)[^)\s]{0,60}", c["corpo"])
    if cattivi:
        return None, "Nei link del testo l'indirizzo deve cominciare con https:// — controlla: " + cattivi[0][2:][:50]
    try:
        c["lotto"], c["pausa"] = int(j.get("lotto") or LOTTO), int(j.get("pausa") if j.get("pausa") not in (None, "") else PAUSA)
    except (TypeError, ValueError):
        return None, "Il numero di mail per gruppo e i secondi di pausa devono essere numeri."
    if not 1 <= c["lotto"] <= 100:
        return None, "Le mail per gruppo devono essere fra 1 e 100."
    if not 5 <= c["pausa"] <= 3600:
        return None, "La pausa fra un gruppo e l'altro deve essere fra 5 secondi e un'ora (3600 secondi)."
    return c, None


def _conti(cid):
    n = {k: 0 for k in ESITI}
    for r in righe("select stato, count(*) n from campagne_destinatari where campagna_id=? group by stato", (cid,)):
        n[r["stato"]] = r["n"]
    return n


def _fuori(c, conti=None):
    try:
        filtri = _pulisci_filtri(json.loads(c["filtri"] or "{}"))
    except ValueError:
        filtri = _pulisci_filtri({})
    n = conti or _conti(c["id"])
    fatti = n["inviata"] + n["errore"] + n["incerta"]
    return {**c, "filtri": filtri, "stato_nome": STATI.get(c["stato"], c["stato"]), "conti": n, "fatti": fatti,
            "disiscritti_dopo": una("select count(*) n from campagne_disiscritti where campagna_id=?", (c["id"],))["n"]}


def _campagna(cid):
    return una("select * from campagne where id=?", (cid,))


@bp.route("/api/campagne")
@solo_team
def api_elenco():
    conti = {}
    for r in righe("select campagna_id, stato, count(*) n from campagne_destinatari group by campagna_id, stato"):
        conti.setdefault(r["campagna_id"], {k: 0 for k in ESITI})[r["stato"]] = r["n"]
    cc = [_fuori(c, conti.get(c["id"], {k: 0 for k in ESITI})) for c in righe("select * from campagne order by id desc limit 200")]
    for c in cc:
        c.pop("corpo", None)
    return jsonify(campagne=cc, segmenti=_segmenti(), posta=_posta(), disiscritti=una("select count(*) n from campagne_disiscritti")["n"],
                   predefiniti=dict(lotto=LOTTO, pausa=PAUSA), io_mail=g.utente["email"], sede=nucleo.imp("nome_sede"), **_riferimenti())


@bp.route("/api/campagne", methods=["POST"])
@solo_team
def api_crea():
    c, err = _pulisci_campagna(_json())
    if err:
        return errore(err)
    cur = db().execute("insert into campagne(oggetto, preintestazione, corpo, bottone_testo, bottone_link, riserva, filtri, lotto, pausa, creato, creato_da, aggiornato) "
                       "values(?,?,?,?,?,?,?,?,?,?,?,?)",
                       (c["oggetto"], c["preintestazione"], c["corpo"], c["bottone_testo"], c["bottone_link"], c["riserva"],
                        json.dumps(c["filtri"]), c["lotto"], c["pausa"], ora(), g.utente["nome"], ora()))
    db().commit()
    return jsonify(ok=True, campagna=_fuori(_campagna(cur.lastrowid)))


@bp.route("/api/campagne/<int:cid>")
@solo_team
def api_una(cid):
    c = _campagna(cid)
    if not c:
        return errore("Questa campagna non c'è più: forse è stata eliminata.", 404)
    dove, par = "", [cid]
    if request.args.get("esito") in ESITI:
        dove += " and stato=?"
        par.append(request.args["esito"])
    q = testo(request.args, "q", 80).lower()
    if q:
        dove += " and (email like ? escape '\\' or lower(nome || ' ' || cognome) like ? escape '\\')"
        p = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        par += [p, p]
    dest = righe(f"select id, contatto_id, email, nome, cognome, stato, motivo, quando from campagne_destinatari where campagna_id=?{dove} "
                 "order by case stato when 'errore' then 0 when 'incerta' then 1 when 'saltata' then 2 else 3 end, id limit 300", par)
    for d in dest:
        d["esito"] = ESITI.get(d["stato"], d["stato"])
    return jsonify(campagna=_fuori(c), destinatari=dest, posta=_posta(), esiti=list(ESITI.items()))


@bp.route("/api/campagne/<int:cid>", methods=["POST"])
@solo_team
def api_salva(cid):
    prima = _campagna(cid)
    if not prima:
        return errore("Questa campagna non c'è più: forse è stata eliminata.", 404)
    if prima["stato"] != "bozza":
        return errore("Questa campagna è già partita e non si può più cambiare. Se vuoi rifarla, duplicala.", 409)
    c, err = _pulisci_campagna(_json())
    if err:
        return errore(err)
    db().execute("update campagne set oggetto=?, preintestazione=?, corpo=?, bottone_testo=?, bottone_link=?, riserva=?, filtri=?, lotto=?, pausa=?, aggiornato=? "
                 "where id=? and stato='bozza'",
                 (c["oggetto"], c["preintestazione"], c["corpo"], c["bottone_testo"], c["bottone_link"], c["riserva"], json.dumps(c["filtri"]),
                  c["lotto"], c["pausa"], ora(), cid))
    db().commit()
    return jsonify(ok=True, campagna=_fuori(_campagna(cid)))


@bp.route("/api/campagne/<int:cid>", methods=["DELETE"])
@solo_team
def api_elimina(cid):
    c = _campagna(cid)
    if not c:
        return errore("Questa campagna non c'è più.", 404)
    if c["stato"] != "bozza":
        return errore("Una campagna già partita resta in elenco: serve a sapere chi ha ricevuto che cosa.", 409)
    db().execute("delete from campagne where id=? and stato='bozza'", (cid,))
    db().commit()
    return jsonify(ok=True)


@bp.route("/api/campagne/<int:cid>/duplica", methods=["POST"])
@solo_team
def api_duplica(cid):
    c = _campagna(cid)
    if not c:
        return errore("Questa campagna non c'è più.", 404)
    cur = db().execute("insert into campagne(oggetto, preintestazione, corpo, bottone_testo, bottone_link, riserva, filtri, lotto, pausa, creato, creato_da, aggiornato) "
                       "values(?,?,?,?,?,?,?,?,?,?,?,?)",
                       (c["oggetto"][:142] + " (copia)", c["preintestazione"], c["corpo"], c["bottone_testo"], c["bottone_link"], c["riserva"],
                        c["filtri"], c["lotto"], c["pausa"], ora(), g.utente["nome"], ora()))
    db().commit()
    return jsonify(ok=True, id=cur.lastrowid)


@bp.route("/api/campagne/pubblico", methods=["POST"])
@solo_team
def api_pubblico():
    """Conta in diretta: quante persone riceverebbero la mail con questi filtri, e le prime dieci."""
    return jsonify(_riepilogo(_pubblico(_json().get("filtri"))))


def _io_persona():
    pezzi = (g.utente["nome"] or "").split()
    return dict(nome=pezzi[0] if pezzi else "", cognome=" ".join(pezzi[1:]), email=g.utente["email"])


@bp.route("/api/campagne/anteprima", methods=["POST"])
@solo_team
def api_anteprima():
    j = _json()
    c, err = _pulisci_campagna({**j, "oggetto": j.get("oggetto") if len(_riga(j.get("oggetto"))) >= 3 else "(oggetto da scrivere)",
                                "bottone_link": j.get("bottone_link") if _https(j.get("bottone_link")) and _riga(j.get("bottone_testo")) else "",
                                "bottone_testo": j.get("bottone_testo") if _https(j.get("bottone_link")) else ""})
    if err:
        return errore(err)
    p = _prepara(c, _io_persona(), _link("prova"))
    return jsonify(oggetto=p["oggetto"], preintestazione=_riga(_segnaposto(c["preintestazione"], _io_persona(), c["riserva"], False)),
                   html=p["html"], testo=p["testo"], per=_io_persona()["nome"])


@bp.route("/api/campagne/prova", methods=["POST"])
@solo_team
def api_prova():
    """«Manda una prova a me»: una sola mail, all'indirizzo di chi è entrato."""
    c, err = _pulisci_campagna(_json())
    if err:
        return errore(err)
    if not c["corpo"]:
        return errore("Scrivi il testo della mail prima di mandarti la prova.")
    posta = _posta()
    if not posta["pronta"]:
        return errore("La posta non è ancora collegata: un amministratore la imposta in «Integrazioni», nella scheda «Posta (SMTP)».", 409)
    try:
        _consegna(_componi(c, _io_persona(), _link("prova"), prova=True))
    except Exception as e:
        return errore("La prova non è partita. " + _riga(e, 300), 502)
    registro("campagna: mail di prova", f"«{c['oggetto'][:80]}» a {g.utente['email']}")
    return jsonify(ok=True, testo=f"Prova consegnata al server per {g.utente['email']}: controlla la casella (anche lo spam).")


# ---------------------------------------------------------------- invio

def _fine(c):
    n = _conti(c["id"])
    d = db()
    if d.execute("update campagne set stato='finita', finita=?, prossimo=null where id=? and stato='in corso'", (ora(), c["id"])).rowcount != 1:
        d.commit()
        return
    d.commit()
    registro("campagna finita", f"«{c['oggetto'][:80]}»: {n['inviata']} inviate, {n['errore'] + n['incerta']} non riuscite, {n['saltata']} saltate (disiscritti)",
             c["avviata_da"] or "sistema")
    evento("campagna_inviata", None, campagna_id=c["id"], campagna=c["oggetto"], inviate=n["inviata"], errori=n["errore"] + n["incerta"], saltate=n["saltata"])


def _in_corso(cid):
    r = una("select stato from campagne where id=?", (cid,))
    return bool(r and r["stato"] == "in corso")


def _attendi(cid, secondi):
    """La pausa fra due gruppi, a passi di un secondo: una pausa o uno stop chiesti nel frattempo valgono subito."""
    resto = float(secondi)
    while resto > 0:
        if not _in_corso(cid):
            return False
        passo = min(1.0, resto)
        _dormi(passo)
        resto -= passo
    return True


def _uno(c, r):
    """Una mail a un destinatario. -> 'inviata' | 'errore' | 'saltata' | ''"""
    d = db()
    if disiscritto(r["email"]):
        d.execute("update campagne_destinatari set stato='saltata', motivo='disiscritto', quando=? where id=? and stato='in coda'", (ora(), r["id"]))
        d.commit()
        return "saltata"
    preso = d.execute("update campagne_destinatari set stato='in invio', quando=? where id=? and stato='in coda'", (ora(), r["id"])).rowcount
    d.commit()
    if preso != 1:
        return ""
    try:
        _consegna(_componi(c, r, _link(r["gettone"])))
    except Exception as e:
        d.execute("update campagne_destinatari set stato='errore', motivo=?, quando=? where id=?", (_riga(e, 300) or "errore sconosciuto", ora(), r["id"]))
        d.commit()
        return "errore"
    d.execute("update campagne_destinatari set stato='inviata', motivo=null, quando=? where id=?", (ora(), r["id"]))
    d.commit()
    return "inviata"


def _lavora(cid):
    """Manda la campagna a gruppi finché ce n'è e finché resta «in corso». Un solo giro alla volta per campagna."""
    with _L:
        lucchetto = LUCCHETTI.setdefault(cid, threading.Lock())
    with lucchetto:
        d, di_fila = db(), 0
        while True:
            c = _campagna(cid)
            if not c or c["stato"] != "in corso":
                return
            gruppo = righe("select * from campagne_destinatari where campagna_id=? and stato='in coda' order by id limit ?", (cid, c["lotto"]))
            if not gruppo:
                return _fine(c)
            for r in gruppo:
                if not _in_corso(cid):
                    return
                esito = _uno(c, r)
                di_fila = di_fila + 1 if esito == "errore" else 0 if esito == "inviata" else di_fila
                if di_fila >= ERRORI_DI_FILA:
                    d.execute("update campagne set stato='in pausa', prossimo=null, nota=? where id=? and stato='in corso'",
                              (f"{ERRORI_DI_FILA} errori uno dietro l'altro: la campagna si è messa in pausa da sola. Guarda il motivo negli esiti, "
                               "controlla la posta in «Integrazioni» e poi riprendila.", cid))
                    d.commit()
                    return
            if not una("select 1 from campagne_destinatari where campagna_id=? and stato='in coda' limit 1", (cid,)):
                return _fine(c)
            d.execute("update campagne set prossimo=? where id=? and stato='in corso'",
                      ((datetime.now() + timedelta(seconds=c["pausa"])).isoformat(timespec="seconds"), cid))
            d.commit()
            if not _attendi(cid, c["pausa"]):
                return
            d.execute("update campagne set prossimo=null where id=?", (cid,))
            d.commit()


def _parti(cid):
    base = _base()
    if SINCRONO:
        g.campagne_base = base
        return _lavora(cid)

    def giro():
        with app.app_context():
            g.campagne_base = base
            try:
                _lavora(cid)
            except Exception as e:  # il thread non deve morire in silenzio lasciando la campagna «in corso»
                try:
                    db().execute("update campagne set stato='in pausa', prossimo=null, nota=? where id=? and stato='in corso'",
                                 ("L'invio si è interrotto per un errore imprevisto (" + _riga(e, 160) + "). Puoi riprenderlo.", cid))
                    db().commit()
                except Exception:
                    pass
    threading.Thread(target=giro, daemon=True, name=f"campagna-{cid}").start()


def _ripresa():
    """All'avvio del server: niente riparte da solo. Le campagne rimaste «in corso» passano in pausa."""
    d = db()
    d.execute("update campagne_destinatari set stato='incerta', motivo=? where stato='in invio'",
              ("Il server si è fermato proprio mentre questa mail partiva: non si sa se è arrivata, quindi non viene rimandata.",))
    d.execute("update campagne set stato='in pausa', prossimo=null, nota=? where stato='in corso'",
              ("Il server è ripartito mentre la campagna era in corso. Niente riparte da solo: riprendila quando vuoi, continua da dove era arrivata.",))
    d.commit()


@bp.before_app_request
def _al_primo_giro():
    if not PRONTO["fatto"]:
        with _L:
            if not PRONTO["fatto"]:
                PRONTO["fatto"] = True
                try:
                    _ripresa()
                except Exception:
                    pass


def _durata(n, lotto, pausa):
    return max(0, math.ceil(n / max(1, lotto)) - 1) * pausa


@bp.route("/api/campagne/<int:cid>/avvia", methods=["POST"])
@solo_team
def api_avvia(cid):
    """Senza `conferma` dice soltanto a quanti andrebbe e da quale casella. Con `conferma` e lo stesso `numero` parte."""
    c, j = _campagna(cid), _json()
    if not c:
        return errore("Questa campagna non c'è più.", 404)
    if c["stato"] != "bozza":
        return errore("Questa campagna è già partita: non si manda due volte. Se vuoi rimandarla ad altri, duplicala.", 409)
    if not c["corpo"].strip():
        return errore("Manca il testo della mail: scrivilo e salva prima di mandarla.")
    posta = _posta()
    p = _pubblico(_fuori(c)["filtri"])
    numero = len(p["persone"])
    if j.get("conferma") is not True:
        return jsonify(riepilogo=dict(**_riepilogo(p), mittente=posta["mittente"], posta_pronta=posta["pronta"], oggetto=c["oggetto"],
                                      lotto=c["lotto"], pausa=c["pausa"], durata=_durata(numero, c["lotto"], c["pausa"])))
    if not posta["pronta"]:
        return errore("La posta non è ancora collegata: un amministratore la imposta in «Integrazioni», nella scheda «Posta (SMTP)».", 409)
    if not numero:
        return errore("Con questi filtri non c'è nessuno a cui scrivere: nessun contatto con una mail valida e non disiscritto.")
    if str(j.get("numero")) != str(numero):
        return errore(f"Nel frattempo il numero dei destinatari è cambiato: adesso sono {numero}. Ricontrolla e conferma di nuovo.", 409)
    d = db()
    if d.execute("update campagne set stato='in corso', totale=?, avviata=?, avviata_da=?, mittente=?, nota=null where id=? and stato='bozza'",
                 (numero, ora(), g.utente["nome"], posta["mittente"], cid)).rowcount != 1:
        d.commit()
        return errore("Questa campagna è già partita.", 409)
    for x, stato, motivo in [(x, "in coda", None) for x in p["persone"]] + [(x, "saltata", "disiscritto") for x in p["saltati"]]:
        d.execute("insert or ignore into campagne_destinatari(campagna_id, contatto_id, email, nome, cognome, stato, motivo, quando, gettone) values(?,?,?,?,?,?,?,?,?)",
                  (cid, x["id"], x["email"], x["nome"] or "", x["cognome"] or "", stato, motivo, ora() if motivo else None, secrets.token_urlsafe(24)))
    d.commit()
    registro("campagna avviata", f"«{c['oggetto'][:80]}» a {numero} destinatari dalla casella {posta['mittente']}")
    _parti(cid)
    return jsonify(ok=True, campagna=_fuori(_campagna(cid)))


@bp.route("/api/campagne/<int:cid>/<comando>", methods=["POST"])
@solo_team
def api_comando(cid, comando):
    c, d = _campagna(cid), db()
    if not c:
        return errore("Questa campagna non c'è più.", 404)
    if comando == "pausa":
        if d.execute("update campagne set stato='in pausa', prossimo=null, nota=? where id=? and stato='in corso'",
                     (f"Messa in pausa da {g.utente['nome']}.", cid)).rowcount != 1:
            d.commit()
            return errore("Si può mettere in pausa solo una campagna in corso.", 409)
        d.commit()
        registro("campagna in pausa", f"«{c['oggetto'][:80]}»")
    elif comando == "riprendi":
        if not _posta()["pronta"]:
            return errore("La posta non è collegata: impostala in «Integrazioni» prima di riprendere.", 409)
        if d.execute("update campagne set stato='in corso', nota=null where id=? and stato='in pausa'", (cid,)).rowcount != 1:
            d.commit()
            return errore("Si può riprendere solo una campagna in pausa.", 409)
        d.commit()
        registro("campagna ripresa", f"«{c['oggetto'][:80]}»")
        _parti(cid)
    elif comando == "ferma":
        if d.execute("update campagne set stato='fermata', prossimo=null, finita=?, nota=? where id=? and stato in ('in corso','in pausa')",
                     (ora(), f"Fermata da {g.utente['nome']}: le mail non ancora partite non partiranno.", cid)).rowcount != 1:
            d.commit()
            return errore("Si può fermare solo una campagna in corso o in pausa.", 409)
        d.commit()
        n = _conti(cid)
        registro("campagna fermata", f"«{c['oggetto'][:80]}»: {n['inviata']} inviate, {n['in coda']} mai partite")
    elif comando == "riprova":
        if c["stato"] != "in pausa":
            return errore("Per riprovare le mail andate in errore la campagna deve essere in pausa.", 409)
        n = d.execute("update campagne_destinatari set stato='in coda', motivo=null, quando=null where campagna_id=? and stato='errore'", (cid,)).rowcount
        d.commit()
        return jsonify(ok=True, rimesse=n, campagna=_fuori(_campagna(cid)))
    else:
        return errore("Comando sconosciuto.", 404)
    return jsonify(ok=True, campagna=_fuori(_campagna(cid)))


# ---------------------------------------------------------------- segmenti

def _segmenti():
    out = righe("select * from campagne_segmenti order by nome collate nocase")
    for s in out:
        try:
            s["filtri"] = _pulisci_filtri(json.loads(s["filtri"]))
        except ValueError:
            s["filtri"] = _pulisci_filtri({})
    return out


@bp.route("/api/campagne/segmenti", methods=["POST"])
@solo_team
def api_segmento():
    j = _json()
    nome = _riga(j.get("nome"), 60)
    if len(nome) < 2:
        return errore("Dai un nome al segmento, così lo ritrovi: per esempio «Infermieri iscritti».")
    filtri = json.dumps(_pulisci_filtri(j.get("filtri")))
    gia = una("select id from campagne_segmenti where nome=? collate nocase", (nome,))
    if gia:
        db().execute("update campagne_segmenti set filtri=? where id=?", (filtri, gia["id"]))
    else:
        db().execute("insert into campagne_segmenti(nome, filtri, creato, creato_da) values(?,?,?,?)", (nome, filtri, ora(), g.utente["nome"]))
    db().commit()
    return jsonify(ok=True, aggiornato=bool(gia), segmenti=_segmenti())


@bp.route("/api/campagne/segmenti/<int:sid>", methods=["DELETE"])
@solo_team
def api_segmento_via(sid):
    db().execute("delete from campagne_segmenti where id=?", (sid,))
    db().commit()
    return jsonify(ok=True, segmenti=_segmenti())


# ---------------------------------------------------------------- disiscritti

def _disiscritti():
    return righe("select d.email, d.quando, d.origine, d.chi, d.nota, c.oggetto campagna from campagne_disiscritti d "
                 "left join campagne c on c.id=d.campagna_id order by d.quando desc, d.email limit 2000")


@bp.route("/api/campagne/disiscritti")
@solo_team
def api_disiscritti():
    return jsonify(disiscritti=_disiscritti())


@bp.route("/api/campagne/disiscritti", methods=["POST"])
@solo_team
def api_disiscrivi():
    j = _json()
    email = _norm(j.get("email"))[:120]
    if not EMAIL.fullmatch(email):
        return errore("Scrivi una mail valida, per esempio nome@esempio.it.")
    if disiscritto(email):
        return errore("Questo indirizzo è già fra i disiscritti.", 409)
    db().execute("insert into campagne_disiscritti(email, quando, origine, chi, nota) values(?,?,?,?,?)",
                 (email, ora(), "team", g.utente["nome"], _riga(j.get("nota"), 200)))
    db().commit()
    registro("campagne: indirizzo disiscritto a mano", email)
    return jsonify(ok=True, disiscritti=_disiscritti())


@bp.route("/api/campagne/disiscritti/togli", methods=["POST"])
@solo_team
def api_riammetti():
    email = _norm(_json().get("email"))
    r = una("select origine from campagne_disiscritti where email=?", (email,))
    if not r:
        return errore("Questo indirizzo non è fra i disiscritti.", 404)
    if r["origine"] != "team":
        return errore("Questa persona si è disiscritta da sola: solo lei può cambiare idea, dal link che trova nelle mail ricevute.", 403)
    db().execute("delete from campagne_disiscritti where email=? and origine='team'", (email,))
    db().commit()
    registro("campagne: indirizzo riammesso", email)
    return jsonify(ok=True, disiscritti=_disiscritti())


PAGINA_DIS = """<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Disiscrizione — {{ sede }}</title>
<link rel="stylesheet" href="/static/app.css">
<style>
body.cd{display:grid;place-items:center;padding:24px 16px;min-height:100%;height:auto;font-size:16px;background:linear-gradient(180deg,var(--verde2),var(--bg) 60%)}
.cd-s{width:min(480px,100%)}.cd-sede{display:flex;gap:10px;align-items:center;margin:0 0 16px;font-weight:700}
.cd-sede i{width:34px;height:34px;border-radius:10px;display:grid;place-items:center;background:var(--verde);color:var(--card);font-style:normal;font-weight:800}
.cd-c{background:var(--card);border:1px solid var(--bordo);border-radius:22px;padding:28px 24px;box-shadow:var(--ombra)}
.cd-c h1{font-size:25px;letter-spacing:-.02em;margin-bottom:10px}.cd-c p{margin:0 0 14px;color:var(--mut);overflow-wrap:anywhere}.cd-c p b{color:var(--ink)}
.cd-c .b{width:100%;justify-content:center;padding:14px 16px;font-size:16.5px;border-radius:13px;white-space:normal;text-align:center}
.cd-c form+form{margin-top:10px}.cd-c small{display:block;margin-top:14px;font-size:13px}
</style>
<link rel="stylesheet" href="/tema.css">
</head>
<body class="cd">
<main class="cd-s">
  <p class="cd-sede"><i aria-hidden="true">{{ sede[:1] }}</i>{{ sede }}</p>
  <div class="cd-c" role="{{ 'status' if stato in ('fatto', 'riattivato') else 'main' }}">
  {% if stato == 'chiedi' %}
    <h1>Non vuoi più ricevere le nostre mail?</h1>
    <p>Confermando, <b>{{ sede }}</b> non manderà più comunicazioni via mail a <b>{{ email }}</b>.</p>
    <form method="post"><button class="b p">Sì, non scrivetemi più</button></form>
    <small class="mut">Se sei arrivato qui per sbaglio, chiudi questa pagina: non cambia niente.</small>
  {% elif stato == 'fatto' %}
    <h1>Fatto: non ti scriveremo più</h1>
    <p>L’indirizzo <b>{{ email }}</b> è stato tolto dalle comunicazioni via mail di {{ sede }}.</p>
    <form method="post"><input type="hidden" name="azione" value="riattiva"><button class="b">Ho cambiato idea: scrivetemi ancora</button></form>
  {% elif stato == 'gia' %}
    <h1>Sei già fuori dall’elenco</h1>
    <p>All’indirizzo <b>{{ email }}</b> non mandiamo più comunicazioni via mail.</p>
    <form method="post"><input type="hidden" name="azione" value="riattiva"><button class="b">Ho cambiato idea: scrivetemi ancora</button></form>
  {% elif stato == 'riattivato' %}
    <h1>Bentornato</h1>
    <p>L’indirizzo <b>{{ email }}</b> riceverà di nuovo le comunicazioni di {{ sede }}. Puoi disiscriverti quando vuoi dallo stesso link.</p>
  {% elif stato == 'prova' %}
    <h1>Questa era una mail di prova</h1>
    <p>Nelle mail vere, qui ogni persona trova il suo link personale per non ricevere più comunicazioni.</p>
  {% elif stato == 'troppi' %}
    <h1>Un momento</h1>
    <p>Da questo collegamento sono arrivate molte richieste in poco tempo. Riprova fra qualche minuto.</p>
  {% else %}
    <h1>Link non valido</h1>
    <p>Questo link di disiscrizione non è completo o non esiste. Apri il link dall’ultima mail che hai ricevuto, oppure scrivi alla sede.</p>
  {% endif %}
  </div>
</main>
</body>
</html>
"""


def _pagina_dis(stato, codice=200, email=""):
    return render_template_string(PAGINA_DIS, stato=stato, email=email, sede=nucleo.imp("nome_sede")), codice


@bp.route("/disiscrivi/<gettone>", methods=["GET", "POST"])
def disiscrivi(gettone):
    """Pagina pubblica. Il GET mostra soltanto (così i filtri antispam che aprono i link non disiscrivono nessuno); il POST conferma."""
    if gettone == "prova":
        return _pagina_dis("prova")
    ip = nucleo.ip_cliente()
    if nucleo.troppi(TENTATIVI, ip, *LIMITE_DIS):
        return _pagina_dis("troppi", 429)
    r = re.fullmatch(r"[A-Za-z0-9_-]{24,64}", gettone) and una("select campagna_id, email from campagne_destinatari where gettone=?", (gettone,))
    if not r:
        TENTATIVI.setdefault(ip, []).append(time.time())
        return _pagina_dis("assente", 404)
    email, d = r["email"], db()
    fuori = disiscritto(email)
    if request.method == "GET":
        return _pagina_dis("gia" if fuori else "chiedi", email=email)
    if request.form.get("azione") == "riattiva":
        d.execute("delete from campagne_disiscritti where email=?", (email,))
        d.commit()
        return _pagina_dis("riattivato", email=email)
    if not fuori:
        d.execute("insert or ignore into campagne_disiscritti(email, quando, origine, campagna_id) values(?,?,'persona',?)", (email, ora(), r["campagna_id"]))
        d.commit()
    return _pagina_dis("fatto", email=email)


# ---------------------------------------------------------------- cruscotto

@riquadro
def _riquadri():
    primo = oggi()[:8] + "01"
    mese = una("select count(*) n from campagne where stato='finita' and finita >= ?", (primo,))["n"]
    mail = una("select count(*) n from campagne_destinatari where stato='inviata' and quando >= ?", (primo,))["n"]
    fuori = una("select count(*) n from campagne_disiscritti")["n"]
    return [dict(titolo="Campagne inviate nel mese", valore=mese, nota=f"{mail} mail consegnate al server" if mail else "", vista="campagne"),
            dict(titolo="Disiscritti", valore=fuori, nota="indirizzi a cui non si scrive più", vista="campagne/disiscritti")]
