"""Strumenti: le cose utili che il team mette a disposizione di soci ed esterni.

Uno strumento è una scheda con titolo, descrizione, icona e un tipo:
link esterno (solo https), pagina di testo, file da scaricare, video (YouTube o Vimeo), calcolatrice.
Si ordinano, si dividono in categorie, restano in bozza finché non si pubblicano e si possono riservare
ad alcuni livelli. Ogni apertura viene contata (tabella strumenti_aperture) per le statistiche.

La calcolatrice è fatta dal team: campi numerici e UNA formula con + - * / e parentesi. La formula viene
letta da un piccolo analizzatore scritto qui sotto: niente eval, niente nomi che non siano i campi, niente funzioni.
"""
import json
import math
import os
import re
import secrets
import zipfile
from datetime import datetime, timedelta

from flask import Blueprint, g, jsonify, request, send_file

import nucleo
from nucleo import (FILE, accesso, db, errore, evento, innesco, ora, registro, righe, riquadro, schema, solo_team, testo, una)

bp = Blueprint("strumenti", __name__)
nucleo.area("strumenti", "Strumenti")

CARTELLA = os.path.join(FILE, "strumenti")
MASSIMO = 20 * 1024 * 1024
TIPI = {"link": "Link", "pagina": "Pagina di testo", "file": "File da scaricare", "video": "Video", "calcolo": "Calcolatrice"}
ICONE = ("attrezzo", "calcolo", "documento", "link", "video", "libro", "euro", "calendario", "scudo", "cuore", "lampadina", "stella")
COLORI = ("verde", "blu", "oro", "rosso")
MIME = {"pdf": "application/pdf", "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "zip": "application/zip"}

schema("""
create table if not exists strumenti(id integer primary key, titolo text not null, descrizione text not null default '',
  tipo text not null default 'link', icona text not null default 'attrezzo', colore text not null default 'verde',
  categoria text not null default '', stato text not null default 'bozza', ordine int not null default 0,
  link text, testo text not null default '', file text, file_nome text, file_tipo text, file_peso int not null default 0,
  video_tipo text, video_rif text, video_url text, calcolo text, creato text not null, aggiornato text not null);
create table if not exists strumenti_aperture(id integer primary key, strumento_id int not null references strumenti(id) on delete cascade,
  utente_id int, contatto_id int, quando text not null);
create index if not exists strumenti_aperture_s on strumenti_aperture(strumento_id, quando);
""")

innesco("strumento_aperto", "Una persona ha aperto uno strumento", ["strumento_id"])


# ---------------------------------------------------------------- la formula della calcolatrice

class FormulaSbagliata(Exception):
    """La formula non si può usare: il messaggio dice perché."""


NOME = re.compile(r"[a-z][a-z0-9_]{0,29}")
PEZZI = re.compile(r"\s*(?:(\d+(?:[.,]\d+)?)|([A-Za-z_][A-Za-z0-9_]*)|(.))")


def nome_valido(n):
    return bool(NOME.fullmatch(n or "")) and "__" not in n


def leggi_formula(formula, campi):
    """Trasforma la formula in un albero di operazioni. Ammessi: numeri, nomi dei campi, + - * / e parentesi.
    -> albero (tuple annidate). Solleva FormulaSbagliata. Non esegue niente e non usa eval."""
    formula = (formula or "").strip()
    if not formula:
        raise FormulaSbagliata("Scrivi la formula.")
    if len(formula) > 300:
        raise FormulaSbagliata("La formula è troppo lunga (massimo 300 caratteri).")
    campi = set(campi)
    pezzi, pos = [], 0
    while pos < len(formula):
        m = PEZZI.match(formula, pos)
        if not m:
            break
        pos = m.end()
        if m.group(1):
            pezzi.append(("n", float(m.group(1).replace(",", "."))))
        elif m.group(2):
            n = m.group(2)
            if "__" in n or n not in campi:
                raise FormulaSbagliata(f"«{n}» non è il nome di un campo. Nella formula si possono usare solo i nomi dei campi, "
                                       "i numeri e i segni + - * / ( ).")
            pezzi.append(("c", n))
        elif m.group(3) in "+-*/()":
            pezzi.append((m.group(3), None))
        else:
            raise FormulaSbagliata(f"Il segno «{m.group(3)}» non si può usare. Sono ammessi solo + - * / e le parentesi.")
    if len(pezzi) > 200:
        raise FormulaSbagliata("La formula ha troppi pezzi: semplificala.")
    i = [0]

    def qui():
        return pezzi[i[0]] if i[0] < len(pezzi) else (None, None)

    def somma(liv):
        a = prodotto(liv)
        while qui()[0] in ("+", "-"):
            op = qui()[0]
            i[0] += 1
            a = (op, a, prodotto(liv))
        return a

    def prodotto(liv):
        a = segno(liv)
        while qui()[0] in ("*", "/"):
            op = qui()[0]
            i[0] += 1
            a = (op, a, segno(liv))
        return a

    def segno(liv):
        if liv > 40:
            raise FormulaSbagliata("Troppe parentesi una dentro l'altra.")
        if qui()[0] in ("+", "-"):
            op = qui()[0]
            i[0] += 1
            v = segno(liv + 1)
            return ("neg", v) if op == "-" else v
        return base(liv)

    def base(liv):
        t, v = qui()
        if t in ("n", "c"):
            i[0] += 1
            if qui()[0] == "(":
                raise FormulaSbagliata("Le funzioni non si possono usare: per moltiplicare scrivi il segno * prima della parentesi.")
            if qui()[0] in ("n", "c"):
                raise FormulaSbagliata("Fra due valori manca un segno (+ - * /).")
            return (t, v)
        if t == "(":
            i[0] += 1
            a = somma(liv + 1)
            if qui()[0] != ")":
                raise FormulaSbagliata("Manca una parentesi chiusa.")
            i[0] += 1
            if qui()[0] in ("n", "c", "("):
                raise FormulaSbagliata("Dopo una parentesi chiusa serve un segno (+ - * /).")
            return a
        if t == ")":
            raise FormulaSbagliata("C'è una parentesi chiusa di troppo.")
        raise FormulaSbagliata("La formula è incompleta: controlla i segni e le parentesi.")

    albero = somma(0)
    if i[0] != len(pezzi):
        raise FormulaSbagliata("C'è una parentesi chiusa di troppo." if qui()[0] == ")" else "La formula non si legge: controlla i segni.")
    return albero


def calcola(albero, valori):
    """Calcola l'albero con i valori dei campi. Solo le quattro operazioni."""
    t = albero[0]
    if t == "n":
        return albero[1]
    if t == "c":
        return float(valori[albero[1]])
    if t == "neg":
        return -calcola(albero[1], valori)
    a, b = calcola(albero[1], valori), calcola(albero[2], valori)
    if t == "+":
        r = a + b
    elif t == "-":
        r = a - b
    elif t == "*":
        r = a * b
    else:
        if b == 0:
            raise FormulaSbagliata("Con questi numeri la formula divide per zero: cambia i valori.")
        r = a / b
    if not math.isfinite(r) or abs(r) > 1e15:
        raise FormulaSbagliata("Il risultato è troppo grande: controlla i numeri.")
    return r


def _numero(v):
    """Un numero scritto all'italiana («1.250,50») o con il punto. -> float oppure None."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v) if math.isfinite(v) and abs(v) < 1e12 else None
    s = str(v or "").strip().replace(" ", "")
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    if not re.fullmatch(r"-?\d{1,12}(\.\d{1,6})?", s):
        return None
    return float(s)


def _calcolo_pulito(c):
    """Controlla la definizione di una calcolatrice arrivata dall'editor. -> dict pulito. Solleva FormulaSbagliata."""
    if not isinstance(c, dict):
        raise FormulaSbagliata("Manca la definizione della calcolatrice.")
    campi, visti = [], set()
    for n, f in enumerate(c.get("campi") if isinstance(c.get("campi"), list) else [], 1):
        if not isinstance(f, dict):
            continue
        nome, etichetta = testo(f, "nome", 30).lower(), testo(f, "etichetta", 80)
        if not nome and not etichetta:
            continue
        if not etichetta:
            raise FormulaSbagliata(f"Il campo {n} non ha la domanda da mostrare (es. «Ore lavorate»).")
        if not nome_valido(nome):
            raise FormulaSbagliata(f"Il nome del campo {n} («{nome}») non va bene: solo lettere minuscole, numeri e un trattino basso alla volta, "
                                   "cominciando con una lettera (es. ore, paga_oraria).")
        if nome in visti:
            raise FormulaSbagliata(f"Due campi hanno lo stesso nome «{nome}»: cambiane uno.")
        visti.add(nome)
        pre = _numero(f.get("predefinito")) if str(f.get("predefinito") or "").strip() else None
        campi.append(dict(nome=nome, etichetta=etichetta, unita=testo(f, "unita", 16), predefinito=pre))
    if not campi:
        raise FormulaSbagliata("Aggiungi almeno un campo da compilare.")
    if len(campi) > 12:
        raise FormulaSbagliata("Una calcolatrice può avere al massimo 12 campi.")
    formula = testo(c, "formula", 300)
    leggi_formula(formula, [f["nome"] for f in campi])
    try:
        decimali = max(0, min(4, int(c.get("decimali", 2))))
    except (TypeError, ValueError):
        decimali = 2
    return dict(campi=campi, formula=formula, risultato=testo(c, "risultato", 80) or "Risultato", unita=testo(c, "unita", 16),
                decimali=decimali, nota=testo(c, "nota", 300))


def _esegui(c, valori):
    """-> (risultato arrotondato, None) oppure (None, messaggio)."""
    numeri = {}
    for f in c["campi"]:
        v = _numero((valori or {}).get(f["nome"]))
        if v is None:
            return None, f"Scrivi un numero nel campo «{f['etichetta']}»."
        numeri[f["nome"]] = v
    try:
        r = calcola(leggi_formula(c["formula"], numeri.keys()), numeri)
    except FormulaSbagliata as e:
        return None, str(e)
    r = round(r, c.get("decimali", 2))
    return (r + 0.0 if r else 0.0), None  # niente «-0»


# ---------------------------------------------------------------- attrezzi

def _j():
    j = request.get_json(force=True, silent=True)
    return j if isinstance(j, dict) else {}


def _da(giorni):
    return (datetime.now() - timedelta(days=giorni)).isoformat(timespec="seconds")


def _lungo(j, campo, n):
    t = str((j or {}).get(campo) or "").replace("\r\n", "\n").replace("\r", "\n")
    t = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", t)
    return "\n".join(x.strip() for x in t.split("\n")).strip()[:n]


def _video_da_link(u):
    """Riconosce un link di YouTube o di Vimeo. -> (tipo, riferimento) oppure None."""
    u = (u or "").strip()
    m = re.match(r"^(?:https?://)?(?:www\.|m\.)?(?:youtube\.com/(?:watch\?(?:[^#]*&)?v=|embed/|shorts/|live/)|youtu\.be/|"
                 r"youtube-nocookie\.com/embed/)([A-Za-z0-9_-]{11})(?:[?&#/].*)?$", u)
    if m:
        return "youtube", m.group(1)
    m = re.match(r"^(?:https?://)?(?:www\.|player\.)?vimeo\.com/(?:video/)?(\d{5,12})(.*)$", u)
    if m and (not m.group(2) or m.group(2)[0] in "/?#"):
        h = re.match(r"^/([0-9a-f]{6,20})(?:[?#].*)?$", m.group(2)) or re.search(r"[?&]h=([0-9a-f]{6,20})(?:&|#|$)", m.group(2))
        return "vimeo", m.group(1) + (":" + h.group(1) if h else "")
    return None


def _embed(s):
    """L'indirizzo del video da incorniciare, nella forma che non lascia tracce a chi guarda."""
    if s["video_tipo"] == "youtube":
        return f"https://www.youtube-nocookie.com/embed/{s['video_rif']}?rel=0"
    if s["video_tipo"] == "vimeo":
        n, _, h = (s["video_rif"] or "").partition(":")
        return f"https://player.vimeo.com/video/{n}?dnt=1" + (f"&h={h}" if h else "")
    return None


def _link_valido(u):
    return bool(re.fullmatch(r"https://[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?::\d{2,5})?(?:[/?#][^\s<>\"'`\\]*)?", u or "")) and len(u) <= 500


def _percorso(nome):
    return os.path.join(CARTELLA, os.path.basename(nome or "-"))


def _butta(nome):
    if nome and re.fullmatch(r"[0-9a-f]{32}\.(pdf|docx|xlsx|zip)", nome):
        try:
            os.remove(_percorso(nome))
        except OSError:
            pass


def _tipo_file(percorso):
    """Guarda dentro al file, non il nome. -> 'pdf' | 'docx' | 'xlsx' | 'zip' | None"""
    with open(percorso, "rb") as f:
        inizio = f.read(8)
    if inizio.startswith(b"%PDF-"):
        return "pdf"
    if inizio[:4] != b"PK\x03\x04":
        return None
    try:
        with zipfile.ZipFile(percorso) as z:
            nomi = set(z.namelist()[:5000])
    except (zipfile.BadZipFile, OSError, RuntimeError):
        return None
    if "[Content_Types].xml" in nomi and "word/document.xml" in nomi:
        return "docx"
    if "[Content_Types].xml" in nomi and "xl/workbook.xml" in nomi:
        return "xlsx"
    return "zip"


def _calcolo(s):
    try:
        c = json.loads(s["calcolo"] or "null")
        return c if isinstance(c, dict) and c.get("campi") else None
    except ValueError:
        return None


def _pronto(s):
    """Dice cosa manca a uno strumento per essere pubblicato. '' = è completo."""
    if s["tipo"] == "link":
        return "" if _link_valido(s["link"]) else "Scrivi il link, che deve cominciare con https://"
    if s["tipo"] == "pagina":
        return "" if (s["testo"] or "").strip() else "Scrivi il testo della pagina."
    if s["tipo"] == "file":
        return "" if s["file"] else "Carica il file da scaricare."
    if s["tipo"] == "video":
        return "" if s["video_tipo"] else "Incolla il link del video (YouTube o Vimeo)."
    return "" if _calcolo(s) else "Definisci i campi e la formula della calcolatrice."


def _nascosti():
    """Gli strumenti riservati a livelli che non sono quello di chi guarda."""
    if g.team:
        return set()
    if "_strumenti_nascosti" not in g:
        ids = [r["risorsa_id"] for r in righe("select distinct risorsa_id from livelli_risorse where tipo='strumento'")]
        g._strumenti_nascosti = {i for i in ids if not nucleo.puo("strumento", i)}
    return g._strumenti_nascosti


def _strumento(sid):
    """Lo strumento, se chi chiede può vederlo: il team sempre; gli altri solo se è pubblicato e non riservato ad altri."""
    s = una("select * from strumenti where id=?", (sid,))
    if not s or g.team:
        return s
    if s["stato"] != "pubblicato" or not nucleo.puo("strumento", sid):
        return None
    return s


def _scheda(s):
    """Quello che serve per la griglia: niente contenuto, a parte il link (che si apre direttamente)."""
    x = dict(id=s["id"], titolo=s["titolo"], descrizione=s["descrizione"], tipo=s["tipo"], icona=s["icona"], colore=s["colore"],
             categoria=s["categoria"], link=s["link"] if s["tipo"] == "link" and _link_valido(s["link"]) else None)
    if g.team:
        x.update(stato=s["stato"], manca=_pronto(s), livelli=nucleo.livelli_di("strumento", s["id"]), aggiornato=s["aggiornato"],
                 aperture=una("select count(*) n from strumenti_aperture where strumento_id=?", (s["id"],))["n"],
                 aperture_30=una("select count(*) n from strumenti_aperture where strumento_id=? and quando>=?", (s["id"], _da(30)))["n"])
    return x


def _contenuto(s):
    """Il contenuto dello strumento, per chi lo apre."""
    x = _scheda(s)
    if s["tipo"] == "pagina":
        x["testo"] = s["testo"]
    elif s["tipo"] == "file":
        x["file"] = dict(nome=s["file_nome"], tipo=s["file_tipo"], peso=s["file_peso"], url=f"/api/strumenti/{s['id']}/file") if s["file"] else None
    elif s["tipo"] == "video":
        x["video"] = _embed(s)
    elif s["tipo"] == "calcolo":
        c = _calcolo(s)
        if c and not g.team:
            c = {k: v for k, v in c.items() if k != "formula"}  # a chi usa la calcolatrice servono i campi, non la formula
        x["calcolo"] = c
    if g.team:
        x.update(testo=s["testo"], video_url=s["video_url"] or "", link=s["link"] or "",
                 file=dict(nome=s["file_nome"], tipo=s["file_tipo"], peso=s["file_peso"], url=f"/api/strumenti/{s['id']}/file") if s["file"] else None)
    return x


def _categorie():
    return [r["categoria"] for r in righe("select distinct categoria from strumenti where categoria<>'' order by categoria collate nocase")]


# ---------------------------------------------------------------- per tutti: griglia, apertura, file, calcolo

@bp.route("/api/strumenti")
@accesso
def elenco():
    tutti = righe("select * from strumenti order by ordine, id")
    if not g.team:
        nascosti = _nascosti()
        tutti = [s for s in tutti if s["stato"] == "pubblicato" and s["id"] not in nascosti]
    schede = [_scheda(s) for s in tutti]
    return jsonify(strumenti=schede, categorie=_categorie() if g.team else sorted({s["categoria"] for s in schede if s["categoria"]}, key=str.lower),
                   team=g.team, tipi=TIPI if g.team else None, icone=list(ICONE) if g.team else None, colori=list(COLORI) if g.team else None)


@bp.route("/api/strumenti/<int:sid>")
@accesso
def dettaglio(sid):
    s = _strumento(sid)
    if not s:
        return errore("Questo strumento non c'è, oppure non è ancora pubblicato.", 404)
    return jsonify(strumento=_contenuto(s), categorie=_categorie() if g.team else None)


@bp.route("/api/strumenti/<int:sid>/apri", methods=["POST"])
@accesso
def apri(sid):
    """Segna l'apertura e restituisce il contenuto. Il team guarda in anteprima: le sue aperture non si contano."""
    s = _strumento(sid)
    if not s:
        return errore("Questo strumento non c'è, oppure non è ancora pubblicato.", 404)
    if not g.team:
        chi, oggi = g.utente["id"], ora()[:10]
        prima_di_oggi = not una("select 1 from strumenti_aperture where strumento_id=? and utente_id=? and quando>=?", (sid, chi, oggi))
        db().execute("insert into strumenti_aperture(strumento_id, utente_id, contatto_id, quando) values(?,?,?,?)",
                     (sid, chi, g.utente.get("contatto_id"), ora()))
        db().commit()
        if prima_di_oggi:  # nella cronologia della persona una riga al giorno per strumento, non una a ogni tocco
            evento("strumento_aperto", g.utente.get("contatto_id"), strumento_id=sid, strumento=s["titolo"])
    return jsonify(strumento=_contenuto(s))


@bp.route("/api/strumenti/<int:sid>/file")
@accesso
def scarica(sid):
    s = _strumento(sid)
    if not s or s["tipo"] != "file" or not s["file"] or s["file_tipo"] not in MIME or not os.path.isfile(_percorso(s["file"])):
        return errore("Il file non c'è.", 404)
    nome = re.sub(r"[^\w\-. ]", "", os.path.splitext(s["file_nome"] or "")[0]).strip(" .")[:80] or "strumento"
    return send_file(_percorso(s["file"]), mimetype=MIME[s["file_tipo"]], as_attachment=True, download_name=f"{nome}.{s['file_tipo']}")


@bp.route("/api/strumenti/<int:sid>/calcola", methods=["POST"])
@accesso
def api_calcola(sid):
    s = _strumento(sid)
    c = s and s["tipo"] == "calcolo" and _calcolo(s)
    if not c:
        return errore("Questa calcolatrice non c'è, oppure non è ancora pubblicata.", 404)
    r, msg = _esegui(c, _j().get("valori"))
    if msg:
        return errore(msg)
    return jsonify(risultato=r, etichetta=c["risultato"], unita=c["unita"], decimali=c["decimali"])


# ---------------------------------------------------------------- gestione (team)

@bp.route("/api/strumenti/prova", methods=["POST"])
@solo_team
def prova_formula():
    """Per l'editor: controlla la calcolatrice senza salvarla e la prova con i valori dati."""
    j = _j()
    try:
        c = _calcolo_pulito(j.get("calcolo"))
    except FormulaSbagliata as e:
        return errore(str(e))
    valori = j.get("valori") if isinstance(j.get("valori"), dict) else {}
    r, msg = _esegui(c, {f["nome"]: valori.get(f["nome"], f["predefinito"] if f["predefinito"] is not None else 1) for f in c["campi"]})
    return jsonify(ok=True, risultato=r, messaggio=msg, etichetta=c["risultato"], unita=c["unita"], decimali=c["decimali"])


@bp.route("/api/strumenti", methods=["POST"])
@solo_team
def salva():
    """Crea uno strumento (senza id) o lo cambia (con id: solo i campi presenti)."""
    j, d = _j(), db()
    v = una("select * from strumenti where id=?", (j.get("id"),)) if j.get("id") else None
    if j.get("id") and not v:
        return errore("Questo strumento non esiste più: ricarica la pagina.", 404)
    n = dict(v) if v else dict(titolo="", descrizione="", tipo="link", icona="attrezzo", colore="verde", categoria="", stato="bozza",
                               link=None, testo="", file=None, video_tipo=None, video_rif=None, video_url=None, calcolo=None)
    if "titolo" in j or not v:
        n["titolo"] = testo(j, "titolo", 120)
    if len(n["titolo"]) < 3:
        return errore("Dai un titolo allo strumento (almeno 3 caratteri).")
    if "descrizione" in j:
        n["descrizione"] = testo(j, "descrizione", 300)
    if "categoria" in j:
        n["categoria"] = testo(j, "categoria", 40)
    if j.get("tipo") in TIPI:
        n["tipo"] = j["tipo"]
    if j.get("icona") in ICONE:
        n["icona"] = j["icona"]
    if j.get("colore") in COLORI:
        n["colore"] = j["colore"]
    if "link" in j:
        n["link"] = testo(j, "link", 500) or None
        if n["link"] and not _link_valido(n["link"]):
            return errore("Il link deve essere un indirizzo completo che comincia con https:// (es. https://www.esempio.it/pagina).")
    if "testo" in j:
        n["testo"] = _lungo(j, "testo", 30000)
    if "video_url" in j:
        u = testo(j, "video_url", 300)
        if u:
            vid = _video_da_link(u)
            if not vid:
                return errore("Il link del video non è stato riconosciuto: incolla l'indirizzo di un video di YouTube o di Vimeo.")
            n.update(video_tipo=vid[0], video_rif=vid[1], video_url=u)
        else:
            n.update(video_tipo=None, video_rif=None, video_url=None)
    if "calcolo" in j and (j["calcolo"] or n["tipo"] == "calcolo"):
        try:
            n["calcolo"] = json.dumps(_calcolo_pulito(j["calcolo"]), ensure_ascii=False)
        except FormulaSbagliata as e:
            return errore(str(e))
    if j.get("stato") in ("bozza", "pubblicato"):
        n["stato"] = j["stato"]
    if n["stato"] == "pubblicato":
        manca = _pronto(n)
        if manca:
            return errore("Per pubblicare manca una cosa. " + manca)
    campi = ("titolo", "descrizione", "tipo", "icona", "colore", "categoria", "stato", "link", "testo", "video_tipo", "video_rif", "video_url", "calcolo")
    if v:
        d.execute(f"update strumenti set {', '.join(k + '=?' for k in campi)}, aggiornato=? where id=?", [n[k] for k in campi] + [ora(), v["id"]])
        sid = v["id"]
    else:
        sid = d.execute(f"insert into strumenti({', '.join(campi)}, ordine, creato, aggiornato) values({', '.join('?' * len(campi))}, "
                        "(select coalesce(max(ordine),0)+1 from strumenti), ?, ?)", [n[k] for k in campi] + [ora(), ora()]).lastrowid
    d.commit()
    if "livelli" in j:
        nucleo.metti_livelli("strumento", sid, j["livelli"] if isinstance(j["livelli"], list) else [])
    if not v or v["stato"] != n["stato"]:
        registro("strumenti: " + ("creato" if not v else "pubblicato" if n["stato"] == "pubblicato" else "riportato in bozza"), n["titolo"])
    return jsonify(ok=True, id=sid, strumento=_contenuto(una("select * from strumenti where id=?", (sid,))))


@bp.route("/api/strumenti/<int:sid>/file", methods=["POST", "DELETE"])
@solo_team
def file_carica(sid):
    s = una("select * from strumenti where id=?", (sid,))
    if not s:
        return errore("Questo strumento non esiste più: ricarica la pagina.", 404)
    if request.method == "DELETE":
        if s["stato"] == "pubblicato" and s["tipo"] == "file":
            return errore("Lo strumento è pubblicato: per togliere il file riportalo prima in bozza, oppure caricane uno nuovo al suo posto.")
        db().execute("update strumenti set file=null, file_nome=null, file_tipo=null, file_peso=0, aggiornato=? where id=?", (ora(), sid))
        db().commit()
        _butta(s["file"])
        return jsonify(ok=True)
    f = request.files.get("file")
    if not f or not f.filename:
        return errore("Scegli il file da caricare.")
    os.makedirs(CARTELLA, exist_ok=True)
    provvisorio = _percorso(secrets.token_hex(16) + ".tmp")
    f.save(provvisorio)
    try:
        peso = os.path.getsize(provvisorio)
        if peso == 0:
            raise ValueError("Il file è vuoto: controlla di aver scelto quello giusto.")
        if peso > MASSIMO:
            raise ValueError("File troppo grande: il massimo è 20 MB.")
        tipo = _tipo_file(provvisorio)
        if not tipo:
            raise ValueError("Si possono caricare solo PDF, documenti Word (.docx), fogli Excel (.xlsx) e archivi .zip.")
    except ValueError as e:
        os.remove(provvisorio)
        return errore(str(e))
    nome = secrets.token_hex(16) + "." + tipo
    os.replace(provvisorio, _percorso(nome))
    db().execute("update strumenti set file=?, file_nome=?, file_tipo=?, file_peso=?, aggiornato=? where id=?",
                 (nome, testo({"n": os.path.basename(f.filename.replace("\\", "/"))}, "n", 120) or "file", tipo, peso, ora(), sid))
    db().commit()
    _butta(s["file"])
    return jsonify(ok=True, file=dict(nome=os.path.basename(f.filename)[:120], tipo=tipo, peso=peso))


@bp.route("/api/strumenti/<int:sid>", methods=["DELETE"])
@solo_team
def elimina(sid):
    s = una("select * from strumenti where id=?", (sid,))
    if not s:
        return errore("Questo strumento non esiste più: ricarica la pagina.", 404)
    nucleo.metti_livelli("strumento", sid, [])
    db().execute("delete from strumenti_aperture where strumento_id=?", (sid,))
    db().execute("delete from strumenti where id=?", (sid,))
    db().commit()
    _butta(s["file"])
    registro("strumenti: eliminato", s["titolo"])
    return jsonify(ok=True)


@bp.route("/api/strumenti/ordine", methods=["POST"])
@solo_team
def ordine():
    ids = _j().get("ids")
    veri = [r["id"] for r in righe("select id from strumenti order by ordine, id")]
    ids = [i for i in dict.fromkeys(ids if isinstance(ids, list) else []) if i in veri]
    for n, i in enumerate(ids + [i for i in veri if i not in ids], 1):
        db().execute("update strumenti set ordine=? where id=?", (n, i))
    db().commit()
    return jsonify(ok=True)


# ---------------------------------------------------------------- cruscotto

@riquadro
def _riquadri():
    n = una("select (select count(*) from strumenti where stato='pubblicato') pubblicati, (select count(*) from strumenti where stato='bozza') bozze, "
            "(select count(*) from strumenti_aperture where quando>=?) aperture, "
            "(select count(distinct utente_id) from strumenti_aperture where quando>=?) persone", (_da(30), _da(30)))
    return [dict(titolo="Strumenti pubblicati", valore=n["pubblicati"], nota=f"{n['bozze']} in bozza" if n["bozze"] else "link, pagine, file, video, calcolatrici",
                 vista="strumenti"),
            dict(titolo="Aperture degli strumenti", valore=n["aperture"], vista="strumenti", tono="bene" if n["aperture"] else "",
                 nota=f"negli ultimi 30 giorni, da {n['persone']} {'persona' if n['persone'] == 1 else 'persone'}")]
