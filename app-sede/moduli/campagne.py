"""Campagne: mail a gruppi di contatti, costruite con un editor a blocchi e spedite da SendFox oppure dalla posta della sede.

Regole di questo file:
- la mail è un «documento»: uno stile (colori, carattere, angoli, sfondo) e una lista di blocchi (intestazione, titolo,
  testo, immagine, bottone, due colonne, riquadro, citazione, elenco, data e luogo, divisore, spazio, firma, piè di pagina).
  L'HTML lo scrive SOLO il server, in _mail(): tabelle, stili in linea, 600 px, si adatta al telefono. L'utente non scrive
  mai HTML: ogni testo passa da escape, i link valgono solo se sono https, mailto o tel, le immagini sono solo quelle
  caricate qui (ridimensionate, con nome a caso) e servite dalla rotta pubblica /campagne/img/<nome>;
- le campagne vecchie (solo «corpo» di testo) si aprono lo stesso: diventano blocchi alla prima apertura (_da_vecchio);
- ogni campagna ha un canale:
    «sendfox»  la mail parte da SendFox, verso liste di SendFox (con etichette da includere o escludere) oppure verso un
               pubblico scelto con i filtri di qui, copiato prima in una lista dedicata. Passi: bozza su SendFox -> prova ai
               soli indirizzi scritti dal team -> riepilogo e conferma -> invio subito o a data e ora. Il link per
               disiscriversi è {{unsubscribe_url}} di SendFox (la loro API lo pretende): il nostro /disiscrivi non c'è.
               I nostri disiscritti vengono prima disiscritti anche su SendFox; chi si disiscrive là torna qui con origine
               «sendfox». Aperture, clic, rimbalzi e link più cliccati si leggono da SendFox con «Aggiorna».
               L'id di SendFox è salvato PRIMA di chiedere l'invio, e l'invio si chiede una volta sola: se l'esito è
               incerto la campagna resta «da verificare» e si legge lo stato, non si rimanda;
    «posta»    la casella SMTP impostata in «Integrazioni»: invio a piccoli gruppi con pausa, link personale
               /disiscrivi/<gettone>, nessun pixel e nessun link tracciato. Lo stato è tutto nel database: pausa, ripresa,
               stop; dopo un riavvio niente riparte da solo; una mail «in invio» al momento di una caduta resta «incerta»;
- si scrive solo a chi ha una mail e non si è disiscritto; niente parte senza una conferma in due passi;
- il token di SendFox non passa mai da qui: tutte le chiamate stanno in moduli/integrazioni.py (sf_chiama), la posta
  passa da _consegna(). Nelle prove si sostituiscono quelle;
- evento «campagna_inviata» quando una campagna arriva in fondo, con il campo `canale` («posta» o «sendfox»).
"""
import hashlib
import io
import json
import math
import os
import re
import secrets
import threading
import time
from datetime import date, datetime, timedelta, timezone
from email.headerregistry import Address
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from urllib.parse import urlsplit

from flask import Blueprint, g, has_app_context, jsonify, render_template_string, request, send_file
from markupsafe import escape

import nucleo
from nucleo import FILE, app, db, errore, evento, innesco, oggi, ora, registro, righe, riquadro, schema, solo_team, testo, una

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
create table if not exists campagne_modelli(id integer primary key, nome text not null, documento text not null, creato text not null, creato_da text);
create table if not exists campagne_immagini(nome text primary key, larghezza int not null, altezza int not null, peso int not null,
  creato text not null, creato_da text);
create table if not exists campagne_sf_allineati(email text primary key, quando text not null, noto int not null default 1);
""")

# Colonne aggiunte dopo la prima versione: nomi fissi scritti qui, mai dall'utente (vedi _pronto()).
AGGIUNTE = [("documento", "text not null default ''"), ("canale", "text not null default 'posta'"), ("sf_id", "int"),
            ("sf_pubblico", "text not null default 'liste'"), ("sf_liste", "text not null default '[]'"),
            ("sf_etichette", "text not null default '[]'"), ("sf_escludi", "text not null default '[]'"),
            ("sf_escludi_liste", "text not null default '[]'"), ("sf_lista", "int"), ("sf_lavoro", "int"), ("sf_impronta", "text"),
            ("sf_mittente_nome", "text not null default ''"), ("sf_mittente_email", "text not null default ''"),
            ("sf_rispondi", "text not null default ''"), ("sf_stato", "text"), ("sf_numeri", "text"), ("sf_letto", "text"),
            ("sf_riepilogo", "text"), ("programmata", "text")]

innesco("campagna_inviata", "Una campagna di mail è arrivata in fondo", ["campagna", "canale"])

EMAIL = re.compile(r"[^@\s<>,;:\"'()\[\]\\]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
DATA = re.compile(r"\d{4}-\d{2}-\d{2}")
ESA = re.compile(r"#[0-9a-fA-F]{6}")
LINK = re.compile(r"\[([^\]\n]{1,200})\]\((https://[^\s()<>\"'\\]{4,500})\)")
LINK_RICCO = re.compile(r"\[([^\]\n]{1,200})\]\(([^\s()<>\"'\\]{1,500})\)")
IMG = re.compile(r"[A-Za-z0-9_-]{22,40}\.(?:png|jpg|gif)")
SEGNO = re.compile(r"( ?)(\{nome\}|\{cognome\}|\{\{\s*contact\.(first_name|last_name|email)\s*(?:\|([^{}|]*))?\}\})")
STATI = {"bozza": "Bozza", "in corso": "In corso", "in pausa": "In pausa", "fermata": "Fermata", "finita": "Inviata",
         "programmata": "Programmata", "incerta": "Da verificare"}
ESITI = {"in coda": "In attesa", "in invio": "In partenza", "inviata": "Inviata", "errore": "Errore", "saltata": "Saltata", "incerta": "Incerta"}
CANALI = {"sendfox": "SendFox", "posta": "Posta della sede"}
LOTTO, PAUSA = 20, 30            # mail per gruppo e secondi di pausa: valori proposti, ogni campagna può cambiarli
ERRORI_DI_FILA = 5               # dopo tanti errori uno dietro l'altro la campagna si mette in pausa da sola
LIMITE_DIS = (40, 600)           # aperture della pagina di disiscrizione per IP in dieci minuti
LIMITE_IMG = (60, 600)           # immagini inesistenti chieste dallo stesso IP in dieci minuti
PESO_MAX = 100_000               # oltre questo peso dell'HTML alcuni programmi (Gmail) tagliano la mail
IMG_LATO, IMG_BYTE, IMG_PIXEL = 1200, 8 * 1024 * 1024, 40_000_000
ALLINEA_PER_GIRO = 15            # disiscritti nostri mandati a SendFox per ogni chiamata di «prepara»
SINCRONO = False                 # le prove lo mettono a True: l'invio gira subito, senza thread
TENTATIVI, TENTATIVI_IMG, LUCCHETTI, PRONTO = {}, {}, {}, {"fatto": False}
_L = threading.RLock()
CARTELLA_IMG = os.path.join(FILE, "campagne")


def _pronto():
    """Aggiunge alla tabella campagne le colonne nate dopo (una volta per processo)."""
    if app.config.get("CAMPAGNE_COLONNE"):
        return
    with _L:
        if app.config.get("CAMPAGNE_COLONNE"):
            return
        d = db()
        ci_sono = [r[1] for r in d.execute("pragma table_info(campagne)")]
        for colonna, tipo in AGGIUNTE:
            if colonna not in ci_sono:
                d.execute(f"alter table campagne add column {colonna} {tipo}")
        d.commit()
        app.config["CAMPAGNE_COLONNE"] = True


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


def _link_ok(v):
    """Un indirizzo che può stare in un link della mail: https://…, mailto:nome@dominio, tel:+39…  Altrimenti ''."""
    v = str(v or "").strip()
    if v.lower().startswith("mailto:"):
        m = v[7:].strip()
        return "mailto:" + m if EMAIL.fullmatch(m) and len(m) <= 120 else ""
    if v.lower().startswith("tel:"):
        n = re.sub(r"[ .\-()/]", "", v[4:])
        return "tel:" + n if re.fullmatch(r"\+?[0-9]{5,16}", n) else ""
    return _https(v)


def _link_comodo(v):
    """Come _link_ok, ma aiuta chi scrive: «www.sito.it» diventa https://, una mail diventa mailto:, un numero tel:."""
    v = str(v or "").strip()[:500]
    if not v or _link_ok(v):
        return _link_ok(v)
    if EMAIL.fullmatch(v):
        return _link_ok("mailto:" + v)
    if re.fullmatch(r"\+?[0-9][0-9 .\-/]{5,18}", v):
        return _link_ok("tel:" + v)
    if not re.match(r"[A-Za-z][A-Za-z0-9+.\-]*:", v) and re.match(r"[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+(/|$|\?)", v):
        return _https("https://" + v)
    return ""


def _contesto(f):
    """Per le funzioni che altri moduli chiamano: funzionano anche fuori da una richiesta."""
    def w(*a, **k):
        if has_app_context():
            return f(*a, **k)
        with app.app_context():
            return f(*a, **k)
    w.__name__, w.__doc__ = f.__name__, f.__doc__
    return w


def _lista_json(v, n=60):
    try:
        v = json.loads(v) if isinstance(v, str) else v
    except ValueError:
        v = []
    return [int(x) for x in (v if isinstance(v, list) else [])[:n] if str(x).isdigit() and int(x) > 0]


# ---------------------------------------------------------------- per gli altri moduli

@_contesto
def disiscritto(email):
    """True se questo indirizzo ha chiesto di non ricevere più mail (maiuscole e spazi non contano)."""
    return bool(una("select 1 from campagne_disiscritti where email=?", (_norm(email),)))


@_contesto
def campagne_di(contatto_id, limite=30):
    """Le campagne mandate a un contatto dalla posta della sede, dalla più recente: lista di dict(campagna_id, oggetto,
    esito, quando). esito: inviata, errore, saltata (disiscritto), incerta, in coda. Quelle partite da SendFox non hanno
    righe per persona: chi le ha ricevute lo sa SendFox."""
    return righe("select d.campagna_id, c.oggetto, d.stato esito, coalesce(d.quando, c.avviata) quando, d.motivo "
                 "from campagne_destinatari d join campagne c on c.id=d.campagna_id where d.contatto_id=? order by d.id desc limit ?",
                 (contatto_id, limite))


# ---------------------------------------------------------------- la posta e SendFox

def _posta():
    """Com'è messa la casella: pronta sì/no e da quale indirizzo partono le mail. Nessun segreto."""
    try:
        from moduli import integrazioni
        c = integrazioni._conf_posta()
        return dict(pronta=bool(c["host"] and c["mittente"]), mittente=c["mittente"], server=c["host"])
    except Exception:
        return dict(pronta=False, mittente="", server="")


def _consegna(messaggio):
    """La sola funzione che spedisce davvero dalla posta della sede: apre la sessione SMTP di «Integrazioni» e consegna
    un messaggio. Se non parte solleva un'eccezione con una frase da mostrare."""
    from moduli import integrazioni
    integrazioni._con_posta(lambda s, _c: s.send_message(messaggio))


def _dormi(secondi):
    time.sleep(secondi)


def _sf():
    """Il modulo delle integrazioni: tutte le chiamate a SendFox passano dalle sue funzioni sendfox_*."""
    from moduli import integrazioni
    return integrazioni


def _sf_pronto():
    try:
        return bool(_sf().sendfox_pronto())
    except Exception:
        return False


# ---------------------------------------------------------------- colori e stile della mail

INK, INK2, MUT, BORDO, VELO = "#16211c", "#2c3833", "#5f6b65", "#e2e7e4", "#f6f8f7"
CARATTERI = {
    "classico": ("Classico: titoli con le grazie, testo lineare", "Georgia,Times New Roman,Times,serif", "Helvetica Neue,Helvetica,Arial,sans-serif"),
    "moderno": ("Moderno: tutto lineare", "Helvetica Neue,Helvetica,Arial,sans-serif", "Helvetica Neue,Helvetica,Arial,sans-serif"),
    "elegante": ("Elegante: tutto con le grazie", "Georgia,Times New Roman,Times,serif", "Georgia,Times New Roman,Times,serif"),
    "tondo": ("Amichevole: Trebuchet", "Trebuchet MS,Tahoma,Arial,sans-serif", "Trebuchet MS,Tahoma,Arial,sans-serif"),
    "largo": ("Leggibile: Verdana", "Verdana,Geneva,Arial,sans-serif", "Verdana,Geneva,Arial,sans-serif"),
}
ANGOLI = {"morbidi": ("Morbidi", 12), "tondi": ("Molto tondi", 20), "dritti": ("Dritti", 0)}
SFONDI = {"chiaro": ("Grigio chiarissimo", "#f2f4f3"), "caldo": ("Avorio", "#f6f2ea"), "tinta": ("Una punta del colore principale", ""),
          "bianco": ("Bianco", "#ffffff")}
GIORNI = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def _mescola(a, b, quanto):
    """Colore fatto da `quanto` di a e il resto di b."""
    x, y = _rgb(a), _rgb(b)
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(x[i] * quanto + y[i] * (1 - quanto)))) for i in range(3))


def _luce(h):
    def f(x):
        x /= 255
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    r, v, b = _rgb(h)
    return 0.2126 * f(r) + 0.7152 * f(v) + 0.0722 * f(b)


def _contrasto(a, b):
    x, y = sorted((_luce(a), _luce(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def _sopra(h):
    """Il colore del testo scritto sopra un fondo colorato."""
    return "#ffffff" if _contrasto(h, "#ffffff") >= 3 else INK


def _leggibile(h):
    """Lo stesso colore, scurito quanto basta per leggerlo come testo su fondo bianco."""
    for _ in range(10):
        if _contrasto(h, "#ffffff") >= 4.5:
            break
        h = _mescola(h, "#000000", 0.86)
    return h


def _colore():
    v = nucleo.imp("colore_principale").strip()
    return v.lower() if ESA.fullmatch(v) else "#0f6b4a"


def _accento():
    v = nucleo.imp("colore_accento").strip()
    return v.lower() if ESA.fullmatch(v) else "#e0a526"


def _pulisci_stile(j):
    j = j if isinstance(j, dict) else {}
    esa = lambda v: str(v).lower() if ESA.fullmatch(str(v or "")) else ""
    return dict(principale=esa(j.get("principale")), accento=esa(j.get("accento")),
                carattere=j.get("carattere") if j.get("carattere") in CARATTERI else "classico",
                angoli=j.get("angoli") if j.get("angoli") in ANGOLI else "morbidi",
                sfondo=j.get("sfondo") if j.get("sfondo") in SFONDI else "chiaro")


def _tema(stile):
    """Tutti i colori e i caratteri che servono a disegnare la mail, ricavati dallo stile."""
    s = _pulisci_stile(stile)
    p, a = s["principale"] or _colore(), s["accento"] or _accento()
    _n, ft, fc = CARATTERI[s["carattere"]]
    r = ANGOLI[s["angoli"]][1]
    return dict(p=p, a=a, pt=_leggibile(p), at=_leggibile(a), sp=_sopra(p), sa=_sopra(a), p1=_mescola(p, "#ffffff", 0.08), p2=_mescola(p, "#ffffff", 0.16),
                a1=_mescola(a, "#ffffff", 0.14), sfondo=SFONDI[s["sfondo"]][1] or _mescola(p, "#ffffff", 0.07), ft=ft, fc=fc, r=r, rb=min(r, 10), rq=min(r, 14))


# ---------------------------------------------------------------- i blocchi: che cosa sono e quali campi hanno
#
# Da questa tabella nascono tre cose: il controllo di ciò che arriva (_pulisci_doc), i moduli dell'editor (il frontend
# la riceve da /api/campagne/editor) e i valori di partenza di un blocco nuovo. Tipi di campo: riga, lungo, ricco
# (grassetto, corsivo, link, elenchi), link, scelta, img, numero, data, ora, voci (righe ripetute con i loro campi).

def K(k, tipo, etichetta, **altro):
    return dict(k=k, tipo=tipo, etichetta=etichetta, **altro)


AL = [("sinistra", "A sinistra"), ("centro", "Al centro")]
TONI = [("principale", "Colore principale"), ("accento", "Colore d'accento"), ("neutro", "Grigio chiaro")]
SOCIAL = [("facebook", "Facebook"), ("instagram", "Instagram"), ("youtube", "YouTube"), ("telegram", "Telegram"), ("whatsapp", "WhatsApp"),
          ("linkedin", "LinkedIn"), ("x", "X")]
TIPI = {
    "intestazione": dict(nome="Intestazione", aiuto="Il nome o il logo della sede, in cima alla mail.", campi=[
        K("logo", "img", "Logo (facoltativo)"), K("nome", "riga", "Nome", max=80, segna="Vuoto = il nome della sede"),
        K("motto", "riga", "Riga sotto il nome", max=90), K("etichetta", "riga", "Etichetta (per esempio: Comunicato)", max=30),
        K("fondo", "scelta", "Sfondo", scelte=[("bianco", "Bianco"), ("tinta", "Tinta chiara"), ("colore", "Colore pieno")], pred="bianco"),
        K("allinea", "scelta", "Posizione", scelte=AL, pred="sinistra")]),
    "titolo": dict(nome="Titolo", aiuto="Un titolo, con sopra (se vuoi) una parola piccola che dice di che si parla.", campi=[
        K("occhiello", "riga", "Parola sopra il titolo", max=50), K("testo", "riga", "Titolo", max=160, pred="Scrivi qui il titolo"),
        K("livello", "scelta", "Grandezza", scelte=[("1", "Grande"), ("2", "Medio"), ("3", "Piccolo")], pred="2"),
        K("allinea", "scelta", "Posizione", scelte=AL, pred="sinistra")]),
    "testo": dict(nome="Testo", aiuto="Paragrafi, con grassetto, corsivo, link ed elenchi.", campi=[
        K("testo", "ricco", "Testo", max=8000, pred="Scrivi qui il testo."),
        K("misura", "scelta", "Grandezza", scelte=[("normale", "Normale"), ("grande", "Grande (per l'apertura)"), ("piccolo", "Piccolo (per le note)")], pred="normale"),
        K("allinea", "scelta", "Posizione", scelte=AL, pred="sinistra")]),
    "immagine": dict(nome="Immagine", aiuto="Una foto o una grafica caricata da te.", campi=[
        K("img", "img", "Immagine"), K("alt", "riga", "Descrizione per chi non vede l'immagine", max=160),
        K("larga", "scelta", "Larghezza", scelte=[("normale", "Dentro i margini"), ("piena", "Da bordo a bordo"), ("media", "Media, al centro"), ("piccola", "Piccola, al centro")], pred="normale"),
        K("didascalia", "riga", "Didascalia", max=160), K("link", "link", "Link dell'immagine (facoltativo)")]),
    "bottone": dict(nome="Bottone", aiuto="Un bottone che porta a una pagina.", campi=[
        K("testo", "riga", "Scritta", max=60, pred="Scrivi qui la scritta"), K("link", "link", "Dove porta"),
        K("colore", "scelta", "Colore", scelte=[("principale", "Principale"), ("accento", "D'accento")], pred="principale"),
        K("aspetto", "scelta", "Aspetto", scelte=[("pieno", "Pieno"), ("contorno", "Solo contorno")], pred="pieno"),
        K("allinea", "scelta", "Posizione", scelte=AL + [("largo", "Largo quanto la mail")], pred="sinistra")]),
    "colonne": dict(nome="Due colonne", aiuto="Due cose affiancate; sul telefono vanno una sotto l'altra.", campi=[
        K("aspetto", "scelta", "Aspetto", scelte=[("semplici", "Semplici"), ("riquadri", "In due riquadri")], pred="semplici"),
        K("a_img", "img", "Immagine", gruppo="Colonna di sinistra"), K("a_alt", "riga", "Descrizione dell'immagine", max=160),
        K("a_titolo", "riga", "Titolo", max=120, pred="Scrivi qui il primo titolo"), K("a_testo", "ricco", "Testo", max=2000, pred="Scrivi qui il testo."),
        K("a_link_testo", "riga", "Scritta del link", max=60), K("a_link", "link", "Dove porta"),
        K("b_img", "img", "Immagine", gruppo="Colonna di destra"), K("b_alt", "riga", "Descrizione dell'immagine", max=160),
        K("b_titolo", "riga", "Titolo", max=120, pred="Scrivi qui il secondo titolo"), K("b_testo", "ricco", "Testo", max=2000, pred="Scrivi qui il testo."),
        K("b_link_testo", "riga", "Scritta del link", max=60), K("b_link", "link", "Dove porta")]),
    "evidenza": dict(nome="Riquadro in evidenza", aiuto="Un riquadro colorato per ciò che non deve sfuggire.", campi=[
        K("titolo", "riga", "Titolo", max=120, pred="Scrivi qui il titolo"), K("testo", "ricco", "Testo", max=3000, pred="Scrivi qui la cosa da ricordare."),
        K("tono", "scelta", "Colore", scelte=TONI, pred="principale")]),
    "citazione": dict(nome="Citazione", aiuto="Una frase detta da qualcuno, con il nome.", campi=[
        K("testo", "lungo", "Frase", max=800, pred="Scrivi qui la frase."), K("autore", "riga", "Chi l'ha detta", max=80),
        K("ruolo", "riga", "Ruolo", max=100)]),
    "elenco": dict(nome="Elenco", aiuto="Punti numerati, con la spunta o con il pallino.", campi=[
        K("segno", "scelta", "Segno", scelte=[("numeri", "Numeri"), ("spunte", "Spunte"), ("punti", "Pallini")], pred="numeri"),
        K("voci", "voci", "Punti", max=12, campi=[K("titolo", "riga", "Titolo", max=120), K("testo", "lungo", "Testo", max=600)],
          pred=[dict(titolo="Scrivi qui il primo punto", testo=""), dict(titolo="Scrivi qui il secondo punto", testo="")])]),
    "evento": dict(nome="Data e luogo", aiuto="Quando e dove: per assemblee, incontri, corsi.", campi=[
        K("titolo", "riga", "Titolo (facoltativo)", max=120), K("data", "data", "Giorno"), K("ora", "ora", "Dalle"), K("ora_fine", "ora", "Alle"),
        K("luogo", "riga", "Luogo", max=120, pred="Scrivi qui il luogo"), K("indirizzo", "riga", "Indirizzo", max=160),
        K("nota", "riga", "Nota (per esempio: in presenza e in collegamento)", max=200),
        K("link_testo", "riga", "Scritta del link", max=60), K("link", "link", "Link (mappa o collegamento)")]),
    "divisore": dict(nome="Divisore", aiuto="Una riga che separa due parti.", campi=[
        K("aspetto", "scelta", "Aspetto", scelte=[("linea", "Linea sottile"), ("corta", "Trattino colorato"), ("punti", "Tre punti")], pred="linea")]),
    "spazio": dict(nome="Spazio", aiuto="Un po' di aria fra due blocchi.", campi=[
        K("altezza", "numero", "Altezza", min=8, max=72, passo=4, pred=24)]),
    "firma": dict(nome="Firma", aiuto="Il saluto e chi firma.", campi=[
        K("saluto", "riga", "Saluto", max=120, pred="Un caro saluto,"), K("foto", "img", "Foto (facoltativa)"),
        K("nome", "riga", "Nome", max=100, pred="Scrivi qui chi firma"), K("ruolo", "riga", "Ruolo", max=120)]),
    "piede": dict(nome="Piè di pagina", aiuto="I contatti della sede e i social. Il link per disiscriversi lo aggiungiamo noi, sempre.", campi=[
        K("nome", "riga", "Nome", max=100, segna="Vuoto = il nome della sede"), K("indirizzo", "riga", "Indirizzo", max=200),
        K("telefono", "riga", "Telefono", max=30), K("email", "riga", "Mail", max=120), K("sito", "link", "Sito"),
        *[K(k, "link", n, gruppo="Social" if k == "facebook" else "") for k, n in SOCIAL],
        K("allinea", "scelta", "Posizione", scelte=AL, pred="sinistra")]),
}
MAX_BLOCCHI = 60


def _pulisci_campo(c, v, immagini, errori, dove):
    t = c["tipo"]
    if t == "riga":
        return _riga(v, c.get("max", 200))
    if t in ("lungo", "ricco"):
        v = _lungo(v, c.get("max", 4000))
        if t == "ricco":
            for m in LINK_RICCO.finditer(v):
                if not _link_ok(m.group(2)):
                    errori.append(f"{dove}: il link «{m.group(2)[:60]}» non va bene. Un link deve cominciare con https://, mailto: o tel:.")
        return v
    if t == "link":
        v = str(v or "").strip()[:500]
        buono = _link_comodo(v)
        if v and not buono:
            errori.append(f"{dove}: «{_riga(v, 60)}» non è un link valido. Deve cominciare con https:// (oppure essere una mail o un numero di telefono).")
        return buono
    if t == "scelta":
        return str(v) if str(v) in [s[0] for s in c["scelte"]] else c.get("pred", c["scelte"][0][0])
    if t == "img":
        v = str(v or "")
        return v if IMG.fullmatch(v) and v in immagini else ""
    if t == "numero":
        try:
            return max(c["min"], min(c["max"], int(v)))
        except (TypeError, ValueError):
            return c.get("pred", c["min"])
    if t == "data":
        v = str(v or "")[:10]
        try:
            return date.fromisoformat(v).isoformat() if DATA.fullmatch(v) else ""
        except ValueError:
            return ""
    if t == "ora":
        v = str(v or "")[:5]
        return v if re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", v) else ""
    if t == "voci":
        out = []
        for x in (v if isinstance(v, list) else [])[:c.get("max", 12)]:
            x = x if isinstance(x, dict) else {}
            out.append({s["k"]: _pulisci_campo(s, x.get(s["k"]), immagini, errori, dove) for s in c["campi"]})
        return out
    return ""


def _nuovo(tipo):
    """Un blocco appena aggiunto, con i testi d'esempio («Scrivi qui…»)."""
    b = dict(tipo=tipo)
    for c in TIPI[tipo]["campi"]:
        b[c["k"]] = json.loads(json.dumps(c["pred"])) if "pred" in c else [] if c["tipo"] == "voci" else ""
    return b


def _nomi_immagini(j):
    """I nomi di immagine citati in un documento che esistono davvero: {nome: (larghezza, altezza)}."""
    nomi = set()
    for b in (j.get("blocchi") if isinstance(j, dict) and isinstance(j.get("blocchi"), list) else [])[:MAX_BLOCCHI]:
        if isinstance(b, dict):
            nomi |= {v for v in b.values() if isinstance(v, str) and IMG.fullmatch(v)}
    if not nomi:
        return {}
    nomi = sorted(nomi)[:200]
    return {r["nome"]: (r["larghezza"], r["altezza"]) for r in
            righe(f"select nome, larghezza, altezza from campagne_immagini where nome in ({','.join('?' * len(nomi))})", nomi)}


def _pulisci_doc(j):
    """Qualunque cosa arrivi -> (documento pulito, lista di frasi d'errore). Il documento pulito contiene solo tipi di
    blocco e campi conosciuti, testi senza caratteri di controllo, link ammessi, immagini che esistono."""
    j = j if isinstance(j, dict) else {}
    immagini, errori, blocchi = _nomi_immagini(j), [], []
    for n, b in enumerate((j.get("blocchi") if isinstance(j.get("blocchi"), list) else [])[:MAX_BLOCCHI]):
        if not isinstance(b, dict) or b.get("tipo") not in TIPI:
            continue
        tipo = TIPI[b["tipo"]]
        pulito = dict(tipo=b["tipo"])
        for c in tipo["campi"]:
            pulito[c["k"]] = _pulisci_campo(c, b.get(c["k"]), immagini, errori, f"Blocco {n + 1} ({tipo['nome']})")
        blocchi.append(pulito)
    return dict(stile=_pulisci_stile(j.get("stile")), blocchi=blocchi), errori


def _da_vecchio(c):
    """Una campagna di prima (solo testo, con «# titolo», «## sottotitolo», elenchi e un bottone) diventa blocchi."""
    blocchi, righe_testo = [_nuovo("intestazione")], []

    def chiudi():
        t = "\n".join(righe_testo).strip()
        if t:
            blocchi.append({**_nuovo("testo"), "testo": t})
        righe_testo.clear()
    for riga in str(c.get("corpo") or "").replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        r = riga.strip()
        if r.startswith("## ") and r[3:].strip():
            chiudi()
            blocchi.append({**_nuovo("titolo"), "testo": r[3:].strip()[:160], "livello": "3"})
        elif r.startswith("# ") and r[2:].strip():
            chiudi()
            blocchi.append({**_nuovo("titolo"), "testo": r[2:].strip()[:160], "livello": "2"})
        else:
            righe_testo.append(riga)
    chiudi()
    if _riga(c.get("bottone_testo"), 60) and _https(c.get("bottone_link")):
        blocchi.append({**_nuovo("bottone"), "testo": _riga(c.get("bottone_testo"), 60), "link": _https(c.get("bottone_link"))})
    return dict(stile=_pulisci_stile({"carattere": "moderno"}), blocchi=blocchi)


def _documento(c):
    """Il documento di una campagna: i suoi blocchi, oppure il testo vecchio convertito."""
    grezzo = c.get("documento")
    if isinstance(grezzo, dict):
        return grezzo
    if grezzo:
        try:
            j = json.loads(grezzo)
            if isinstance(j, dict) and j.get("blocchi"):
                return _pulisci_doc(j)[0]
        except ValueError:
            pass
    return _da_vecchio(c)


def _vuoto(doc):
    """True se nella mail non c'è niente da leggere (solo cornice)."""
    return not any(b["tipo"] not in ("intestazione", "piede", "spazio", "divisore") for b in doc["blocchi"])


# ---------------------------------------------------------------- dal documento alla mail (HTML + solo testo)

TAB = '<table role="presentation" cellpadding="0" cellspacing="0" border="0"'


def _e(v):
    return str(escape(v))


def _in_linea(t, html, tema):
    """Grassetto, corsivo e link dentro una riga. Tutto il resto, HTML compreso, resta testo."""
    def forma(pezzo):
        if not html:
            return re.sub(r"\*\*(.+?)\*\*|(?<![*\w])\*(?!\s)([^*\n]+?)(?<!\s)\*(?![*\w])", lambda m: m.group(1) or m.group(2), pezzo)
        pezzo = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", _e(pezzo))
        return re.sub(r"(?<![*\w])\*(?!\s)([^*\n]+?)(?<!\s)\*(?![*\w])", r"<em>\1</em>", pezzo)
    out, pos = [], 0
    for m in LINK_RICCO.finditer(t):
        indirizzo = _link_ok(m.group(2))
        if not indirizzo:
            continue
        out.append(forma(t[pos:m.start()]))
        if html:
            out.append(f'<a href="{_e(indirizzo)}" target="_blank" style="color:{tema["pt"]};text-decoration:underline">{forma(m.group(1))}</a>')
        else:
            out.append(f"{forma(m.group(1))} ({indirizzo.split(':', 1)[1] if indirizzo.startswith(('mailto:', 'tel:')) else indirizzo})")
        pos = m.end()
    out.append(forma(t[pos:]))
    return "".join(out)


def _ricco(t, tema, misura=16, colore=INK2, allinea="left", ultimo=0):
    """Testo con paragrafi ed elenchi -> (html, testo semplice). `ultimo`: margine sotto l'ultimo pezzo."""
    html, txt, par, voci, tipo = [], [], [], [], [None]
    base = f"font-family:{tema['fc']};font-size:{misura}px;line-height:1.65;color:{colore};text-align:{allinea}"

    def chiudi():
        if par:
            html.append(f'<p style="margin:0 0 14px;{base}">' + "<br>".join(_in_linea(r, True, tema) for r in par) + "</p>")
            txt.append("\n".join(_in_linea(r, False, tema) for r in par))
        if voci:
            el = "ol" if tipo[0] == "n" else "ul"
            html.append(f'<{el} style="margin:0 0 14px;padding:0 0 0 24px;{base}">' +
                        "".join(f'<li style="margin:0 0 6px;padding:0 0 0 2px">{_in_linea(v, True, tema)}</li>' for v in voci) + f"</{el}>")
            txt.append("\n".join((f"{i + 1}. " if tipo[0] == "n" else "- ") + _in_linea(v, False, tema) for i, v in enumerate(voci)))
        par.clear()
        voci.clear()
    for riga in str(t or "").replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        r = riga.strip()
        punto, numero = r.startswith("- ") and r[2:].strip(), re.match(r"\d{1,2}[.)]\s+(\S.*)", r)
        if punto or numero:
            nuovo = "p" if punto else "n"
            if par or (voci and tipo[0] != nuovo):
                chiudi()
            tipo[0] = nuovo
            voci.append(punto or numero.group(1).strip())
        elif not r:
            chiudi()
        else:
            if voci:
                chiudi()
            par.append(r)
    chiudi()
    if html:  # l'ultimo pezzo non spinge giù quello che viene dopo: lo spazio fra i blocchi lo decide _mail()
        html[-1] = html[-1].replace("margin:0 0 14px;", f"margin:0 0 {ultimo}px;", 1)
    return "".join(html), "\n\n".join(txt)


def _img(nome, immagini, base, largo, alt, stile="", link=""):
    """Il tag di un'immagine caricata qui, con misure vere e testo alternativo. '' se l'immagine non c'è."""
    if nome not in immagini:
        return ""
    w, h = immagini[nome]
    lw = min(w, largo)
    lh = max(1, round(h * lw / w))
    tag = (f'<img src="{_e(base)}/campagne/img/{_e(nome)}" width="{lw}" height="{lh}" alt="{_e(alt)}" '
           f'style="display:block;width:100%;max-width:{lw}px;height:auto;border:0;outline:none;text-decoration:none;{stile}">')
    return f'<a href="{_e(link)}" target="_blank" style="text-decoration:none">{tag}</a>' if link else tag


def _bottone(scritta, link, tema, colore="principale", aspetto="pieno", allinea="sinistra", piccolo=False):
    """Bottone che regge anche Outlook: una cella colorata e un link con i bordi dello stesso colore (niente immagini,
    niente VML): i bordi fanno da margine interno anche dove il padding dei link viene ignorato."""
    fondo, sopra = (tema["a"], tema["sa"]) if colore == "accento" else (tema["p"], tema["sp"])
    if aspetto == "contorno":
        bordo_cella, fondo_cella, colore_testo = (tema["at"] if colore == "accento" else tema["pt"]), "#ffffff", (tema["at"] if colore == "accento" else tema["pt"])
    else:
        bordo_cella, fondo_cella, colore_testo = fondo, fondo, sopra
    su, lato, corpo = (9, 18, 14) if piccolo else (13, 28, 16)
    largo = allinea == "largo"
    dentro = (f'style="display:{"block" if largo else "inline-block"};font-family:{tema["fc"]};font-size:{corpo}px;line-height:20px;font-weight:bold;'
              f'color:{colore_testo};text-decoration:none;text-align:center;background:{fondo_cella};border-top:{su}px solid {fondo_cella};'
              f'border-bottom:{su}px solid {fondo_cella};border-left:{lato}px solid {fondo_cella};border-right:{lato}px solid {fondo_cella};border-radius:{tema["rb"]}px"')
    cella = f'<a href="{_e(link)}" target="_blank" {dentro}>{_e(scritta)}</a>' if link else f'<span {dentro}>{_e(scritta)}</span>'
    tutta = ' width="100%"' if largo else ""
    return (f'{TAB} align="{"center" if allinea in ("centro", "largo") else "left"}"{tutta} style="border-collapse:separate{";width:100%" if largo else ""}">'
            f'<tr><td align="center" bgcolor="{fondo_cella}" style="background:{fondo_cella};border:2px solid {bordo_cella};border-radius:{tema["rb"] + 2}px">{cella}</td></tr></table>')


def _quando(b):
    """«giovedì 14 gennaio 2027, dalle 14:30 alle 16:30» da un blocco «data e luogo»; '' se il giorno manca."""
    try:
        d = date.fromisoformat(b.get("data") or "")
    except ValueError:
        return "", None
    t = f"{GIORNI[d.weekday()]} {d.day} {MESI[d.month - 1]} {d.year}"
    if b.get("ora") and b.get("ora_fine"):
        t += f", dalle {b['ora']} alle {b['ora_fine']}"
    elif b.get("ora"):
        t += f", ore {b['ora']}"
    return t, d


def _blocco(b, tema, immagini, base, sede, anteprima):
    """Un blocco -> dict(html, testo, su, giu, margini, fondo). html è il contenuto della cella; '' = il blocco non si vede."""
    t, fc, ft = b["tipo"], tema["fc"], tema["ft"]
    centro = b.get("allinea") == "centro"
    al = "center" if centro else "left"
    R = dict(html="", testo="", su=0, giu=22, margini=True, fondo="")

    if t == "intestazione":
        pieno = b["fondo"] == "colore"
        fondo = tema["p"] if pieno else tema["p1"] if b["fondo"] == "tinta" else "#ffffff"
        c_nome, c_motto = (tema["sp"], _mescola(tema["sp"], tema["p"], 0.78)) if pieno else (INK, MUT)
        nome = b["nome"] or sede
        logo = _img(b["logo"], immagini, base, min(200, round(immagini[b["logo"]][0] * 48 / max(1, immagini[b["logo"]][1]))), nome) if b["logo"] in immagini else ""
        if logo:
            marca = logo if not centro else f'{TAB} align="center"><tr><td>{logo}</td></tr></table>'
            scritte = (f'<div style="font-family:{ft};font-size:18px;line-height:1.25;font-weight:bold;color:{c_nome};padding-top:10px">{_e(b["nome"])}</div>' if b["nome"] else "")
        else:
            sigla_f, sigla_c = ("#ffffff", tema["pt"]) if pieno else (tema["p"], tema["sp"])
            sigla = (f'<td width="40" valign="middle" style="padding-right:12px">{TAB} style="border-collapse:separate"><tr><td width="40" height="40" align="center" valign="middle" bgcolor="{sigla_f}" '
                     f'style="width:40px;height:40px;background:{sigla_f};border-radius:{min(tema["r"], 11)}px;font-family:{ft};font-size:19px;line-height:40px;font-weight:bold;color:{sigla_c}">{_e(nome[:1].upper())}</td></tr></table></td>')
            scritte = f'<div style="font-family:{ft};font-size:19px;line-height:1.25;font-weight:bold;color:{c_nome};letter-spacing:-0.01em">{_e(nome)}</div>'
            marca = sigla
        if b["motto"]:
            scritte += f'<div style="font-family:{fc};font-size:13px;line-height:1.4;color:{c_motto};padding-top:2px">{_e(b["motto"])}</div>'
        if logo:
            marca = marca + scritte
        else:
            marca = f'{TAB} align="{al}"><tr>{marca}<td valign="middle" align="left">{scritte}</td></tr></table>'
        etichetta = ""
        if b["etichetta"]:
            ef, ec = ((_mescola("#ffffff", tema["p"], 0.18), tema["sp"]) if pieno else (tema["a1"], _leggibile(_mescola(tema["a"], "#000000", 0.6))))
            etichetta = (f'<span style="display:inline-block;font-family:{fc};font-size:11px;line-height:14px;font-weight:bold;letter-spacing:0.09em;text-transform:uppercase;'
                         f'color:{ec};background:{ef};border-radius:999px;padding:6px 12px;white-space:nowrap">{_e(b["etichetta"])}</span>')
        if centro:
            dentro = marca + (f'<div style="padding-top:14px;text-align:center">{etichetta}</div>' if etichetta else "")
        else:
            dentro = (f'{TAB} width="100%"><tr><td valign="middle" align="left">{marca}</td>'
                      + (f'<td valign="middle" align="right" style="padding-left:12px">{etichetta}</td>' if etichetta else "") + "</tr></table>")
        R.update(html=dentro, su=24, giu=24, fondo=fondo, bordo=not pieno and b["fondo"] != "tinta")

    elif t == "titolo":
        misura, classe = {"1": (31, "h1"), "2": (24, "h2"), "3": (19, "h3")}[b["livello"]]
        occhiello = (f'<div style="font-family:{fc};font-size:12px;line-height:1.4;font-weight:bold;letter-spacing:0.1em;text-transform:uppercase;color:{tema["at"]};'
                     f'text-align:{al};padding-bottom:8px">{_e(b["occhiello"])}</div>' if b["occhiello"] else "")
        if b["testo"] or occhiello:
            R["html"] = occhiello + (f'<h{b["livello"]} class="{classe}" style="margin:0;font-family:{ft};font-size:{misura}px;line-height:1.22;font-weight:bold;'
                                     f'letter-spacing:-0.015em;color:{INK};text-align:{al}">{_e(b["testo"])}</h{b["livello"]}>' if b["testo"] else "")
            R["testo"] = "\n".join(x for x in (b["occhiello"].upper(), b["testo"].upper() if b["livello"] != "3" else b["testo"]) if x)
            R["giu"] = {"1": 16, "2": 12, "3": 8}[b["livello"]]

    elif t == "testo":
        misura, colore = {"normale": (16, INK2), "grande": (19, INK), "piccolo": (13.5, MUT)}[b["misura"]]
        R["html"], R["testo"] = _ricco(b["testo"], tema, misura, colore, al)
        R["giu"] = 18

    elif t == "immagine":
        larghezze = {"piena": 600, "normale": 528, "media": 360, "piccola": 200}
        piena = b["larga"] == "piena"
        tag = _img(b["img"], immagini, base, larghezze[b["larga"]], b["alt"], "" if piena else f"border-radius:{tema['rq']}px;", b["link"])
        if not tag and anteprima:
            tag = (f'{TAB} width="100%" style="border-collapse:separate"><tr><td align="center" valign="middle" height="150" style="height:150px;background:{VELO};border:2px dashed {BORDO};'
                   f'border-radius:{tema["rq"]}px;font-family:{fc};font-size:14px;line-height:1.5;color:{MUT};padding:0 20px">Qui va un’immagine: sceglila nelle impostazioni del blocco</td></tr></table>')
        elif tag and not piena and b["larga"] != "normale":
            tag = f'{TAB} align="center" style="margin:0 auto"><tr><td>{tag}</td></tr></table>'
        if tag:
            if b["didascalia"]:
                tag += f'<div class="{"px" if piena else ""}" style="font-family:{fc};font-size:13px;line-height:1.5;color:{MUT};text-align:center;padding:10px {36 if piena else 0}px 0">{_e(b["didascalia"])}</div>'
            R.update(html=tag, margini=not piena, giu=26, testo=f"[Immagine: {b['alt'] or b['didascalia'] or 'senza descrizione'}]" + (f" {b['link']}" if b["link"] else ""))

    elif t == "bottone":
        if b["testo"] and (b["link"] or anteprima):
            R.update(html=_bottone(b["testo"], b["link"], tema, b["colore"], b["aspetto"], b["allinea"]), su=4, giu=28, testo=f"{b['testo']}: {b['link']}")

    elif t == "colonne":
        celle, testi = [], []
        for lato in ("a", "b"):
            g_ = lambda k: b[f"{lato}_{k}"]
            riquadri = b["aspetto"] == "riquadri"
            pezzi = []
            foto = _img(g_("img"), immagini, base, 216 if riquadri else 254, g_("alt"), f"border-radius:{min(tema['rq'], 10)}px;")
            if foto:
                pezzi.append(f'<div style="padding-bottom:14px">{foto}</div>')
            if g_("titolo"):
                pezzi.append(f'<div style="font-family:{ft};font-size:18px;line-height:1.3;font-weight:bold;color:{INK};padding-bottom:6px">{_e(g_("titolo"))}</div>')
            h, x = _ricco(g_("testo"), tema, 15, INK2)
            pezzi.append(h)
            link = ""
            if g_("link_testo") and (g_("link") or anteprima):
                attr = f'href="{_e(g_("link"))}" target="_blank" ' if g_("link") else ""
                link = f'<div style="font-family:{fc};font-size:14.5px;line-height:1.5;font-weight:bold;padding-top:10px"><a {attr}style="color:{tema["pt"]};text-decoration:none">{_e(g_("link_testo"))} →</a></div>'
            celle.append("".join(pezzi) + link)
            testi.append("\n".join(v for v in (g_("titolo").upper(), x, f"{g_('link_testo')}: {g_('link')}" if g_("link_testo") and g_("link") else "") if v))
        if any(celle) and b["aspetto"] == "riquadri":
            # il riquadro è la cella stessa: così i due sono alti uguali anche con testi di lunghezza diversa
            carta = lambda x: (f'<td class="c2 cq" width="48%" valign="top" bgcolor="{VELO}" style="width:48%;background:{VELO};border:1px solid {BORDO};border-radius:{tema["rq"]}px;padding:18px">{x}</td>'
                               if x else '<td class="c2" width="48%" style="width:48%;font-size:1px;line-height:1px">&nbsp;</td>')
            R["html"] = (f'{TAB} width="100%" style="border-collapse:separate"><tr>{carta(celle[0])}'
                         f'<td class="c2s" width="4%" style="width:4%;font-size:1px;line-height:1px">&nbsp;</td>{carta(celle[1])}</tr></table>')
            R.update(testo="\n\n".join(x for x in testi if x), giu=26)
        elif any(celle):
            R["html"] = (f'{TAB} width="100%"><tr><td class="c2" width="50%" valign="top" style="width:50%;padding-right:10px">{celle[0]}</td>'
                         f'<td class="c2 c2u" width="50%" valign="top" style="width:50%;padding-left:10px">{celle[1]}</td></tr></table>')
            R.update(testo="\n\n".join(x for x in testi if x), giu=26)

    elif t == "evidenza":
        segno, fondo = {"principale": (tema["p"], tema["p1"]), "accento": (tema["a"], tema["a1"]), "neutro": (_mescola(MUT, "#ffffff", 0.45), VELO)}[b["tono"]]
        h, x = _ricco(b["testo"], tema, 15.5, INK2)
        titolo = f'<div style="font-family:{fc};font-size:16px;line-height:1.4;font-weight:bold;color:{INK};padding-bottom:{6 if h else 0}px">{_e(b["titolo"])}</div>' if b["titolo"] else ""
        if titolo or h:
            R["html"] = (f'{TAB} width="100%" style="border-collapse:separate"><tr><td bgcolor="{fondo}" style="background:{fondo};border-left:4px solid {segno};'
                         f'border-radius:{tema["rb"]}px;padding:18px 22px">{titolo}{h}</td></tr></table>')
            R.update(testo="\n".join(v for v in (b["titolo"].upper(), x) if v), su=4, giu=26)

    elif t == "citazione":
        if b["testo"]:
            chi = ""
            if b["autore"] or b["ruolo"]:
                chi = (f'<div style="font-family:{fc};font-size:14px;line-height:1.5;color:{MUT};padding-top:12px"><span style="font-weight:bold;color:{INK}">{_e(b["autore"])}</span>'
                       f'{" · " if b["autore"] and b["ruolo"] else ""}{_e(b["ruolo"])}</div>')
            frase = "<br>".join(_e(r) for r in b["testo"].split("\n") if r.strip())
            R["html"] = (f'{TAB} width="100%"><tr><td width="4" bgcolor="{tema["a"]}" style="width:4px;background:{tema["a"]};border-radius:4px;font-size:1px;line-height:1px">&nbsp;</td>'
                         f'<td style="padding:4px 0 4px 20px"><div style="font-family:{ft};font-size:20px;line-height:1.5;font-style:italic;color:{INK}">{frase}</div>{chi}</td></tr></table>')
            R.update(testo="«" + " ".join(b["testo"].split()) + "»" + (f"\n— {b['autore']}" + (f", {b['ruolo']}" if b["ruolo"] else "") if b["autore"] else ""), su=6, giu=28)

    elif t == "elenco":
        voci = [v for v in b["voci"] if v["titolo"] or v["testo"]]
        riga_html, riga_txt = [], []
        for i, v in enumerate(voci):
            if b["segno"] == "punti":
                segno = f'<td width="22" valign="top" style="width:22px;font-family:{fc};font-size:22px;line-height:24px;color:{tema["a"]}">•</td>'
            else:
                sf, sc, cosa = (tema["p"], tema["sp"], str(i + 1)) if b["segno"] == "numeri" else (tema["p2"], tema["pt"], "✓")
                segno = (f'<td width="44" valign="top" style="width:44px">{TAB} style="border-collapse:separate"><tr><td width="30" height="30" align="center" valign="middle" bgcolor="{sf}" '
                         f'style="width:30px;height:30px;background:{sf};border-radius:15px;font-family:{fc};font-size:14px;line-height:30px;font-weight:bold;color:{sc}">{cosa}</td></tr></table></td>')
            titolo = f'<div style="font-family:{fc};font-size:16px;line-height:1.45;font-weight:bold;color:{INK};padding-top:3px">{_e(v["titolo"])}</div>' if v["titolo"] else ""
            corpo = (f'<div style="font-family:{fc};font-size:15px;line-height:1.6;color:{INK2};padding-top:{2 if v["titolo"] else 3}px">' +
                     "<br>".join(_in_linea(r, True, tema) for r in v["testo"].split("\n") if r.strip()) + "</div>") if v["testo"] else ""
            riga_html.append(f'<tr>{segno}<td valign="top" style="padding-bottom:{0 if i == len(voci) - 1 else 14}px">{titolo}{corpo}</td></tr>')
            riga_txt.append((f"{i + 1}. " if b["segno"] == "numeri" else "- ") + " — ".join(x for x in (v["titolo"], " ".join(_in_linea(v["testo"], False, tema).split())) if x))
        if voci:
            R.update(html=f'{TAB} width="100%">{"".join(riga_html)}</table>', testo="\n".join(riga_txt), su=2, giu=26)

    elif t == "evento":
        frase, giorno = _quando(b)
        if giorno or anteprima or b["luogo"]:
            mese, numero, sett = (MESI[giorno.month - 1][:3].upper(), str(giorno.day), GIORNI[giorno.weekday()]) if giorno else ("MESE", "?", "giorno")
            foglio = (f'{TAB} width="84" style="width:84px;border-collapse:separate;border:1px solid {BORDO};border-radius:{tema["rb"]}px;background:#ffffff">'
                      f'<tr><td align="center" bgcolor="{tema["p"]}" style="background:{tema["p"]};border-radius:{max(0, tema["rb"] - 1)}px {max(0, tema["rb"] - 1)}px 0 0;font-family:{fc};font-size:11px;line-height:14px;'
                      f'font-weight:bold;letter-spacing:0.12em;color:{tema["sp"]};padding:6px 0">{mese}</td></tr>'
                      f'<tr><td align="center" style="font-family:{ft};font-size:32px;line-height:36px;font-weight:bold;color:{INK};padding:8px 0 0">{numero}</td></tr>'
                      f'<tr><td align="center" style="font-family:{fc};font-size:11.5px;line-height:14px;color:{MUT};padding:0 0 9px">{sett}</td></tr></table>')
            voce = lambda nome, valore, sotto="": (f'<div style="font-family:{fc};font-size:11px;line-height:1.4;font-weight:bold;letter-spacing:0.1em;text-transform:uppercase;color:{MUT};padding-top:10px">{nome}</div>'
                                                   f'<div style="font-family:{fc};font-size:16px;line-height:1.45;font-weight:bold;color:{INK}">{_e(valore)}</div>'
                                                   + (f'<div style="font-family:{fc};font-size:14.5px;line-height:1.5;color:{INK2}">{_e(sotto)}</div>' if sotto else ""))
            dx = f'<div style="font-family:{ft};font-size:19px;line-height:1.3;font-weight:bold;color:{INK};padding-bottom:2px">{_e(b["titolo"])}</div>' if b["titolo"] else ""
            if frase or anteprima:
                dx += voce("Quando", frase[:1].upper() + frase[1:] if frase else "Scegli il giorno nelle impostazioni del blocco")
            if b["luogo"] or b["indirizzo"]:
                dx += voce("Dove", b["luogo"] or b["indirizzo"], b["indirizzo"] if b["luogo"] else "")
            if b["nota"]:
                dx += f'<div style="font-family:{fc};font-size:14px;line-height:1.5;color:{MUT};padding-top:10px">{_e(b["nota"])}</div>'
            if b["link_testo"] and (b["link"] or anteprima):
                dx += f'<div style="padding-top:14px">{_bottone(b["link_testo"], b["link"], tema, "principale", "contorno", "sinistra", piccolo=True)}</div>'
            R["html"] = (f'{TAB} width="100%" style="border-collapse:separate"><tr><td bgcolor="{tema["p1"]}" style="background:{tema["p1"]};border-radius:{tema["rq"]}px;padding:22px">'
                         f'{TAB} width="100%"><tr>' + (f'<td class="c2" width="84" valign="top" style="width:84px;padding-right:20px">{foglio}</td>' if giorno or anteprima else "") +
                         f'<td class="c2 c2u" valign="top" style="padding-top:0">{dx}</td></tr></table></td></tr></table>')
            R.update(su=4, giu=26, testo="\n".join(x for x in (b["titolo"].upper(), f"Quando: {frase}" if frase else "", "Dove: " + ", ".join(v for v in (b["luogo"], b["indirizzo"]) if v) if b["luogo"] or b["indirizzo"] else "",
                                                               b["nota"], f"{b['link_testo']}: {b['link']}" if b["link_testo"] and b["link"] else "") if x))

    elif t == "divisore":
        if b["aspetto"] == "corta":
            R["html"] = f'{TAB} align="center"><tr><td width="56" height="4" bgcolor="{tema["a"]}" style="width:56px;height:4px;background:{tema["a"]};border-radius:4px;font-size:1px;line-height:1px">&nbsp;</td></tr></table>'
        elif b["aspetto"] == "punti":
            R["html"] = f'<div style="font-family:{fc};font-size:22px;line-height:22px;letter-spacing:0.5em;color:{_mescola(MUT, "#ffffff", 0.55)};text-align:center;padding-left:0.5em">•••</div>'
        else:
            R["html"] = f'{TAB} width="100%"><tr><td height="1" bgcolor="{BORDO}" style="height:1px;background:{BORDO};font-size:1px;line-height:1px">&nbsp;</td></tr></table>'
        R.update(su=6, giu=28, testo="* * *")

    elif t == "spazio":
        R.update(html=f'<div style="height:{b["altezza"]}px;line-height:{b["altezza"]}px;font-size:1px">&nbsp;</div>', giu=0)

    elif t == "firma":
        if b["saluto"] or b["nome"] or b["ruolo"]:
            foto = _img(b["foto"], immagini, base, 56, b["nome"], "border-radius:28px;")
            chi = (f'<div style="font-family:{fc};font-size:16px;line-height:1.4;font-weight:bold;color:{INK}">{_e(b["nome"])}</div>' if b["nome"] else "") + \
                  (f'<div style="font-family:{fc};font-size:14px;line-height:1.45;color:{MUT}">{_e(b["ruolo"])}</div>' if b["ruolo"] else "")
            if foto and chi:
                chi = f'{TAB}><tr><td width="56" valign="middle" style="width:56px;padding-right:14px">{foto}</td><td valign="middle">{chi}</td></tr></table>'
            saluto = f'<div style="font-family:{fc};font-size:16px;line-height:1.6;color:{INK2};padding-bottom:{10 if chi else 0}px">{_e(b["saluto"])}</div>' if b["saluto"] else ""
            R.update(html=saluto + chi, su=4, giu=28, testo="\n".join(x for x in (b["saluto"], b["nome"], b["ruolo"]) if x))

    elif t == "piede":
        nome = b["nome"] or sede
        righe_h = [f'<div style="font-family:{fc};font-size:15px;line-height:1.5;font-weight:bold;color:{INK};text-align:{al}">{_e(nome)}</div>']
        righe_t = [nome]
        if b["indirizzo"]:
            righe_h.append(f'<div style="font-family:{fc};font-size:13.5px;line-height:1.6;color:{MUT};text-align:{al}">{_e(b["indirizzo"])}</div>')
            righe_t.append(b["indirizzo"])
        contatti, ct = [], []
        stile_l = f'style="color:{tema["pt"]};text-decoration:none;white-space:nowrap"'
        tel = _link_ok("tel:" + b["telefono"]) if b["telefono"] else ""
        if b["telefono"]:
            contatti.append(f'<a href="{_e(tel)}" {stile_l}>{_e(b["telefono"])}</a>' if tel else _e(b["telefono"]))
            ct.append("Tel. " + b["telefono"])
        posta = _link_ok("mailto:" + b["email"]) if b["email"] else ""
        if posta:
            contatti.append(f'<a href="{_e(posta)}" {stile_l}>{_e(b["email"])}</a>')
            ct.append(b["email"])
        if b["sito"]:
            contatti.append(f'<a href="{_e(b["sito"])}" target="_blank" {stile_l}>{_e(re.sub(r"^https://(www[.])?|/$", "", b["sito"]))}</a>')
            ct.append(b["sito"])
        if contatti:
            righe_h.append(f'<div style="font-family:{fc};font-size:13.5px;line-height:1.9;color:{MUT};text-align:{al}">' + ' <span style="color:#b9c2bd">&nbsp;·&nbsp;</span> '.join(contatti) + "</div>")
            righe_t.append(" · ".join(ct))
        social = [(n, b[k]) for k, n in SOCIAL if b[k]]
        if social:
            righe_h.append(f'<div style="text-align:{al};padding-top:12px;line-height:36px">' + " ".join(
                f'<a href="{_e(u)}" target="_blank" style="display:inline-block;font-family:{fc};font-size:12.5px;line-height:16px;font-weight:bold;color:{INK2};text-decoration:none;'
                f'background:#ffffff;border:1px solid {BORDO};border-radius:999px;padding:6px 13px;white-space:nowrap">{n}</a>' for n, u in social) + "</div>")
            righe_t += [f"{n}: {u}" for n, u in social]
        R.update(html="".join(righe_h), testo="\n".join(righe_t), su=24, giu=26, fondo=VELO, piede=True)
    return R


def _mail(doc, oggetto, pre, sede, base, disiscrizione, canale="posta", anteprima=False):
    """Il documento -> (pagina HTML completa, versione di solo testo). `disiscrizione` è l'indirizzo del link in fondo:
    il nostro /disiscrivi/<gettone> per la posta della sede, {{unsubscribe_url}} per SendFox."""
    tema = _tema(doc.get("stile"))
    immagini = _nomi_immagini(doc)
    r, fc = tema["r"], tema["fc"]
    righe_h, testi, prima, ultimo_fondo = [], [], True, ""
    pezzi = [(n, b, _blocco(b, tema, immagini, base, sede, anteprima)) for n, b in enumerate(doc["blocchi"])]
    pezzi = [(n, b, x) for n, b, x in pezzi if x["html"]]
    fascia = not (pezzi and pezzi[0][1]["tipo"] == "intestazione" and pezzi[0][1]["fondo"] == "colore")
    if fascia:  # una fascia sottile con i due colori della sede, in cima al foglio
        rr = max(0, r - 1)
        righe_h.append(f'<tr><td height="5" bgcolor="{tema["p"]}" style="height:5px;background:{tema["p"]};border-radius:{rr}px {rr}px 0 0;font-size:1px;line-height:1px">'
                       f'<div style="width:88px;height:5px;background:{tema["a"]};border-radius:{rr}px 0 0 0;font-size:1px;line-height:5px">&nbsp;</div></td></tr>')
    for i, (n, b, x) in enumerate(pezzi):
        su, giu = x["su"], x["giu"]
        tipo, dopo = b["tipo"], (pezzi[i + 1][1]["tipo"] if i + 1 < len(pezzi) else None)
        cornice = tipo in ("intestazione", "piede")
        if not cornice:
            if prima or (i and pezzi[i - 1][1]["tipo"] == "intestazione") or ultimo_fondo:
                su += 0 if (tipo == "immagine" and not x["margini"]) else 34
            if dopo in (None, "piede"):
                giu += 0 if (tipo == "immagine" and not x["margini"]) else 16
        stile = f"padding:{su}px {36 if x['margini'] else 0}px {giu}px"
        if x["fondo"]:
            stile += f";background:{x['fondo']}"
        if tipo == "intestazione" and i == 0 and not fascia:
            stile += f";border-radius:{max(0, r - 1)}px {max(0, r - 1)}px 0 0"
        if x.get("bordo") and dopo is not None:
            stile += f";border-bottom:1px solid {BORDO}"
        if x.get("piede"):
            stile += f";border-top:1px solid {BORDO}" + (f";border-radius:0 0 {max(0, r - 1)}px {max(0, r - 1)}px" if dopo is None else "")
        segno = f' data-b="{n}"' if anteprima else ""
        fondo_attr = f' bgcolor="{x["fondo"]}"' if x["fondo"] else ""
        righe_h.append(f'<tr{segno}><td class="{"px" if x["margini"] else ""}"{fondo_attr} style="{stile}">{x["html"]}</td></tr>')
        if x["testo"] and tipo != "intestazione":
            testi.append(x["testo"])
        prima, ultimo_fondo = False, x["fondo"] if tipo == "piede" else ""
    if not pezzi:
        righe_h.append(f'<tr><td class="px" style="padding:40px 36px;font-family:{fc};font-size:15px;line-height:1.6;color:{MUT};text-align:center">'
                       + ("La mail è ancora vuota: aggiungi un blocco." if anteprima else "&nbsp;") + "</td></tr>")
    es, sfondo = _e(sede), tema["sfondo"]
    nascosta = ""
    if pre:
        nascosta = (f'<div style="display:none;max-height:0;max-width:0;overflow:hidden;opacity:0;mso-hide:all;font-size:1px;line-height:1px;color:{sfondo}">{_e(pre)}'
                    + "&#847;&zwnj;&nbsp;" * 40 + "</div>")
    legale = (f'<tr><td class="px" style="padding:20px 36px 8px;font-family:{fc};font-size:12.5px;line-height:1.6;color:{MUT};text-align:center">'
              f'Ricevi questa mail da {es} perché sei fra i suoi contatti.<br>'
              f'<a href="{_e(disiscrizione)}" style="color:{MUT};text-decoration:underline">Non voglio più ricevere queste mail</a></td></tr>')
    pagina = (
        '<!doctype html><html lang="it" xmlns="http://www.w3.org/1999/xhtml"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="x-apple-disable-message-reformatting">'
        '<meta name="color-scheme" content="light only"><meta name="supported-color-schemes" content="light only">'
        f'<title>{_e(oggetto)}</title><style>'
        ':root{color-scheme:light only}body{margin:0;padding:0;-webkit-text-size-adjust:100%;-ms-text-size-adjust:100%}'
        'img{border:0;outline:none;text-decoration:none;-ms-interpolation-mode:bicubic}table{mso-table-lspace:0;mso-table-rspace:0}'
        '@media only screen and (max-width:620px){.fuori{padding:14px 10px 24px!important}.px{padding-left:22px!important;padding-right:22px!important}'
        '.c2{display:block!important;width:100%!important;padding-left:0!important;padding-right:0!important;padding-bottom:20px!important}'
        '.c2u{padding-bottom:0!important}.cq{box-sizing:border-box!important;padding:18px!important}'
        '.c2s{display:block!important;width:100%!important;height:14px!important;line-height:14px!important}.h1{font-size:26px!important}.h2{font-size:22px!important}.h3{font-size:18px!important}}'
        f'</style></head><body style="margin:0;padding:0;background:{sfondo}">{nascosta}'
        f'{TAB} width="100%" bgcolor="{sfondo}" style="background:{sfondo}"><tr><td class="fuori" align="center" style="padding:28px 14px 34px">'
        f'<!--[if mso]><table role="presentation" width="600" align="center" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->'
        f'{TAB} width="100%" align="center" style="width:100%;max-width:600px;margin:0 auto;background:#ffffff;border:1px solid {BORDO};border-radius:{r}px;border-collapse:separate">'
        f'{"".join(righe_h)}</table>'
        f'{TAB} width="100%" align="center" style="width:100%;max-width:600px;margin:0 auto">{legale}</table>'
        '<!--[if mso]></td></tr></table><![endif]-->'
        '</td></tr></table></body></html>')
    testo_semplice = "\n\n".join(testi) + f"\n\n-- \n{sede}\nRicevi questa mail perché sei fra i contatti di {sede}.\nPer non riceverne più: {disiscrizione}\n"
    return pagina, testo_semplice


def _personalizza(t, p, riserva, html, canale="posta"):
    """I segnaposto del nome. Si scrivono come su SendFox: {{contact.first_name | parola di riserva}}, {{contact.last_name}},
    {{contact.email}}; valgono ancora {nome} e {cognome} delle campagne vecchie.
    Posta della sede: li riempiamo noi per la persona p (se il valore manca e non c'è riserva, va via anche lo spazio prima).
    SendFox: restano segnaposto, perché li riempie SendFox; {nome} e {cognome} vengono tradotti nella sua sintassi."""
    riserva = _riga(riserva, 40)
    if canale == "sendfox":
        def traduci(m):
            if m.group(2) == "{nome}":
                return m.group(1) + ("{{contact.first_name | " + (_e(riserva) if html else riserva) + "}}" if riserva else "{{contact.first_name}}")
            return m.group(1) + ("{{contact.last_name}}" if m.group(2) == "{cognome}" else m.group(2))
        return SEGNO.sub(traduci, t)
    valori = dict(first_name=_riga(p.get("nome"), 60), last_name=_riga(p.get("cognome"), 60), email=_norm(p.get("email")))

    def riempi(m):
        if m.group(2) in ("{nome}", "{cognome}"):
            v = valori["first_name" if m.group(2) == "{nome}" else "last_name"] or (riserva if m.group(2) == "{nome}" else "")
            v = _e(v) if html else v
        else:
            v = valori[m.group(3)]
            v = (_e(v) if html else v) if v else (m.group(4) or "").strip()   # la riserva scritta nel testo è già passata da escape
        return m.group(1) + v if v else ""
    return SEGNO.sub(riempi, t)


def _segnaposto(t, p, riserva, html):
    """Com'era prima: {nome} e {cognome} per la posta della sede."""
    return _personalizza(t, p, riserva, html, "posta")


def _prepara(c, p, link_dis, canale=None, anteprima=False, mostra=None):
    """-> dict(oggetto, preintestazione, html, testo) per una persona p = dict(nome, cognome, email).
    canale «sendfox»: i segnaposto restano (li riempie SendFox). `mostra` = «posta» in anteprima per vedere i nomi veri."""
    canale = canale or c.get("canale") or "posta"
    come = mostra or canale
    sede, riserva = _riga(nucleo.imp("nome_sede"), 120), _riga(c.get("riserva"), 40)
    oggetto = _riga(_personalizza(_riga(c.get("oggetto"), 150), p, riserva, False, come), 200)
    pre = _riga(_personalizza(_riga(c.get("preintestazione"), 150), p, riserva, False, come), 200)
    html, txt = _mail(_documento(c), oggetto, pre, sede, _base(), link_dis, canale, anteprima)
    return dict(oggetto=oggetto, preintestazione=pre, html=_personalizza(html, p, riserva, True, come), testo=_personalizza(txt, p, riserva, False, come))


def _controlli(c, html, canale):
    """Le cose che è meglio sapere prima di mandare: frasi da mostrare nel riepilogo (non bloccano)."""
    doc, avvisi = _documento(c), []
    tutto = json.dumps(doc, ensure_ascii=False) + (c.get("oggetto") or "") + (c.get("preintestazione") or "")
    n = len(re.findall(r"Scrivi qui", tutto))
    if n:
        avvisi.append(f"Ci sono ancora {n} testi d'esempio («Scrivi qui…»): partirebbero così come sono.")
    immagini = _nomi_immagini(doc)
    for b in doc["blocchi"]:
        nome = TIPI[b["tipo"]]["nome"]
        if b["tipo"] == "bottone" and b["testo"] and not b["link"]:
            avvisi.append(f"Il bottone «{b['testo'][:40]}» non ha un link: nella mail non comparirà.")
        if b["tipo"] == "immagine" and not b["img"]:
            avvisi.append("Un blocco «Immagine» è senza immagine: nella mail non comparirà.")
        if b["tipo"] == "immagine" and b["img"] and not b["alt"]:
            avvisi.append("Un'immagine non ha la descrizione: chi usa un lettore di schermo, o ha le immagini spente, non saprà che cos'è.")
        if b["tipo"] == "evento" and not b["data"]:
            avvisi.append(f"Nel blocco «{nome}» manca il giorno.")
        for k in ("link_testo", "a_link_testo", "b_link_testo"):
            if b.get(k) and not b.get(k.replace("_testo", "")):
                avvisi.append(f"Nel blocco «{nome}» la scritta «{b[k][:40]}» non ha un link: non comparirà.")
    peso = len(html.encode("utf-8"))
    if peso > PESO_MAX:
        avvisi.append(f"La mail pesa {round(peso / 1024)} KB: sopra i 100 KB alcuni programmi (Gmail) la tagliano a metà. Togli qualche blocco o accorcia i testi.")
    if immagini and not _base().startswith("https://"):
        avvisi.append("Le immagini stanno su questa piattaforma: finché il suo indirizzo non è pubblico e in https (Impostazioni → Indirizzo), chi riceve la mail non le vede.")
    if canale == "sendfox" and re.match(r"\s*(re|fwd)\s*:", c.get("oggetto") or "", re.I):
        avvisi.append("SendFox non accetta oggetti che cominciano con «RE:» o «FWD:».")
    return avvisi, peso


def _colori_piattaforma():
    return dict(principale=_colore(), accento=_accento())


def _componi(c, p, link_dis, prova=False):
    """Il messaggio pronto da consegnare dalla posta della sede. Solleva ValueError se l'indirizzo non è una mail."""
    email = _norm(p.get("email"))
    if not EMAIL.fullmatch(email):
        raise ValueError("l'indirizzo non è una mail valida")
    conf = _posta()
    pezzi = _prepara(c, p, link_dis, "posta")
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


# ---------------------------------------------------------------- modelli pronti
#
# Testi d'esempio che si riconoscono a colpo d'occhio («Scrivi qui…»): nessun dato inventato. Prima dell'invio il
# riepilogo avvisa se ne è rimasto qualcuno.

NOME = "{{contact.first_name | a tutte e a tutti}}"


def B(tipo, **campi):
    return {**_nuovo(tipo), **campi}


def _piede(**campi):
    return B("piede", indirizzo="Scrivi qui l'indirizzo della sede", **campi)


def _modelli_pronti():
    voce = lambda t, x="": dict(titolo=t, testo=x)
    return [
        dict(id="comunicato", nome="Comunicato", descrizione="Una notizia ufficiale: titolo, testo, i punti in breve e una dichiarazione.",
             stile=dict(carattere="classico", angoli="morbidi", sfondo="chiaro"), blocchi=[
                 B("intestazione", etichetta="Comunicato"),
                 B("titolo", occhiello="Scrivi qui l'argomento", testo="Scrivi qui il titolo del comunicato", livello="1"),
                 B("testo", misura="grande", testo="Scrivi qui, in due righe, la notizia: che cosa è successo e perché riguarda chi legge."),
                 B("testo", testo="Scrivi qui il testo del comunicato. Lascia una riga vuota per cominciare un nuovo paragrafo.\n\nPuoi mettere in **grassetto** le parole che contano e aggiungere un link."),
                 B("evidenza", titolo="In breve", testo="- Scrivi qui il primo punto\n- Scrivi qui il secondo punto\n- Scrivi qui il terzo punto"),
                 B("citazione", testo="Scrivi qui una dichiarazione, con le parole di chi l'ha detta.", autore="Scrivi qui il nome", ruolo="Scrivi qui il ruolo"),
                 B("bottone", testo="Leggi il documento"),
                 B("firma", saluto="", nome="Scrivi qui chi firma", ruolo="Scrivi qui il ruolo"),
                 _piede()]),
        dict(id="newsletter", nome="Newsletter della sede", descrizione="Il notiziario: una notizia in primo piano, due notizie affiancate e gli appuntamenti.",
             stile=dict(carattere="moderno", angoli="tondi", sfondo="tinta"), blocchi=[
                 B("intestazione", fondo="colore", etichetta="Newsletter", motto="Scrivi qui il periodo, per esempio il mese"),
                 B("titolo", testo="Scrivi qui il titolo di questo numero", livello="1"),
                 B("testo", testo=f"Ciao {NOME},\n\nscrivi qui due righe di apertura: che cosa trova chi legge in questo numero."),
                 B("immagine"),
                 B("titolo", occhiello="In primo piano", testo="Scrivi qui la notizia principale", livello="2"),
                 B("testo", testo="Scrivi qui il racconto della notizia principale, in poche righe."),
                 B("bottone", testo="Leggi tutto"),
                 B("divisore"),
                 B("colonne", aspetto="riquadri", a_titolo="Scrivi qui la seconda notizia", a_testo="Scrivi qui due righe di riassunto.", a_link_testo="Continua a leggere",
                   b_titolo="Scrivi qui la terza notizia", b_testo="Scrivi qui due righe di riassunto.", b_link_testo="Continua a leggere"),
                 B("titolo", occhiello="In agenda", testo="I prossimi appuntamenti", livello="3"),
                 B("elenco", segno="punti", voci=[voce("Scrivi qui giorno e ora", "Scrivi qui di che cosa si tratta e dove."), voce("Scrivi qui giorno e ora", "Scrivi qui di che cosa si tratta e dove."),
                                                 voce("Scrivi qui giorno e ora", "Scrivi qui di che cosa si tratta e dove.")]),
                 _piede(allinea="centro")]),
        dict(id="assemblea", nome="Convocazione di assemblea", descrizione="Quando, dove, l'ordine del giorno e il bottone per confermare la presenza.",
             stile=dict(carattere="classico", angoli="morbidi", sfondo="chiaro"), blocchi=[
                 B("intestazione", etichetta="Convocazione"),
                 B("titolo", occhiello="Assemblea", testo="Scrivi qui il titolo dell'assemblea", livello="1"),
                 B("testo", testo=f"Ciao {NOME},\n\nscrivi qui perché ci si riunisce e chi è invitato."),
                 B("evento", luogo="Scrivi qui il luogo", indirizzo="Scrivi qui l'indirizzo", nota="Scrivi qui se si può seguire anche in collegamento", link_testo="Come arrivare"),
                 B("titolo", testo="Ordine del giorno", livello="3"),
                 B("elenco", segno="numeri", voci=[voce("Scrivi qui il primo punto"), voce("Scrivi qui il secondo punto"), voce("Scrivi qui il terzo punto")]),
                 B("evidenza", tono="accento", titolo="Da sapere", testo="Scrivi qui le cose pratiche: permessi, chi può partecipare, che cosa portare."),
                 B("bottone", testo="Conferma la tua presenza"),
                 B("firma", nome="Scrivi qui chi firma", ruolo="Scrivi qui il ruolo"),
                 _piede()]),
        dict(id="contratto", nome="Novità dal contratto", descrizione="Che cosa cambia, punto per punto, e che cosa fare adesso.",
             stile=dict(carattere="moderno", angoli="morbidi", sfondo="chiaro"), blocchi=[
                 B("intestazione", fondo="tinta", etichetta="Contratto"),
                 B("titolo", occhiello="Novità dal contratto", testo="Scrivi qui che cosa è cambiato", livello="1"),
                 B("testo", misura="grande", testo="Scrivi qui in una frase la novità e da quando vale."),
                 B("titolo", testo="Che cosa cambia", livello="3"),
                 B("elenco", segno="spunte", voci=[voce("Scrivi qui la prima novità", "Scrivi qui che cosa significa in pratica."), voce("Scrivi qui la seconda novità", "Scrivi qui che cosa significa in pratica."),
                                                  voce("Scrivi qui la terza novità", "Scrivi qui che cosa significa in pratica.")]),
                 B("evidenza", titolo="Che cosa fare adesso", testo="Scrivi qui il passo da fare, entro quando, e a chi rivolgersi in sede."),
                 B("testo", testo="Scrivi qui il resto: a chi si applica, i casi particolari, dove trovare il testo completo."),
                 B("bottone", testo="Leggi il testo"),
                 B("firma", nome="Scrivi qui chi firma", ruolo="Scrivi qui il ruolo"),
                 _piede()]),
        dict(id="corso", nome="Nuovo corso", descrizione="La copertina, per chi è, che cosa si impara, come funziona e il bottone per iscriversi.",
             stile=dict(carattere="tondo", angoli="tondi", sfondo="caldo"), blocchi=[
                 B("intestazione", etichetta="Formazione"),
                 B("immagine", larga="piena"),
                 B("titolo", occhiello="Nuovo corso", testo="Scrivi qui il titolo del corso", livello="1"),
                 B("testo", misura="grande", testo="Scrivi qui in una frase a che cosa serve il corso."),
                 B("colonne", aspetto="riquadri", a_titolo="Per chi è", a_testo="Scrivi qui a chi è rivolto il corso.", b_titolo="Che cosa impari", b_testo="Scrivi qui che cosa si porta a casa chi lo segue."),
                 B("titolo", testo="Come funziona", livello="3"),
                 B("elenco", segno="numeri", voci=[voce("Scrivi qui il primo passo", "Scrivi qui il dettaglio."), voce("Scrivi qui il secondo passo", "Scrivi qui il dettaglio."),
                                                  voce("Scrivi qui il terzo passo", "Scrivi qui il dettaglio.")]),
                 B("bottone", testo="Iscriviti al corso", colore="accento", allinea="largo"),
                 B("testo", misura="piccolo", allinea="centro", testo="Scrivi qui fino a quando ci si può iscrivere."),
                 _piede(allinea="centro")]),
        dict(id="evento", nome="Invito a un evento", descrizione="Un invito al centro della pagina, con giorno, luogo e il bottone «Partecipo».",
             stile=dict(carattere="elegante", angoli="morbidi", sfondo="caldo"), blocchi=[
                 B("intestazione", fondo="colore", allinea="centro"),
                 B("titolo", occhiello="Invito", testo="Scrivi qui il nome dell'evento", livello="1", allinea="centro"),
                 B("testo", misura="grande", allinea="centro", testo=f"Ciao {NOME}, scrivi qui in due righe perché vale la pena esserci."),
                 B("evento", luogo="Scrivi qui il luogo", indirizzo="Scrivi qui l'indirizzo", link_testo="Come arrivare"),
                 B("bottone", testo="Partecipo", allinea="centro"),
                 B("divisore", aspetto="punti"),
                 B("testo", allinea="centro", testo="Scrivi qui il programma in breve, oppure chi interviene."),
                 _piede(allinea="centro")]),
        dict(id="breve", nome="Messaggio breve", descrizione="Poche righe e una firma, come una mail scritta a mano.",
             stile=dict(carattere="moderno", angoli="morbidi", sfondo="bianco"), blocchi=[
                 B("intestazione"),
                 B("testo", testo=f"Ciao {NOME},\n\nscrivi qui il tuo messaggio, come in una mail normale.\n\nScrivi qui una seconda riga, se serve."),
                 B("firma", saluto="A presto,", nome="Scrivi qui chi firma", ruolo="")]),
    ]


def _modelli():
    pronti = [dict(id=m["id"], nome=m["nome"], descrizione=m["descrizione"], mio=False, documento=_pulisci_doc(dict(stile=m["stile"], blocchi=m["blocchi"]))[0])
              for m in _modelli_pronti()]
    miei = []
    for m in righe("select id, nome, documento, creato, creato_da from campagne_modelli order by nome collate nocase, id"):
        try:
            doc = _pulisci_doc(json.loads(m["documento"]))[0]
        except ValueError:
            continue
        miei.append(dict(id=f"mio-{m['id']}", nome=m["nome"], descrizione=f"Salvato da {m['creato_da'] or 'qualcuno del team'} il {m['creato'][:10]}", mio=True, documento=doc))
    return pronti + miei


@bp.route("/api/campagne/editor")
@solo_team
def api_editor():
    """Tutto quello che serve all'editor: i tipi di blocco con i loro campi, le scelte di stile, i modelli, le immagini."""
    tipi = [dict(tipo=k, nome=v["nome"], aiuto=v["aiuto"], campi=v["campi"], nuovo=_nuovo(k)) for k, v in TIPI.items()]
    return jsonify(tipi=tipi, colori=_colori_piattaforma(), stile=_pulisci_stile({}),
                   caratteri=[(k, v[0]) for k, v in CARATTERI.items()], angoli=[(k, v[0]) for k, v in ANGOLI.items()], sfondi=[(k, v[0]) for k, v in SFONDI.items()],
                   modelli=_modelli(), immagini=_immagini(), nome_segno=NOME, peso_max=PESO_MAX)


@bp.route("/api/campagne/modelli", methods=["POST"])
@solo_team
def api_modello():
    """«Salva come mio modello»: stesso nome = si aggiorna."""
    j = _json()
    nome = _riga(j.get("nome"), 60)
    if len(nome) < 2:
        return errore("Dai un nome al modello, così lo ritrovi: per esempio «Avviso di sciopero».")
    doc, errori = _pulisci_doc(j.get("documento"))
    if errori:
        return errore(errori[0])
    if not doc["blocchi"]:
        return errore("Non c'è niente da salvare: aggiungi almeno un blocco.")
    gia = una("select id from campagne_modelli where nome=? collate nocase", (nome,))
    if gia:
        db().execute("update campagne_modelli set documento=? where id=?", (json.dumps(doc, ensure_ascii=False), gia["id"]))
    else:
        db().execute("insert into campagne_modelli(nome, documento, creato, creato_da) values(?,?,?,?)", (nome, json.dumps(doc, ensure_ascii=False), ora(), g.utente["nome"]))
    db().commit()
    return jsonify(ok=True, aggiornato=bool(gia), modelli=_modelli())


@bp.route("/api/campagne/modelli/<int:mid>", methods=["DELETE"])
@solo_team
def api_modello_via(mid):
    db().execute("delete from campagne_modelli where id=?", (mid,))
    db().commit()
    return jsonify(ok=True, modelli=_modelli())


# ---------------------------------------------------------------- immagini
#
# Si caricano solo PNG, JPG e GIF. Ogni file viene riaperto e riscritto con Pillow (così ciò che resta su disco è
# un'immagine e nient'altro, senza dati della macchina fotografica), rimpicciolito a 1200 px e salvato con un nome a caso.
# La rotta pubblica serve soltanto i nomi che stanno nella tabella campagne_immagini.

def _immagini(limite=60):
    return righe("select nome, larghezza, altezza, peso, creato from campagne_immagini order by creato desc, nome limit ?", (limite,))


def _tratta_immagine(dati):
    """Byte caricati -> (estensione, byte da salvare, larghezza, altezza). Solleva ValueError con una frase da mostrare."""
    from PIL import Image, ImageOps
    if len(dati) > IMG_BYTE:
        raise ValueError("L'immagine pesa più di 8 MB: rimpiccioliscila e riprova.")
    try:
        im = Image.open(io.BytesIO(dati))
        formato = im.format
        if formato not in ("PNG", "JPEG", "GIF"):
            raise ValueError("Si possono caricare solo immagini PNG, JPG o GIF.")
        if im.width * im.height > IMG_PIXEL:
            raise ValueError("L'immagine è troppo grande (più di 40 milioni di punti): rimpiccioliscila e riprova.")
        animata = formato == "GIF" and getattr(im, "n_frames", 1) > 1
        if animata and max(im.size) <= IMG_LATO and len(dati) <= 3 * 1024 * 1024:
            im.seek(im.n_frames - 1)          # si leggono tutti i fotogrammi: se il file è rotto si scopre adesso
            im.load()
            return "gif", dati, im.width, im.height
        im.seek(0)
        im.load()
        if formato == "JPEG":
            im = ImageOps.exif_transpose(im).convert("RGB")
        elif im.mode not in ("RGB", "RGBA", "L", "LA"):
            im = im.convert("RGBA")
        im.thumbnail((IMG_LATO, IMG_LATO), Image.LANCZOS)
        buf = io.BytesIO()
        if formato == "JPEG":
            im.save(buf, "JPEG", quality=86, optimize=True, progressive=True)
        else:
            im.save(buf, "PNG", optimize=True)
        return ("jpg" if formato == "JPEG" else "png"), buf.getvalue(), im.width, im.height
    except ValueError:
        raise
    except Exception:
        raise ValueError("Questo file non è un'immagine che riesco a leggere. Servono PNG, JPG o GIF.")


@bp.route("/api/campagne/immagini")
@solo_team
def api_immagini():
    return jsonify(immagini=_immagini(200))


@bp.route("/api/campagne/immagini", methods=["POST"])
@solo_team
def api_immagine_carica():
    f = request.files.get("file")
    if not f:
        return errore("Scegli un'immagine da caricare (PNG, JPG o GIF).")
    try:
        est, dati, w, h = _tratta_immagine(f.read(IMG_BYTE + 1))
    except ValueError as e:
        return errore(str(e))
    nome = f"{secrets.token_urlsafe(21)}.{est}"
    os.makedirs(CARTELLA_IMG, exist_ok=True)
    with open(os.path.join(CARTELLA_IMG, nome), "wb") as out:
        out.write(dati)
    db().execute("insert into campagne_immagini(nome, larghezza, altezza, peso, creato, creato_da) values(?,?,?,?,?,?)", (nome, w, h, len(dati), ora(), g.utente["nome"]))
    db().commit()
    return jsonify(ok=True, immagine=dict(nome=nome, larghezza=w, altezza=h, peso=len(dati)), immagini=_immagini())


@bp.route("/api/campagne/immagini/<nome>", methods=["DELETE"])
@solo_team
def api_immagine_via(nome):
    if not IMG.fullmatch(nome) or not una("select 1 from campagne_immagini where nome=?", (nome,)):
        return errore("Questa immagine non c'è più.", 404)
    usata = una("select oggetto from campagne where stato<>'bozza' and instr(documento, ?) > 0 limit 1", (nome,))
    if usata:
        return errore(f"Questa immagine è nella campagna già mandata «{usata['oggetto'][:60]}»: se la togli, chi riapre quella mail non la vede più. Resta dov'è.", 409)
    db().execute("delete from campagne_immagini where nome=?", (nome,))
    db().commit()
    try:
        os.remove(os.path.join(CARTELLA_IMG, nome))
    except OSError:
        pass
    return jsonify(ok=True, immagini=_immagini())


@bp.route("/campagne/img/<nome>")
def immagine_pubblica(nome):
    """Pubblica, senza accesso: le mail devono poter mostrare le immagini. Il nome è lungo e a caso; da qui passano solo
    le immagini delle campagne. Chi prova nomi a raffica viene fermato."""
    ip = nucleo.ip_cliente()
    if nucleo.troppi(TENTATIVI_IMG, ip, *LIMITE_IMG):
        return "", 429
    percorso = os.path.join(CARTELLA_IMG, nome)
    if not IMG.fullmatch(nome) or not una("select 1 from campagne_immagini where nome=?", (nome,)) or not os.path.isfile(percorso):
        TENTATIVI_IMG.setdefault(ip, []).append(time.time())
        return "", 404
    r = send_file(percorso, mimetype={"png": "image/png", "jpg": "image/jpeg", "gif": "image/gif"}[nome.rsplit(".", 1)[1]], max_age=31536000)
    r.headers["Cross-Origin-Resource-Policy"] = "cross-origin"
    return r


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

CAMPI_BOZZA = ("oggetto", "preintestazione", "corpo", "bottone_testo", "bottone_link", "riserva", "filtri", "lotto", "pausa", "documento", "canale",
               "sf_pubblico", "sf_liste", "sf_etichette", "sf_escludi", "sf_escludi_liste", "sf_mittente_nome", "sf_mittente_email", "sf_rispondi")


def _pulisci_campagna(j, anteprima=False):
    """-> (dict, None) oppure (None, frase d'errore). Una bozza può essere incompleta: basta l'oggetto.
    Con `anteprima` i link sbagliati non fermano niente: semplicemente non diventano link."""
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
    c["documento"] = ""
    grezzo = j.get("documento")
    if isinstance(grezzo, dict) and isinstance(grezzo.get("blocchi"), list):
        doc, errori = _pulisci_doc(grezzo)
        if errori and not anteprima:
            return None, errori[0]
        c["documento"] = doc if anteprima else json.dumps(doc, ensure_ascii=False)
        c["errori_doc"] = errori
    c["canale"] = j.get("canale") if j.get("canale") in CANALI else ("sendfox" if _sf_pronto() else "posta")
    c["sf_pubblico"] = "filtri" if j.get("sf_pubblico") == "filtri" else "liste"
    for k in ("sf_liste", "sf_etichette", "sf_escludi", "sf_escludi_liste"):
        c[k] = _lista_json(j.get(k))
    c["sf_mittente_nome"] = _riga(j.get("sf_mittente_nome"), 100)
    for k, cosa in (("sf_mittente_email", "L'indirizzo del mittente"), ("sf_rispondi", "L'indirizzo per le risposte")):
        c[k] = _norm(j.get(k))[:120]
        if c[k] and not EMAIL.fullmatch(c[k]):
            return None, f"{cosa} deve essere una mail, per esempio sede@esempio.it. Oppure lascialo vuoto: vale quello impostato su SendFox."
    if c["canale"] == "sendfox" and re.match(r"(re|fwd)\s*:", c["oggetto"], re.I):
        return None, "SendFox non accetta oggetti che cominciano con «RE:» o «FWD:»: cambia l'inizio dell'oggetto."
    return c, None


def _conti(cid):
    n = {k: 0 for k in ESITI}
    for r in righe("select stato, count(*) n from campagne_destinatari where campagna_id=? group by stato", (cid,)):
        n[r["stato"]] = r["n"]
    return n


def _json_o(v, pred):
    try:
        x = json.loads(v) if v else pred
    except ValueError:
        return pred
    return x if isinstance(x, type(pred)) else pred


def _fuori(c, conti=None, intera=False):
    """La campagna com'è mostrata dalle API. Con `intera` c'è anche il documento (i blocchi)."""
    try:
        filtri = _pulisci_filtri(json.loads(c["filtri"] or "{}"))
    except ValueError:
        filtri = _pulisci_filtri({})
    n = conti or _conti(c["id"])
    fatti = n["inviata"] + n["errore"] + n["incerta"]
    canale = c.get("canale") or "posta"
    out = {k: v for k, v in c.items() if k not in ("documento", "sf_riepilogo", "sf_numeri", "sf_impronta")}
    out.update(filtri=filtri, stato_nome=STATI.get(c["stato"], c["stato"]), conti=n, fatti=fatti, canale=canale, canale_nome=CANALI.get(canale, canale),
               disiscritti_dopo=una("select count(*) n from campagne_disiscritti where campagna_id=?", (c["id"],))["n"])
    for k in ("sf_liste", "sf_etichette", "sf_escludi", "sf_escludi_liste"):
        out[k] = _lista_json(c.get(k))
    out["sf_numeri"] = _json_o(c.get("sf_numeri"), {})
    if intera:
        out["documento"] = _documento(c)
        out["sf_riepilogo"] = _json_o(c.get("sf_riepilogo"), {})
    return out


def _campagna(cid):
    _pronto()
    return una("select * from campagne where id=?", (cid,))


def _scrivi(c, cid=None, extra=None):
    """Salva i campi di una bozza: insert se cid è None, altrimenti update (solo se è ancora una bozza). -> id oppure None."""
    v = {k: c[k] for k in CAMPI_BOZZA}
    for k in ("filtri", "sf_liste", "sf_etichette", "sf_escludi", "sf_escludi_liste"):
        v[k] = json.dumps(v[k])
    v["aggiornato"] = ora()
    v.update(extra or {})
    d = db()
    if cid is None:
        v.update(creato=ora(), creato_da=g.utente["nome"])
        cur = d.execute(f"insert into campagne({', '.join(v)}) values({', '.join('?' * len(v))})", list(v.values()))
        d.commit()
        return cur.lastrowid
    n = d.execute(f"update campagne set {', '.join(k + '=?' for k in v)} where id=? and stato='bozza'", list(v.values()) + [cid]).rowcount
    d.commit()
    return cid if n == 1 else None


@bp.route("/api/campagne")
@solo_team
def api_elenco():
    _pronto()
    conti = {}
    for r in righe("select campagna_id, stato, count(*) n from campagne_destinatari group by campagna_id, stato"):
        conti.setdefault(r["campagna_id"], {k: 0 for k in ESITI})[r["stato"]] = r["n"]
    cc = [_fuori(c, conti.get(c["id"], {k: 0 for k in ESITI})) for c in righe("select * from campagne order by id desc limit 200")]
    for c in cc:
        c.pop("corpo", None)
    return jsonify(campagne=cc, segmenti=_segmenti(), posta=_posta(), sendfox=dict(pronto=_sf_pronto()), canali=list(CANALI.items()),
                   disiscritti=una("select count(*) n from campagne_disiscritti")["n"],
                   predefiniti=dict(lotto=LOTTO, pausa=PAUSA, canale="sendfox" if _sf_pronto() else "posta"),
                   io_mail=g.utente["email"], sede=nucleo.imp("nome_sede"), **_riferimenti())


@bp.route("/api/campagne", methods=["POST"])
@solo_team
def api_crea():
    _pronto()
    c, err = _pulisci_campagna(_json())
    if err:
        return errore(err)
    return jsonify(ok=True, campagna=_fuori(_campagna(_scrivi(c)), intera=True))


@bp.route("/api/campagne/<int:cid>")
@solo_team
def api_una(cid):
    c = _campagna(cid)
    if not c:
        return errore("Questa campagna non c'è più: forse è stata eliminata.", 404)
    if c["stato"] == "bozza" and not c["documento"] and (c["corpo"] or "").strip():
        # una campagna di prima, alla prima apertura: il testo vecchio diventa blocchi (il testo resta com'era, per memoria)
        db().execute("update campagne set documento=? where id=? and stato='bozza' and documento=''", (json.dumps(_da_vecchio(c), ensure_ascii=False), cid))
        db().commit()
        c = _campagna(cid)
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
    return jsonify(campagna=_fuori(c, intera=True), destinatari=dest, posta=_posta(), sendfox=dict(pronto=_sf_pronto()), esiti=list(ESITI.items()))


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
    if not c["documento"] and prima["documento"] and not c["corpo"]:
        c["documento"] = prima["documento"]          # chi salva senza mandare i blocchi non li cancella
    if _scrivi(c, cid) is None:
        return errore("Questa campagna è già partita e non si può più cambiare. Se vuoi rifarla, duplicala.", 409)
    return jsonify(ok=True, campagna=_fuori(_campagna(cid), intera=True))


@bp.route("/api/campagne/<int:cid>", methods=["DELETE"])
@solo_team
def api_elimina(cid):
    c = _campagna(cid)
    if not c:
        return errore("Questa campagna non c'è più.", 404)
    if c["stato"] != "bozza":
        return errore("Una campagna già partita resta in elenco: serve a sapere chi ha ricevuto che cosa.", 409)
    if db().execute("delete from campagne where id=? and stato='bozza'", (cid,)).rowcount != 1:
        db().commit()
        return errore("Una campagna già partita resta in elenco: serve a sapere chi ha ricevuto che cosa.", 409)
    db().commit()
    resto = ""
    if c["sf_id"]:  # la bozza gemella su SendFox: si prova a buttarla, senza insistere
        try:
            _sf().sf_chiama("DELETE", f"/campaigns/{int(c['sf_id'])}", timeout=15)
        except Exception:
            resto = "La bozza su SendFox non si è lasciata eliminare: se la vedi ancora là, buttala a mano."
    if c["sf_lista"]:
        _sf().sendfox_elimina_lista(c["sf_lista"])
    return jsonify(ok=True, nota=resto)


@bp.route("/api/campagne/<int:cid>/duplica", methods=["POST"])
@solo_team
def api_duplica(cid):
    c = _campagna(cid)
    if not c:
        return errore("Questa campagna non c'è più.", 404)
    copia = {k: c[k] for k in CAMPI_BOZZA}
    for k in ("sf_liste", "sf_etichette", "sf_escludi", "sf_escludi_liste"):
        copia[k] = _lista_json(c[k])
    copia.update(oggetto=c["oggetto"][:142] + " (copia)", filtri=_json_o(c["filtri"], {}), canale=c["canale"] if c["canale"] in CANALI else "posta")
    return jsonify(ok=True, id=_scrivi(copia))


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
    """La mail com'è adesso, per l'anteprima dell'editor: non salva niente. I segnaposto del nome diventano il nome di chi guarda."""
    j = _json()
    c, err = _pulisci_campagna({**j, "oggetto": j.get("oggetto") if len(_riga(j.get("oggetto"))) >= 3 else "(oggetto da scrivere)",
                                "bottone_link": j.get("bottone_link") if _https(j.get("bottone_link")) and _riga(j.get("bottone_testo")) else "",
                                "bottone_testo": j.get("bottone_testo") if _https(j.get("bottone_link")) else ""}, anteprima=True)
    if err:
        return errore(err)
    io_ = _io_persona()
    link = "{{unsubscribe_url}}" if c["canale"] == "sendfox" else _link("prova")
    p = _prepara(c, io_, link, c["canale"], anteprima=True, mostra="posta")
    vera = _prepara(c, io_, link, c["canale"])["html"]            # il peso si misura sulla mail vera, non sull'anteprima
    avvisi, peso = _controlli(c, vera, c["canale"])
    return jsonify(oggetto=p["oggetto"], preintestazione=p["preintestazione"], html=p["html"], testo=p["testo"], per=io_["nome"],
                   peso=peso, avvisi=(c.get("errori_doc") or []) + avvisi)


def _indirizzi(v, massimo):
    """Gli indirizzi scritti dal team per una prova: lista di mail valide e distinte, oppure una frase d'errore."""
    if isinstance(v, str):
        v = re.split(r"[\s,;]+", v)
    out = []
    for x in (v if isinstance(v, list) else []):
        x = _norm(x)
        if not x:
            continue
        if not EMAIL.fullmatch(x) or len(x) > 120:
            return None, f"«{_riga(x, 60)}» non è una mail valida: correggila o toglila."
        if x not in out:
            out.append(x)
    if len(out) > massimo:
        return None, f"Per una prova si possono scrivere al massimo {massimo} indirizzi."
    return out, None


@bp.route("/api/campagne/prova", methods=["POST"])
@solo_team
def api_prova():
    """Prova dalla posta della sede: una mail a chi è entrato, oppure ai pochi indirizzi scritti dal team (`emails`)."""
    j = _json()
    c, err = _pulisci_campagna({**j, "canale": "posta"})
    if err:
        return errore(err)
    if _vuoto(_documento(c)):
        return errore("Scrivi il testo della mail prima di mandarti la prova.")
    a, err = _indirizzi(j.get("emails"), 5)
    if err:
        return errore(err)
    posta = _posta()
    if not posta["pronta"]:
        return errore("La posta non è ancora collegata: un amministratore la imposta in «Integrazioni», nella scheda «Posta (SMTP)».", 409)
    io_ = _io_persona()
    try:
        for indirizzo in (a or [g.utente["email"]]):
            _consegna(_componi(c, {**io_, "email": indirizzo}, _link("prova"), prova=True))
    except Exception as e:
        return errore("La prova non è partita. " + _riga(e, 300), 502)
    a_chi = ", ".join(a) if a else g.utente["email"]
    registro("campagna: mail di prova", f"«{c['oggetto'][:80]}» a {a_chi}")
    return jsonify(ok=True, testo=f"Prova consegnata al server per {a_chi}: controlla la casella (anche lo spam).")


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
    evento("campagna_inviata", None, campagna_id=c["id"], campagna=c["oggetto"], canale="posta", inviate=n["inviata"], errori=n["errore"] + n["incerta"], saltate=n["saltata"])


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
    """All'avvio del server: niente riparte da solo. Le campagne della posta rimaste «in corso» passano in pausa
    (quelle affidate a SendFox le manda SendFox: restano come sono)."""
    _pronto()
    d = db()
    d.execute("update campagne_destinatari set stato='incerta', motivo=? where stato='in invio'",
              ("Il server si è fermato proprio mentre questa mail partiva: non si sa se è arrivata, quindi non viene rimandata.",))
    d.execute("update campagne set stato='in pausa', prossimo=null, nota=? where stato='in corso' and canale<>'sendfox'",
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
    """Posta della sede. Senza `conferma` dice soltanto a quanti andrebbe e da quale casella. Con `conferma` e lo stesso `numero` parte."""
    c, j = _campagna(cid), _json()
    if not c:
        return errore("Questa campagna non c'è più.", 404)
    if c["stato"] != "bozza":
        return errore("Questa campagna è già partita: non si manda due volte. Se vuoi rimandarla ad altri, duplicala.", 409)
    if c["canale"] == "sendfox":
        return errore("Questa campagna è impostata per partire da SendFox: usa «Prepara su SendFox», oppure cambia il canale in «Posta della sede».", 409)
    if _vuoto(_documento(c)):
        return errore("Manca il testo della mail: scrivilo e salva prima di mandarla.")
    posta = _posta()
    p = _pubblico(_fuori(c)["filtri"])
    numero = len(p["persone"])
    if j.get("conferma") is not True:
        avvisi, peso = _controlli(c, _prepara(c, {}, _link("prova"), "posta")["html"], "posta")
        return jsonify(riepilogo=dict(**_riepilogo(p), mittente=posta["mittente"], posta_pronta=posta["pronta"], oggetto=c["oggetto"],
                                      lotto=c["lotto"], pausa=c["pausa"], durata=_durata(numero, c["lotto"], c["pausa"]), avvisi=avvisi, peso=peso))
    if not posta["pronta"]:
        return errore("La posta non è ancora collegata: un amministratore la imposta in «Integrazioni», nella scheda «Posta (SMTP)».", 409)
    if not numero:
        return errore("Con questi filtri non c'è nessuno a cui scrivere: nessun contatto con una mail valida e non disiscritto.")
    if str(j.get("numero")) != str(numero):
        return errore(f"Nel frattempo il numero dei destinatari è cambiato: adesso sono {numero}. Ricontrolla e conferma di nuovo.", 409)
    d = db()
    if d.execute("update campagne set stato='in corso', totale=?, avviata=?, avviata_da=?, mittente=?, nota=null where id=? and stato='bozza' and canale<>'sendfox'",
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
    if c["canale"] == "sendfox":
        return errore("Questa campagna è affidata a SendFox: pausa, ripresa e stop valgono solo per quelle mandate dalla posta della sede.", 409)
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


# ---------------------------------------------------------------- SendFox
#
# Il cammino di una campagna che parte da SendFox:
#   bozza --prepara--> (i nostri disiscritti disiscritti anche là; pubblico copiato in una lista; bozza salvata là; riepilogo)
#         --prova----> SendFox manda la bozza ai soli indirizzi scritti dal team
#         --invia----> «in corso» (SendFox la sta mandando) oppure «programmata»   --aggiorna--> «finita», con i numeri
# Mai due invii: l'id di SendFox è nel database prima di tutto il resto; il passaggio bozza -> «in corso» è un solo update
# con «where stato='bozza'» (chi arriva secondo trova zero righe); la richiesta d'invio parte una volta sola e non viene
# mai ripetuta da sola. Se non si sa com'è finita (rete caduta, errore 5xx) la campagna diventa «da verificare»: si legge lo
# stato su SendFox, e si torna in bozza solo se là risulta ancora una bozza.

def _errore_sf(e, codice=None):
    """Un ErroreSF come risposta: la frase, e fra quanti secondi riprovare se SendFox l'ha detto."""
    stato = codice or (429 if e.stato == 429 else 409 if e.stato in (0, 401, 402, 403) else 502)
    r = jsonify(errore=str(e), attesa=int(getattr(e, "attesa", 0) or 0), sendfox=int(getattr(e, "stato", 0) or 0))
    return r, stato


def _errori_sf():
    I = _sf()
    return I.ErroreSF, I.Errore


def _sf_dati(c, lista_dedicata=None):
    """I campi della bozza come li vuole SendFox (POST e PATCH /campaigns)."""
    pezzi = _prepara(c, {}, "{{unsubscribe_url}}", "sendfox")
    liste, etichette, escludi, escludi_liste = (_lista_json(c.get(k)) for k in ("sf_liste", "sf_etichette", "sf_escludi", "sf_escludi_liste"))
    if c.get("sf_pubblico") == "filtri":
        liste, etichette = ([int(lista_dedicata)] if lista_dedicata else []), []
    dati = dict(title=f"{_riga(c['oggetto'], 120)} · sede n. {c['id']}", subject=pezzi["oggetto"][:191], preview_text=pezzi["preintestazione"][:191],
                html=pezzi["html"], from_name=_riga(c.get("sf_mittente_nome") or nucleo.imp("nome_sede"), 100),
                lists=liste, excluded_lists=escludi_liste, to_contact_tags=etichette, excluded_contact_tags=escludi)
    if c.get("sf_mittente_email"):
        dati["from_email"] = c["sf_mittente_email"]
    if c.get("sf_rispondi"):
        dati["reply_to_email"] = c["sf_rispondi"]
    return dati


def _impronta(c, dati):
    """Cambia se cambia qualunque cosa di ciò che partirebbe: contenuto, mittente, pubblico, bozza di SendFox."""
    return hashlib.sha256(json.dumps([c.get("sf_id"), dati], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:32]


def _impronta_pubblico(p):
    return hashlib.sha256("\n".join(sorted(x["email"] for x in p["persone"])).encode()).hexdigest()[:32]


def _da_allineare():
    """I nostri disiscritti che SendFox non sa ancora (o che non conosceva una settimana fa: si richiede)."""
    vecchio = (datetime.now() - timedelta(days=7)).isoformat(timespec="seconds")
    return [r["email"] for r in righe("select d.email from campagne_disiscritti d left join campagne_sf_allineati a on a.email=d.email "
                                      "where a.email is null or (a.noto=0 and a.quando < ?) order by d.quando, d.email", (vecchio,))]


def _allinea(massimo=ALLINEA_PER_GIRO):
    """Disiscrive su SendFox un po' dei nostri disiscritti. -> quanti ne restano. Solleva ErroreSF."""
    I, d = _sf(), db()
    coda = _da_allineare()
    for email in coda[:massimo]:
        noto = I.sendfox_disiscrivi(email)
        d.execute("insert or replace into campagne_sf_allineati(email, quando, noto) values(?,?,?)", (email, ora(), 1 if noto else 0))
        d.commit()
    return max(0, len(coda) - massimo)


def _sf_salva_bozza(c):
    """Crea o aggiorna la bozza su SendFox e salva SUBITO il suo id. -> (campagna aggiornata, dati mandati, risposta)."""
    I, d = _sf(), db()
    ErroreSF, _ = _errori_sf()
    dati = _sf_dati(c, c.get("sf_lista"))
    try:
        r = I.sendfox_campagna_salva(c.get("sf_id"), dati)
    except ErroreSF as e:
        if not (c.get("sf_id") and e.stato == 404):
            raise
        # la bozza è stata buttata dal sito di SendFox: se ne fa una nuova
        d.execute("update campagne set sf_id=null where id=? and stato='bozza'", (c["id"],))
        d.commit()
        r = I.sendfox_campagna_salva(None, dati)
    if not c.get("sf_id") or int(c["sf_id"]) != int(r["id"]):
        d.execute("update campagne set sf_id=? where id=? and stato='bozza'", (int(r["id"]), c["id"]))
        d.commit()
    return _campagna(c["id"]), dati, r


def _nomi(ids, elenco, cosa):
    per_id = {int(x["id"]): x for x in elenco if str(x.get("id")).isdigit()}
    return [dict(id=i, nome=per_id[i]["nome"] if i in per_id else f"{cosa} n. {i} (non la trovo più su SendFox)",
                 conta=(per_id[i].get("iscritti") if "iscritti" in per_id.get(i, {}) else per_id.get(i, {}).get("contatti")), manca=i not in per_id) for i in ids]


def _sf_bozza_ok(c):
    if not c:
        return None, errore("Questa campagna non c'è più.", 404)
    if c["canale"] != "sendfox":
        return None, errore("Questa campagna è impostata per partire dalla posta della sede, non da SendFox.", 409)
    if c["stato"] != "bozza":
        return None, errore("Questa campagna è già partita: non si manda due volte. Se vuoi rimandarla ad altri, duplicala.", 409)
    if _vuoto(_documento(c)):
        return None, errore("La mail è vuota: aggiungi almeno un blocco con del testo e salva.")
    if not _sf_pronto():
        return None, errore("SendFox non è ancora collegato: manca il token. Lo imposta un amministratore in «Integrazioni», nella scheda «SendFox».", 409)
    return c, None


@bp.route("/api/campagne/sendfox")
@solo_team
def api_sendfox():
    """Liste ed etichette di SendFox per scegliere a chi mandare. Mai il token."""
    if not _sf_pronto():
        return jsonify(pronto=False, liste=[], etichette=[], account=dict(nome="", email=""), errore="")
    I = _sf()
    ErroreSF, Errore = _errori_sf()
    fresco = request.args.get("aggiorna") == "1"
    out = dict(pronto=True, liste=[], etichette=[], account=dict(nome="", email=""), errore="", senza_etichette=False)
    try:
        out["liste"] = I.sendfox_liste(fresco)
    except Errore as e:
        out["errore"] = str(e)
        return jsonify(out)
    try:
        out["etichette"] = I.sendfox_etichette(fresco)
    except Errore:
        out["senza_etichette"] = True          # le etichette sono un di più: senza, si mandano le liste
    try:
        out["account"] = I.sendfox_account()
    except Errore:
        pass
    return jsonify(out)


@bp.route("/api/campagne/<int:cid>/sf/prepara", methods=["POST"])
@solo_team
def api_sf_prepara(cid):
    """Un passo alla volta, senza far aspettare: finché risponde `ancora` la pagina richiama (dopo `attendi` secondi).
    Alla fine c'è il `riepilogo` da confermare."""
    c, err = _sf_bozza_ok(_campagna(cid))
    if err:
        return err
    I, d = _sf(), db()
    ErroreSF, Errore = _errori_sf()
    try:
        # 1. chi si è disiscritto da noi non deve ricevere niente nemmeno da SendFox
        coda = len(_da_allineare())
        if coda:
            try:
                restano = _allinea()
            except ErroreSF as e:
                if e.stato == 429 and 0 < e.attesa <= 120:
                    return jsonify(ancora=True, fase="disiscritti", attendi=e.attesa + 1, restano=len(_da_allineare()),
                                   testo="SendFox chiede di rallentare: aspetto un momento e continuo.")
                raise
            if restano:
                return jsonify(ancora=True, fase="disiscritti", attendi=16, restano=restano,
                               testo=f"Sto dicendo a SendFox chi si è disiscritto da noi: ne mancano {restano}.")
        # 2. pubblico scelto con i filtri di qui: va copiato in una lista di SendFox fatta apposta
        pubblico = None
        if c["sf_pubblico"] == "filtri":
            p = _pubblico(_fuori(c)["filtri"])
            if not p["persone"]:
                return errore("Con questi filtri non c'è nessuno a cui scrivere: nessun contatto con una mail valida e non disiscritto.")
            imp_p = _impronta_pubblico(p)
            fatto = _json_o(c["sf_riepilogo"], {}).get("pubblico")
            lavoro = I.sendfox_lavoro(c["sf_lavoro"])
            if lavoro and lavoro["stato"] == "in corso":
                return jsonify(ancora=True, fase="copia", attendi=2, fatti=lavoro["fatti"], totale=lavoro["totale"],
                               testo=f"Sto copiando i contatti nella lista di SendFox: {lavoro['fatti']} su {lavoro['totale']}.")
            if lavoro and lavoro["stato"] == "errore" and fatto != imp_p:
                d.execute("update campagne set sf_lavoro=null where id=?", (cid,))
                d.commit()
                return errore("La copia dei contatti su SendFox si è fermata: " + _riga(lavoro["esito"], 300) + " Riprova.", 502)
            if fatto != imp_p or not c["sf_lista"]:
                if not lavoro or lavoro["stato"] != "finito" or _json_o(c["sf_riepilogo"], {}).get("in_copia") != imp_p:
                    altro = I.sendfox_lavoro_in_corso()
                    if altro:
                        return jsonify(ancora=True, fase="copia", attendi=3, fatti=0, totale=len(p["persone"]),
                                       testo="C'è già una copia di contatti verso SendFox in corso: aspetto che finisca.")
                    if c["sf_lista"]:
                        I.sendfox_elimina_lista(c["sf_lista"])       # il pubblico è cambiato: lista nuova, la vecchia si butta
                    lista = I.sendfox_crea_lista(f"Sede · campagna {cid} · {_riga(c['oggetto'], 60)} · {datetime.now():%d-%m-%Y %H.%M}")
                    d.execute("update campagne set sf_lista=?, sf_lavoro=null, sf_impronta=null, sf_riepilogo=? where id=? and stato='bozza'",
                              (lista, json.dumps(dict(in_copia=imp_p)), cid))
                    d.commit()
                    lid = I.sendfox_copia_in_lista([dict(nome=x["nome"], cognome=x["cognome"], email=x["email"]) for x in p["persone"]], lista, g.utente["nome"])
                    d.execute("update campagne set sf_lavoro=? where id=?", (lid, cid))
                    d.commit()
                    return jsonify(ancora=True, fase="copia", attendi=1, fatti=0, totale=len(p["persone"]),
                                   testo=f"Ho creato la lista su SendFox e sto copiando {len(p['persone'])} contatti.")
            pubblico = dict(impronta=imp_p, **_riepilogo(p))
            c = _campagna(cid)
        # 3. la bozza su SendFox (l'id viene salvato appena c'è)
        c, dati, risposta = _sf_salva_bozza(c)
        # 4. il riepilogo da confermare
        avvisi, peso = _controlli(c, dati["html"], "sendfox")
        tornato = risposta.get("html") if isinstance(risposta.get("html"), str) else ""
        if tornato and "<table" not in tornato:
            avvisi.insert(0, "SendFox ha salvato la mail togliendo l'impaginazione (le tabelle): mandati una prova e guardala bene prima di inviare.")
        if tornato and "{{unsubscribe_url}}" not in tornato and "unsubscribe" not in tornato.lower():
            avvisi.insert(0, "Nella bozza salvata da SendFox non trovo più il link per disiscriversi: mandati una prova e controlla in fondo alla mail.")
        liste = etichette = escludi = escludi_liste = []
        conta, conta_nota = None, ""
        if c["sf_pubblico"] == "filtri":
            try:
                x = I.sendfox_lista(c["sf_lista"])
                liste = [dict(id=c["sf_lista"], nome=x["nome"], conta=x["iscritti"], manca=False)]
                conta = x["iscritti"] if isinstance(x["iscritti"], int) else None
            except Errore:
                liste = [dict(id=c["sf_lista"], nome="Lista creata per questa campagna", conta=None, manca=False)]
            if conta is not None and conta < pubblico["conta"]:
                conta_nota = (f"Dei {pubblico['conta']} contatti scelti, su SendFox ne risultano iscritti {conta}: gli altri là sono disiscritti, "
                              "respinti o non ancora confermati, e non la riceveranno.")
        else:
            tutte = I.sendfox_liste(True)
            liste, escludi_liste = _nomi(dati["lists"], tutte, "Lista"), _nomi(dati["excluded_lists"], tutte, "Lista")
            if dati["to_contact_tags"] or dati["excluded_contact_tags"]:
                tag = I.sendfox_etichette(True)
                etichette, escludi = _nomi(dati["to_contact_tags"], tag, "Etichetta"), _nomi(dati["excluded_contact_tags"], tag, "Etichetta")
            mancano = [x["nome"] for x in liste + etichette + escludi + escludi_liste if x["manca"]]
            if mancano:
                return errore("Su SendFox non trovo più: " + "; ".join(mancano[:4]) + ". Togli questa scelta da «A chi» e riprova.", 409)
            numeri = [x["conta"] for x in liste + etichette]
            if numeri and all(isinstance(n, int) for n in numeri):
                conta = sum(numeri)
                if len(numeri) > 1 or escludi or escludi_liste:
                    conta_nota = "È il numero più alto possibile: chi sta in più liste la riceve una volta sola, e gli esclusi vanno tolti."
        if not dati["lists"] and not dati["to_contact_tags"]:
            avvisi.insert(0, "Non hai ancora scelto a chi mandarla: puoi fare la prova, ma per inviare serve almeno una lista o un'etichetta.")
        account = dict(nome="", email="")
        try:
            account = I.sendfox_account()
        except Errore:
            pass
        riepilogo = dict(impronta=_impronta(c, dati), oggetto=dati["subject"], preintestazione=dati["preview_text"],
                         mittente_nome=risposta.get("from_name") or dati["from_name"],
                         mittente_email=risposta.get("from_email") or dati.get("from_email") or account["email"],
                         rispondi=risposta.get("reply_to_email") or dati.get("reply_to_email") or "", account=account["email"],
                         liste=liste, etichette=etichette, escludi=escludi, escludi_liste=escludi_liste, conta=conta, conta_nota=conta_nota,
                         da_filtri=pubblico, pubblico=(pubblico or {}).get("impronta"), puo_partire=bool(dati["lists"] or dati["to_contact_tags"]),
                         avvisi=avvisi, peso=peso, sf_id=c["sf_id"], quando=ora())
        d.execute("update campagne set sf_impronta=?, sf_riepilogo=? where id=? and stato='bozza'", (riepilogo["impronta"], json.dumps(riepilogo, ensure_ascii=False), cid))
        d.commit()
        return jsonify(ancora=False, riepilogo=riepilogo, campagna=_fuori(_campagna(cid), intera=True))
    except ErroreSF as e:
        return _errore_sf(e)
    except Errore as e:
        return errore(str(e), 502)


@bp.route("/api/campagne/<int:cid>/sf/prova", methods=["POST"])
@solo_team
def api_sf_prova(cid):
    """SendFox manda la bozza ai soli indirizzi scritti qui: il pubblico della campagna non viene toccato."""
    c, err = _sf_bozza_ok(_campagna(cid))
    if err:
        return err
    a, err = _indirizzi(_json().get("emails"), 30)
    if err:
        return errore(err)
    if not a:
        return errore("Scrivi almeno un indirizzo a cui mandare la prova.")
    I = _sf()
    ErroreSF, Errore = _errori_sf()
    try:
        c, dati, _r = _sf_salva_bozza(c)
        r = I.sendfox_prova(c["sf_id"], a)
    except ErroreSF as e:
        if e.incerto:
            return errore(str(e) + " Non so se la prova è partita: guarda nella casella prima di chiederne un'altra (SendFox ne concede 30 al giorno).", 502)
        return _errore_sf(e)
    except Errore as e:
        return errore(str(e), 502)
    r = r if isinstance(r, dict) else {}
    andata = [x for x in (r.get("sent_to") or []) if isinstance(x, str)][:30] or a
    if r.get("sent") is False:
        return errore("SendFox dice di non aver mandato la prova." + (" " + _riga(r.get("notice"), 200) if r.get("notice") else ""), 502)
    registro("campagna: prova da SendFox", f"«{c['oggetto'][:80]}» a {', '.join(andata)[:200]}")
    nota = ""
    if set(andata) != set(a):
        nota = " SendFox l'ha mandata solo a questi indirizzi (con il piano gratuito la prova va soltanto alla mail dell'account)."
    return jsonify(ok=True, mandata_a=andata, avviso=_riga(r.get("notice"), 200),
                   testo=f"Prova mandata da SendFox a {', '.join(andata)}: controlla la casella (anche lo spam).{nota}", campagna=_fuori(c, intera=True))


def _quando_utc(v):
    """«2026-12-20T09:30» nell'ora del server -> (ora locale ISO, ora UTC con la Z) oppure (None, frase d'errore)."""
    try:
        locale = datetime.fromisoformat(str(v or "")[:16])
    except ValueError:
        return None, "Scrivi giorno e ora dell'invio, per esempio 20 dicembre alle 9:30."
    if locale.tzinfo is not None:
        return None, "Scrivi giorno e ora dell'invio senza fuso orario."
    adesso = datetime.now()
    if locale < adesso + timedelta(minutes=5):
        return None, "L'ora dell'invio deve essere almeno fra cinque minuti. Se vuoi mandarla adesso, scegli «Manda subito»."
    if locale > adesso + timedelta(days=365):
        return None, "L'invio si può programmare al massimo a un anno da oggi."
    return locale.isoformat(timespec="minutes"), locale.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@bp.route("/api/campagne/<int:cid>/sf/invia", methods=["POST"])
@solo_team
def api_sf_invia(cid):
    """La conferma. Serve l'`impronta` del riepilogo appena visto: se nel frattempo è cambiato qualcosa non parte.
    Con `quando` (giorno e ora) l'invio viene programmato su SendFox invece di partire subito."""
    c, err = _sf_bozza_ok(_campagna(cid))
    if err:
        return err
    j, I, d = _json(), _sf(), db()
    ErroreSF, Errore = _errori_sf()
    if j.get("conferma") is not True:
        return errore("Per mandare serve la conferma dopo aver letto il riepilogo.")
    if not c["sf_id"] or not c["sf_impronta"]:
        return errore("Prima prepara la campagna su SendFox e leggi il riepilogo.", 409)
    dati = _sf_dati(c, c["sf_lista"])
    cambiato = "Dopo il riepilogo è cambiato qualcosa (il testo, il mittente o a chi va): preparala di nuovo e ricontrolla prima di mandare."
    if str(j.get("impronta") or "") != c["sf_impronta"] or _impronta(c, dati) != c["sf_impronta"]:
        return errore(cambiato, 409)
    if not dati["lists"] and not dati["to_contact_tags"]:
        return errore("Scegli almeno una lista o un'etichetta di SendFox a cui mandarla.")
    if c["sf_pubblico"] == "filtri":
        lavoro = I.sendfox_lavoro(c["sf_lavoro"])
        if not c["sf_lista"] or (lavoro and lavoro["stato"] != "finito") or \
                _impronta_pubblico(_pubblico(_fuori(c)["filtri"])) != _json_o(c["sf_riepilogo"], {}).get("pubblico"):
            return errore("Dopo il riepilogo sono cambiate le persone scelte con i filtri: preparala di nuovo e ricontrolla prima di mandare.", 409)
    if _da_allineare():
        return errore("Nel frattempo qualcuno si è disiscritto: prepara di nuovo la campagna, così SendFox lo viene a sapere prima dell'invio.", 409)
    locale = utc = None
    if j.get("quando"):
        locale, utc = _quando_utc(j.get("quando"))
        if not locale:
            return errore(utc)
        if not dati["lists"]:
            return errore("Per programmare l'invio SendFox vuole almeno una lista (le sole etichette non bastano).")
    # da qui in poi una sola richiesta può passare: chi arriva secondo trova la campagna non più in bozza
    riepilogo = _json_o(c["sf_riepilogo"], {})
    if d.execute("update campagne set stato='in corso', sf_stato='chiesto', avviata=?, avviata_da=?, mittente=?, totale=?, nota=null, programmata=? "
                 "where id=? and stato='bozza' and canale='sendfox' and sf_id=? and sf_impronta=?",
                 (ora(), g.utente["nome"], _riga(riepilogo.get("mittente_email"), 120), int(riepilogo.get("conta") or 0), locale,
                  cid, c["sf_id"], c["sf_impronta"])).rowcount != 1:
        d.commit()
        return errore("Questa campagna è già partita: non si manda due volte.", 409)
    d.commit()
    a_chi = ", ".join(x["nome"] for x in (riepilogo.get("liste") or []) + (riepilogo.get("etichette") or []))[:160]
    try:
        if utc:
            I.sf_chiama("PATCH", f"/campaigns/{int(c['sf_id'])}", {"scheduled_at": utc}, timeout=30, aspetta=0)
        else:
            I.sendfox_manda(c["sf_id"])
    except ErroreSF as e:
        if e.incerto:
            d.execute("update campagne set stato='incerta', nota=? where id=? and stato='in corso' and sf_stato='chiesto'",
                      ("Ho chiesto l'invio a SendFox ma non ho avuto risposta: non so se è partita. Non la rimando: premi «Controlla su SendFox».", cid))
            d.commit()
            registro("campagna: invio da verificare", f"«{c['oggetto'][:80]}»: {_riga(e, 160)}")
            try:
                _sf_leggi(_campagna(cid))
            except Errore:
                pass
            return jsonify(errore=str(e) + " Non so se la campagna è partita: non la rimando. Premi «Controlla su SendFox».", campagna=_fuori(_campagna(cid), intera=True)), 502
        if e.stato == 409 and not utc:
            # «già mandata o programmata»: per SendFox l'invio c'è già. Non si torna in bozza: si legge com'è messa.
            d.execute("update campagne set stato='incerta', nota=? where id=? and stato='in corso' and sf_stato='chiesto'",
                      ("SendFox dice che questa campagna era già stata mandata o programmata.", cid))
            d.commit()
            try:
                _sf_leggi(_campagna(cid))
            except Errore:
                pass
            return jsonify(ok=True, campagna=_fuori(_campagna(cid), intera=True))
        # un no chiaro: non è partito niente, si torna in bozza
        d.execute("update campagne set stato='bozza', sf_stato=null, avviata=null, avviata_da=null, programmata=null, nota=? "
                  "where id=? and stato='in corso' and sf_stato='chiesto'", ("Non è partita. " + _riga(e, 400), cid))
        d.commit()
        return _errore_sf(e)
    if utc:
        d.execute("update campagne set stato='programmata', sf_stato='programmata' where id=? and stato='in corso' and sf_stato='chiesto'", (cid,))
        d.commit()
        registro("campagna programmata", f"«{c['oggetto'][:80]}» su SendFox per il {locale.replace('T', ' alle ')}, a: {a_chi}")
    else:
        d.execute("update campagne set sf_stato='in invio' where id=? and stato='in corso' and sf_stato='chiesto'", (cid,))
        d.commit()
        registro("campagna affidata a SendFox", f"«{c['oggetto'][:80]}» a: {a_chi}")
    return jsonify(ok=True, campagna=_fuori(_campagna(cid), intera=True))


def _numero(v):
    return int(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0


def _sf_numeri(c):
    """Legge da SendFox i numeri di una campagna mandata e li salva. Solleva ErroreSF."""
    j = _sf().sendfox_numeri(c["sf_id"])
    j = j if isinstance(j, dict) else {}
    link = []
    for x in (j.get("link_stats") if isinstance(j.get("link_stats"), list) else [])[:10]:
        if isinstance(x, dict) and isinstance(x.get("url"), str):
            link.append(dict(url=_riga(x["url"], 300), volte=_numero(x.get("clicks"))))
    n = dict(inviate=_numero(j.get("sent_count")), aperte=_numero(j.get("unique_open_count")), cliccate=_numero(j.get("unique_click_count")),
             disiscritti=_numero(j.get("unsubscribe_count")), rimbalzi=_numero(j.get("bounce_count")), spam=_numero(j.get("spam_count")), link=link)
    db().execute("update campagne set sf_numeri=?, sf_letto=?, totale=case when ? > 0 then ? else totale end where id=?",
                 (json.dumps(n, ensure_ascii=False), ora(), n["inviate"], n["inviate"], c["id"]))
    db().commit()
    return n


def _sf_disiscritti(c, n):
    """Chi si è disiscritto su SendFox da questa campagna entra fra i nostri disiscritti, con origine «sendfox»."""
    gia = una("select count(*) n from campagne_disiscritti where campagna_id=? and origine='sendfox'", (c["id"],))["n"]
    if n["disiscritti"] <= gia:
        return 0
    d, nuovi = db(), 0
    for x in _sf().sendfox_coinvolti(c["sf_id"], "unsubscribed"):
        email = _norm(x.get("email"))[:120]
        if not EMAIL.fullmatch(email):
            continue
        nuovi += d.execute("insert or ignore into campagne_disiscritti(email, quando, origine, campagna_id, nota) values(?,?,'sendfox',?,?)",
                           (email, ora(), c["id"], "si è disiscritta da una mail mandata con SendFox")).rowcount
        d.execute("insert or replace into campagne_sf_allineati(email, quando, noto) values(?,?,1)", (email, ora()))
    d.commit()
    return nuovi


def _sf_leggi(c):
    """Guarda su SendFox com'è messa una campagna affidata a loro e aggiorna la nostra. -> frase da mostrare. Solleva ErroreSF."""
    d, cid = db(), c["id"]
    if not c["sf_id"] or c["canale"] != "sendfox" or c["stato"] == "bozza":
        return ""
    j = _sf().sendfox_campagna(c["sf_id"])
    j = j if isinstance(j, dict) else {}
    mandata, programmata = j.get("sent_at"), j.get("scheduled_at")
    if mandata:
        n = _sf_numeri(c)          # prima i numeri: se SendFox non risponde non cambia niente e si riprova
        primo = d.execute("update campagne set stato='finita', sf_stato='mandata', finita=?, prossimo=null, programmata=null, nota=null "
                          "where id=? and stato in ('in corso','programmata','incerta')", (ora(), cid)).rowcount == 1
        d.commit()
        if primo:
            registro("campagna finita", f"«{c['oggetto'][:80]}» mandata da SendFox: {n['inviate']} inviate", c["avviata_da"] or "sistema")
            evento("campagna_inviata", None, campagna_id=cid, campagna=c["oggetto"], canale="sendfox", inviate=n["inviate"], errori=n["rimbalzi"], saltate=0)
        nuovi = _sf_disiscritti(c, n)
        return "Numeri aggiornati da SendFox." + (" Una persona si è disiscritta: da adesso non riceve più niente nemmeno da qui." if nuovi == 1 else
                                                 f" {nuovi} persone si sono disiscritte: da adesso non ricevono più niente nemmeno da qui." if nuovi else "")
    if programmata:
        if c["stato"] == "incerta":
            if c["programmata"]:
                d.execute("update campagne set stato='programmata', sf_stato='programmata', nota=null where id=? and stato='incerta'", (cid,))
            else:
                d.execute("update campagne set stato='in corso', sf_stato='in invio', nota=null where id=? and stato='incerta'", (cid,))
            d.commit()
            return "SendFox l'ha presa in carico: l'invio c'è."
        return "È programmata su SendFox." if c["stato"] == "programmata" else "SendFox la sta ancora mandando: riprova fra qualche minuto."
    if c["stato"] == "incerta":
        d.execute("update campagne set nota=? where id=? and stato='incerta'",
                  ("Su SendFox risulta ancora una bozza: non è partita. Puoi riportarla in bozza e mandarla di nuovo.", cid))
        d.commit()
        return "Su SendFox risulta ancora una bozza: non è partita."
    if c["stato"] == "programmata":
        d.execute("update campagne set stato='incerta', nota=? where id=? and stato='programmata'",
                  ("Su SendFox questa campagna non risulta più programmata: forse la programmazione è stata tolta dal loro sito. Puoi riportarla in bozza.", cid))
        d.commit()
        return "Su SendFox non risulta più programmata."
    return "SendFox non l'ha ancora segnata come mandata: riprova fra qualche minuto."


@bp.route("/api/campagne/<int:cid>/sf/aggiorna", methods=["POST"])
@solo_team
def api_sf_aggiorna(cid):
    """«Aggiorna» e «Controlla su SendFox»: legge lo stato e i numeri. Non manda mai niente."""
    c = _campagna(cid)
    if not c:
        return errore("Questa campagna non c'è più.", 404)
    if c["canale"] != "sendfox" or not c["sf_id"] or c["stato"] == "bozza":
        return errore("Questa campagna non è stata affidata a SendFox.", 409)
    ErroreSF, Errore = _errori_sf()
    try:
        frase = _sf_leggi(c)
    except ErroreSF as e:
        return _errore_sf(e)
    except Errore as e:
        return errore(str(e), 502)
    return jsonify(ok=True, testo=frase, campagna=_fuori(_campagna(cid), intera=True))


def _sf_torna_bozza(c, perche):
    d = db()
    n = d.execute("update campagne set stato='bozza', sf_stato=null, avviata=null, avviata_da=null, programmata=null, sf_impronta=null, nota=? "
                  "where id=? and stato in ('incerta','programmata')", (perche, c["id"])).rowcount
    d.commit()
    return n == 1


@bp.route("/api/campagne/<int:cid>/sf/<comando>", methods=["POST"])
@solo_team
def api_sf_comando(cid, comando):
    """annulla: toglie la programmazione su SendFox e torna in bozza. bozza: riporta in bozza una campagna «da verificare»,
    ma solo dopo aver letto su SendFox che là è ancora una bozza."""
    c = _campagna(cid)
    if not c:
        return errore("Questa campagna non c'è più.", 404)
    if comando not in ("annulla", "bozza"):
        return errore("Comando sconosciuto.", 404)
    if c["canale"] != "sendfox" or not c["sf_id"]:
        return errore("Questa campagna non è stata affidata a SendFox.", 409)
    I = _sf()
    ErroreSF, Errore = _errori_sf()
    try:
        if comando == "annulla":
            if c["stato"] != "programmata":
                return errore("Si può annullare solo un invio programmato che non è ancora partito.", 409)
            try:
                I.sf_chiama("PATCH", f"/campaigns/{int(c['sf_id'])}", {"scheduled_at": None}, timeout=30, aspetta=0)
            except ErroreSF as e:
                if e.stato == 409:
                    _sf_leggi(c)
                    return jsonify(errore="Troppo tardi: SendFox l'ha già mandata.", campagna=_fuori(_campagna(cid), intera=True)), 409
                raise
            _sf_torna_bozza(c, f"Invio programmato annullato da {g.utente['nome']}.")
            registro("campagna: invio programmato annullato", f"«{c['oggetto'][:80]}»")
            return jsonify(ok=True, testo="Invio annullato: la campagna è tornata in bozza.", campagna=_fuori(_campagna(cid), intera=True))
        if c["stato"] != "incerta":
            return errore("Si può riportare in bozza solo una campagna da verificare.", 409)
        j = I.sendfox_campagna(c["sf_id"])
        if not isinstance(j, dict) or j.get("sent_at") or j.get("scheduled_at"):
            frase = _sf_leggi(c)
            return jsonify(errore="Non la riporto in bozza: su SendFox risulta mandata o in partenza. " + frase, campagna=_fuori(_campagna(cid), intera=True)), 409
        _sf_torna_bozza(c, "Su SendFox era ancora una bozza: non è partita. Puoi prepararla e mandarla di nuovo.")
        registro("campagna riportata in bozza", f"«{c['oggetto'][:80]}»: su SendFox non era partita")
        return jsonify(ok=True, testo="Riportata in bozza: su SendFox non era partita.", campagna=_fuori(_campagna(cid), intera=True))
    except ErroreSF as e:
        return _errore_sf(e)
    except Errore as e:
        return errore(str(e), 502)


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
    if r["origine"] == "sendfox":
        return errore("Questa persona si è disiscritta da una mail mandata con SendFox: solo lei può cambiare idea, iscrivendosi di nuovo.", 403)
    if r["origine"] != "team":
        return errore("Questa persona si è disiscritta da sola: solo lei può cambiare idea, dal link che trova nelle mail ricevute.", 403)
    db().execute("delete from campagne_disiscritti where email=? and origine='team'", (email,))
    db().execute("delete from campagne_sf_allineati where email=?", (email,))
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
        d.execute("delete from campagne_sf_allineati where email=?", (email,))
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
