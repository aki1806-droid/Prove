"""Archivio contratti e accordi: si carica un PDF (o .txt, .docx), il testo viene letto pagina per pagina
e indicizzato, così la ricerca dice «pagina 12» e mostra il brano trovato.

Il team carica, modifica, sostituisce ed elimina. Chi non è del team vede solo i documenti segnati
«visibile ai soci» e non riservati a un livello diverso dal suo (scheda, testo, ricerca e file): per tutti gli
altri la risposta è «non trovato», e non compaiono in elenchi, conteggi e ricerche.
"""
import json
import os
import re
import secrets
import sqlite3
import subprocess
import zipfile
from datetime import date, timedelta
from xml.etree import ElementTree

from flask import Blueprint, g, jsonify, request, send_file

import nucleo
from nucleo import (FILE, accesso, db, errore, evento, imp, innesco, metti_imp, ora, registro, righe, riquadro,
                    schema, solo_team, testo, una)

bp = Blueprint("documenti", __name__)
CARTELLA = os.path.join(FILE, "documenti")
MASSIMO = 40 * 1024 * 1024
TEMPO_LETTURA = 60  # secondi concessi a pdftotext
CATEGORIE = ["CCNL", "Contratto integrativo", "Accordo aziendale", "Circolare", "Regolamento", "Verbale", "Altro"]
TIPI = {".pdf": "pdf", ".txt": "txt", ".docx": "docx"}
MIME = {"pdf": "application/pdf", "txt": "text/plain; charset=utf-8",
        "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}
SCANSIONE = "Questo PDF è una scansione: si può aprire ma non cercare dentro."
A, Z = "\x02", "\x03"  # segni attorno alle parole trovate: il frontend li trasforma in <mark> dopo aver ripulito tutto

schema("""
create table if not exists documenti(id integer primary key, titolo text not null, categoria text not null default 'Altro',
  data_doc text, ente text, visibile_soci int not null default 0, note text, creato text not null, aggiornato text not null,
  creato_da text);
create table if not exists documenti_versioni(id integer primary key, documento_id int not null references documenti(id) on delete cascade,
  numero int not null, file text not null, nome_originale text, tipo text not null, dimensione int not null default 0,
  pagine int not null default 0, pagine_vuote int not null default 0, stato_testo text not null default 'ok',
  caricato text not null, caricato_da text, nota text, corrente int not null default 1);
create index if not exists documenti_versioni_doc on documenti_versioni(documento_id, corrente);
create table if not exists documenti_pagine(id integer primary key, documento_id int not null references documenti(id) on delete cascade,
  pagina int not null, testo text not null default '');
create index if not exists documenti_pagine_doc on documenti_pagine(documento_id, pagina);
create virtual table if not exists documenti_fts using fts5(titolo, testo, tokenize='unicode61 remove_diacritics 2');
""")
# documenti_pagine: la riga con pagina 0 porta il titolo (così si trova anche un documento senza testo),
# le righe da 1 in su portano il testo di ogni pagina. documenti_fts ha lo stesso rowid di documenti_pagine.

innesco("documento_caricato", "Nuovo documento in archivio", ["categoria"])


# ---------------------------------------------------------------- categorie

def categorie():
    try:
        v = [str(x).strip()[:40] for x in json.loads(imp("documenti_categorie") or "[]") if str(x).strip()]
    except ValueError:
        v = []
    return v or list(CATEGORIE)


# ---------------------------------------------------------------- lettura del testo

class FileRifiutato(Exception):
    """Il file non si può mettere in archivio: il messaggio dice perché e come rimediare."""


def _pulisci(t):
    t = re.sub(r"[\x00-\x08\x0b-\x1f\x7f﻿]", "", t.replace("\r\n", "\n").replace("\r", "\n"))
    t = "\n".join(r.rstrip() for r in t.split("\n"))
    return re.sub(r"\n{3,}", "\n\n", t).strip("\n")


def _in_parti(t, giusta=2600, massima=4200):
    """Un testo senza pagine (txt, docx) diventa una serie di parti: si taglia a fine paragrafo quando si può."""
    parti, cur, n = [], [], 0
    for riga in t.split("\n"):
        while len(riga) > massima:
            cur.append(riga[:massima])
            parti.append("\n".join(cur))
            cur, n, riga = [], 0, riga[massima:]
        if cur and (n + len(riga) > massima or (n >= giusta and not riga.strip())):
            parti.append("\n".join(cur))
            cur, n = [], 0
        if cur or riga.strip():
            cur.append(riga)
            n += len(riga) + 1
    if cur:
        parti.append("\n".join(cur))
    return [p.strip("\n") for p in parti if p.strip()]


def _pagine_pdf(percorso):
    """-> (pagine, stato). pdftotext mette un salto pagina (\\f) alla fine di ogni pagina."""
    with open(percorso, "rb") as f:
        if b"%PDF-" not in f.read(1024):
            raise FileRifiutato("Questo file ha il nome di un PDF ma non lo è. Aprilo con il suo programma, "
                                "salvalo o stampalo come PDF e ricaricalo.")
    try:
        r = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", percorso, "-"], capture_output=True, timeout=TEMPO_LETTURA)
    except subprocess.TimeoutExpired:
        return [], "errore"  # il file resta in archivio, solo senza ricerca dentro
    except OSError:
        return [], "errore"
    if r.returncode != 0:
        messaggio = r.stderr.decode("utf-8", "replace")
        if "password" in messaggio.lower():
            raise FileRifiutato("Questo PDF è protetto da password: togli la protezione e ricaricalo.")
        raise FileRifiutato("Questo PDF è rovinato e non si riesce a leggere. Prova a riaprirlo e a salvarlo di nuovo come PDF.")
    pagine = r.stdout.decode("utf-8", "replace").split("\f")
    if pagine and not pagine[-1].strip():
        pagine.pop()
    return [_pulisci(p) for p in pagine], "ok"


def _testo_txt(percorso):
    with open(percorso, "rb") as f:
        b = f.read()
    if b"\x00" in b:
        raise FileRifiutato("Questo file non è un testo semplice. Carica un PDF, un .txt o un .docx.")
    try:
        return b.decode("utf-8")
    except UnicodeDecodeError:
        return b.decode("cp1252", "replace")


def _testo_docx(percorso):
    """Un .docx è uno zip: il testo sta in word/document.xml, un paragrafo per ogni <w:p>."""
    sbagliato = FileRifiutato("Questo file non è un documento Word valido (.docx). Se è un vecchio .doc, salvalo come .docx o come PDF.")
    try:
        with zipfile.ZipFile(percorso) as z:
            info = z.getinfo("word/document.xml")
            if info.file_size > 30 * 1024 * 1024:
                raise FileRifiutato("Questo documento Word è troppo grande da leggere: salvalo come PDF e carica quello.")
            xml = z.read(info)
    except (zipfile.BadZipFile, KeyError, OSError, RuntimeError):
        raise sbagliato
    if b"<!DOCTYPE" in xml or b"<!ENTITY" in xml:
        raise sbagliato
    try:
        radice = ElementTree.fromstring(xml)
    except ElementTree.ParseError:
        raise sbagliato
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    paragrafi = []
    for p in radice.iter(w + "p"):
        pezzi = []
        for n in p.iter():
            if n.tag == w + "t":
                pezzi.append(n.text or "")
            elif n.tag == w + "tab":
                pezzi.append("\t")
            elif n.tag in (w + "br", w + "cr"):
                pezzi.append("\n")
        paragrafi.append("".join(pezzi))
    return "\n\n".join(paragrafi)


def _ricevi():
    """Salva il file arrivato con la richiesta e ne legge il testo. -> dict; solleva FileRifiutato."""
    f = request.files.get("file")
    if not f or not f.filename:
        raise FileRifiutato("Scegli il file da caricare.")
    est = os.path.splitext(f.filename)[1].lower()
    if est not in TIPI:
        raise FileRifiutato("Si possono caricare solo PDF, testi .txt e documenti Word .docx.")
    os.makedirs(CARTELLA, exist_ok=True)
    nome = secrets.token_hex(16) + est
    percorso = os.path.join(CARTELLA, nome)
    f.save(percorso)
    try:
        dim = os.path.getsize(percorso)
        if dim == 0:
            raise FileRifiutato("Il file è vuoto: controlla di aver scelto quello giusto.")
        if dim > MASSIMO:
            raise FileRifiutato("File troppo grande (massimo 40 MB).")
        tipo = TIPI[est]
        if tipo == "pdf":
            pagine, stato = _pagine_pdf(percorso)
        else:
            pagine, stato = _in_parti(_pulisci(_testo_txt(percorso) if tipo == "txt" else _testo_docx(percorso))), "ok"
        vuote = sum(1 for p in pagine if len(re.findall(r"\w", p)) < 3)
        if stato == "ok" and (not pagine or vuote == len(pagine)):
            stato = "scansione" if tipo == "pdf" else "vuoto"
    except FileRifiutato:
        os.remove(percorso)
        raise
    except Exception:
        os.remove(percorso)
        raise FileRifiutato("Non siamo riusciti a leggere questo file. Prova a salvarlo di nuovo come PDF e ricaricalo.")
    return dict(file=nome, nome_originale=os.path.basename(f.filename.replace("\\", "/"))[:160], tipo=tipo, dimensione=dim,
                pagine=pagine, vuote=vuote, stato=stato)


def _indicizza(doc_id, titolo, pagine=None):
    """Riscrive l'indice di un documento. Con pagine=None cambia solo il titolo."""
    d = db()
    if pagine is None:
        vecchie = "select id from documenti_pagine where documento_id=? and pagina=0"
    else:
        vecchie = "select id from documenti_pagine where documento_id=?"
    ids = [r[0] for r in d.execute(vecchie, (doc_id,))]
    for i in ids:
        d.execute("delete from documenti_fts where rowid=?", (i,))
        d.execute("delete from documenti_pagine where id=?", (i,))
    cur = d.execute("insert into documenti_pagine(documento_id, pagina, testo) values(?,0,'')", (doc_id,))
    d.execute("insert into documenti_fts(rowid, titolo, testo) values(?,?,'')", (cur.lastrowid, titolo))
    for n, t in enumerate(pagine or [], 1):
        cur = d.execute("insert into documenti_pagine(documento_id, pagina, testo) values(?,?,?)", (doc_id, n, t))
        d.execute("insert into documenti_fts(rowid, titolo, testo) values(?,'',?)", (cur.lastrowid, t))


def _avviso_testo(tipo, stato, pagine, vuote):
    """La frase da mostrare quando il testo non c'è o c'è solo in parte."""
    if stato == "scansione":
        return SCANSIONE
    if stato == "vuoto":
        return "In questo file non c'è testo: si può aprire ma non cercare dentro."
    if stato == "errore":
        return "Il testo di questo PDF non si è riuscito a leggere: si può aprire ma non cercare dentro. Prova a sostituirlo con una copia più leggera."
    if tipo == "pdf" and vuote:
        return (f"{vuote} pagine su {pagine} non hanno testo (di solito sono scansioni o pagine bianche): "
                "lì dentro la ricerca non arriva.") if vuote > 1 else f"Una pagina su {pagine} non ha testo: lì dentro la ricerca non arriva."
    return ""


# ---------------------------------------------------------------- letture comuni

CAMPI = ("d.id, d.titolo, d.categoria, d.data_doc, d.ente, d.visibile_soci, d.note, d.creato, d.aggiornato, d.creato_da, "
         "v.tipo, v.pagine, v.pagine_vuote, v.stato_testo, v.dimensione, v.numero versione, v.caricato")
DA = "from documenti d join documenti_versioni v on v.documento_id=d.id and v.corrente=1"
ANNO = "substr(coalesce(nullif(d.data_doc,''), d.creato), 1, 4)"


def _per_chi():
    """Pezzo di where: il team vede tutto; gli altri solo ciò che è stato reso visibile e non è riservato
    a livelli diversi dal loro. Tutte le rotte (elenco, ricerca, scheda, pagine, file) passano da qui."""
    if g.team:
        return "1=1"
    if "_documenti_nascosti" not in g:
        riservati = [r["risorsa_id"] for r in righe("select distinct risorsa_id from livelli_risorse where tipo='documento'")]
        g._documenti_nascosti = [int(i) for i in riservati if not nucleo.puo("documento", i)]
    via = g._documenti_nascosti
    return "d.visibile_soci=1" + (f" and d.id not in ({','.join(str(i) for i in via)})" if via else "")


def _livelli_richiesti(v):
    """La scelta «Riservato ai livelli» arriva come lista (JSON) o come testo «1,2» (modulo con file)."""
    if isinstance(v, str):
        v = [x for x in re.split(r"[,\s]+", v) if x]
    return v if isinstance(v, list) else []


def _rifinisci(x):
    x["visibile_soci"] = bool(x["visibile_soci"])
    x["avviso"] = _avviso_testo(x["tipo"], x["stato_testo"], x["pagine"], x["pagine_vuote"])
    if not g.team:
        x.pop("creato_da", None)
        x.pop("note", None)
    else:
        x["livelli"] = nucleo.livelli_di("documento", x["id"])  # vuoto = tutti i livelli che hanno la sezione Documenti
    return x


def _documento(doc_id):
    x = una(f"select {CAMPI} {DA} where d.id=? and {_per_chi()}", (doc_id,))
    return _rifinisci(x) if x else None


def _filtri():
    cond, par = [_per_chi()], []
    cat, anno = testo(request.args, "categoria", 40), testo(request.args, "anno", 4)
    if cat:
        cond.append("d.categoria=?")
        par.append(cat)
    if re.fullmatch(r"\d{4}", anno):
        cond.append(f"{ANNO}=?")
        par.append(anno)
    return " and ".join(cond), par


def _domanda(q):
    """Le parole scritte dall'utente diventano una domanda per FTS5: ogni parola tra virgolette (così nessun
    segno viene letto come comando), cercata come inizio di parola; un pezzo tra "virgolette" resta una frase."""
    parti = []
    for frase, parola in re.findall(r'"([^"]*)"|(\S+)', q[:200]):
        if frase:
            parole = re.findall(r"\w+", frase)
            if parole:
                parti.append('"' + " ".join(parole) + '"')
        else:
            parti += [f'"{p}"*' if len(p) >= 3 else f'"{p}"' for p in re.findall(r"\w+", parola)]
    return parti[:12]


# ---------------------------------------------------------------- rotte

@bp.route("/api/documenti")
@accesso
def elenco():
    cond, par = _filtri()
    docs = [_rifinisci(x) for x in righe(f"select {CAMPI} {DA} where {cond} order by coalesce(nullif(d.data_doc,''), d.creato) desc, d.id desc", par)]
    usate = [r["categoria"] for r in righe(f"select distinct d.categoria from documenti d where {_per_chi()}")]
    cat = categorie() if g.team else []
    cat += sorted(c for c in usate if c not in cat)
    anni = [r["a"] for r in righe(f"select distinct {ANNO} a from documenti d where {_per_chi()} order by a desc")]
    totale = una(f"select count(*) n from documenti d where {_per_chi()}")["n"]
    return jsonify(documenti=docs, categorie=cat, categorie_base=categorie() if g.team else [], anni=anni, totale=totale)


@bp.route("/api/documenti/cerca")
@accesso
def cerca():
    q = testo(request.args, "q", 200)
    parti = _domanda(q)
    if not parti:
        return errore("Scrivi almeno una parola da cercare.")
    cond, par = _filtri()
    sql = (f"select p.documento_id, p.pagina, snippet(documenti_fts, 1, char(2), char(3), ' … ', 30) brano, "
           f"highlight(documenti_fts, 0, char(2), char(3)) titolo_ev, bm25(documenti_fts, 8.0, 1.0) peso "
           f"from documenti_fts join documenti_pagine p on p.id=documenti_fts.rowid join documenti d on d.id=p.documento_id "
           f"where documenti_fts match ? and {cond} order by peso limit 600")
    try:
        # prima le pagine che hanno tutte le parole; se non ce n'è nessuna, quelle che ne hanno almeno una
        trovate, alcune = righe(sql, [" ".join(parti)] + par), False
        if not trovate and len(parti) > 1:
            trovate, alcune = righe(sql, [" OR ".join(parti)] + par), True
    except sqlite3.OperationalError:
        return errore("Questa ricerca non si riesce a fare: prova con parole più semplici.")
    per_doc = {}
    for t in trovate:
        r = per_doc.setdefault(t["documento_id"], dict(titolo_ev="", colpi=[], pagine_trovate=0))
        if t["pagina"] == 0:
            r["titolo_ev"] = t["titolo_ev"]
        else:
            r["pagine_trovate"] += 1
            if len(r["colpi"]) < 5:
                r["colpi"].append(dict(pagina=t["pagina"], brano=t["brano"]))
    risultati = []
    for doc_id, r in per_doc.items():
        d = _documento(doc_id)
        if d:
            risultati.append({**d, **r})
    return jsonify(q=q, alcune=alcune and bool(risultati), risultati=risultati, pagine_trovate=sum(r["pagine_trovate"] for r in risultati))


@bp.route("/api/documenti", methods=["POST"])
@solo_team
def carica():
    f = request.form
    titolo = testo(f, "titolo", 200)
    if len(titolo) < 3:
        return errore("Dai un titolo al documento (almeno 3 lettere).")
    data_doc = testo(f, "data_doc", 10)
    if data_doc and not _data_valida(data_doc):
        return errore("La data del documento non è valida.")
    try:
        x = _ricevi()
    except FileRifiutato as e:
        return errore(str(e))
    cat = testo(f, "categoria", 40) or "Altro"
    d = db()
    cur = d.execute("insert into documenti(titolo, categoria, data_doc, ente, visibile_soci, note, creato, aggiornato, creato_da) "
                    "values(?,?,?,?,?,?,?,?,?)",
                    (titolo, cat, data_doc, testo(f, "ente", 120), 1 if f.get("visibile_soci") in ("1", "true", "on") else 0,
                     _lungo(f.get("note")), ora(), ora(), g.utente["nome"]))
    doc_id = cur.lastrowid
    d.execute("insert into documenti_versioni(documento_id, numero, file, nome_originale, tipo, dimensione, pagine, pagine_vuote, "
              "stato_testo, caricato, caricato_da) values(?,1,?,?,?,?,?,?,?,?,?)",
              (doc_id, x["file"], x["nome_originale"], x["tipo"], x["dimensione"], len(x["pagine"]), x["vuote"], x["stato"],
               ora(), g.utente["nome"]))
    _indicizza(doc_id, titolo, x["pagine"] if x["stato"] == "ok" else [])
    d.commit()
    nucleo.metti_livelli("documento", doc_id, _livelli_richiesti(f.get("livelli")))
    registro("caricato documento", titolo)
    evento("documento_caricato", None, categoria=cat, titolo=titolo, documento_id=doc_id)
    return jsonify(ok=True, documento=_documento(doc_id))


def _data_valida(t):
    try:
        return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", t)) and bool(date.fromisoformat(t))
    except ValueError:
        return False


def _lungo(t, n=2000):
    return re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", str(t or "")).strip()[:n]


@bp.route("/api/documenti/<int:doc_id>", methods=["GET", "POST", "DELETE"])
@accesso
def scheda(doc_id):
    doc = _documento(doc_id)
    if not doc:
        return errore("Documento non trovato.", 404)
    if request.method != "GET" and not g.team:
        return errore("Questa parte è riservata al team.", 403)
    d = db()
    if request.method == "DELETE":
        nomi = [r["file"] for r in righe("select file from documenti_versioni where documento_id=?", (doc_id,))]
        d.execute("delete from documenti_fts where rowid in (select id from documenti_pagine where documento_id=?)", (doc_id,))
        d.execute("delete from documenti_pagine where documento_id=?", (doc_id,))
        d.execute("delete from documenti_versioni where documento_id=?", (doc_id,))
        d.execute("delete from documenti where id=?", (doc_id,))
        d.commit()
        nucleo.metti_livelli("documento", doc_id, [])
        for n in nomi:
            _togli_file(n)
        registro("eliminato documento", doc["titolo"])
        return jsonify(ok=True)
    if request.method == "POST":
        j = request.get_json(force=True, silent=True) or {}
        titolo = testo(j, "titolo", 200) if "titolo" in j else doc["titolo"]
        if len(titolo) < 3:
            return errore("Dai un titolo al documento (almeno 3 lettere).")
        data_doc = testo(j, "data_doc", 10) if "data_doc" in j else (doc["data_doc"] or "")
        if data_doc and not _data_valida(data_doc):
            return errore("La data del documento non è valida.")
        d.execute("update documenti set titolo=?, categoria=?, data_doc=?, ente=?, visibile_soci=?, note=?, aggiornato=? where id=?",
                  (titolo, (testo(j, "categoria", 40) or "Altro") if "categoria" in j else doc["categoria"], data_doc,
                   testo(j, "ente", 120) if "ente" in j else doc["ente"],
                   (1 if j["visibile_soci"] in (True, 1, "1", "true") else 0) if "visibile_soci" in j else int(doc["visibile_soci"]),
                   _lungo(j.get("note")) if "note" in j else doc["note"], ora(), doc_id))
        if titolo != doc["titolo"]:
            _indicizza(doc_id, titolo)
        d.commit()
        if "livelli" in j:
            nucleo.metti_livelli("documento", doc_id, _livelli_richiesti(j["livelli"]))
        registro("modificato documento", titolo)
        doc = _documento(doc_id)
    versioni = righe("select id, numero, nome_originale, tipo, dimensione, pagine, stato_testo, caricato, caricato_da, nota, corrente "
                     "from documenti_versioni where documento_id=? order by numero desc", (doc_id,)) if g.team else []
    return jsonify(documento=doc, versioni=versioni, categorie=categorie() if g.team else [])


def _togli_file(nome):
    try:
        os.remove(os.path.join(CARTELLA, os.path.basename(nome)))
    except OSError:
        pass


@bp.route("/api/documenti/<int:doc_id>/versione", methods=["POST"])
@solo_team
def nuova_versione(doc_id):
    doc = _documento(doc_id)
    if not doc:
        return errore("Documento non trovato.", 404)
    try:
        x = _ricevi()
    except FileRifiutato as e:
        return errore(str(e))
    d = db()
    numero = d.execute("select coalesce(max(numero),0)+1 from documenti_versioni where documento_id=?", (doc_id,)).fetchone()[0]
    d.execute("update documenti_versioni set corrente=0 where documento_id=?", (doc_id,))
    d.execute("insert into documenti_versioni(documento_id, numero, file, nome_originale, tipo, dimensione, pagine, pagine_vuote, "
              "stato_testo, caricato, caricato_da, nota) values(?,?,?,?,?,?,?,?,?,?,?,?)",
              (doc_id, numero, x["file"], x["nome_originale"], x["tipo"], x["dimensione"], len(x["pagine"]), x["vuote"], x["stato"],
               ora(), g.utente["nome"], testo(request.form, "nota", 200)))
    d.execute("update documenti set aggiornato=? where id=?", (ora(), doc_id))
    _indicizza(doc_id, doc["titolo"], x["pagine"] if x["stato"] == "ok" else [])
    d.commit()
    registro("sostituito file del documento", f"{doc['titolo']} (versione {numero})")
    return jsonify(ok=True, documento=_documento(doc_id))


@bp.route("/api/documenti/<int:doc_id>/pagina/<int:n>")
@accesso
def pagina(doc_id, n):
    """Il testo di una pagina; con ?q= le parole trovate sono racchiuse tra i due segni."""
    doc = _documento(doc_id)
    if not doc:
        return errore("Documento non trovato.", 404)
    p = una("select id, testo from documenti_pagine where documento_id=? and pagina=? and pagina>0", (doc_id, n))
    if not p:
        return errore("Questa pagina non c'è.", 404)
    t, trovato = p["testo"], False
    parti = _domanda(testo(request.args, "q", 200))
    if parti:
        try:
            r = una("select highlight(documenti_fts, 1, char(2), char(3)) t from documenti_fts where documenti_fts match ? and rowid=?",
                    ("testo : (" + " OR ".join(parti) + ")", p["id"]))
            if r:
                t, trovato = r["t"], True
        except sqlite3.OperationalError:
            pass
    return jsonify(pagina=n, pagine=doc["pagine"], testo=t, trovato=trovato)


def _manda(v, titolo):
    percorso = os.path.join(CARTELLA, os.path.basename(v["file"]))
    if not os.path.isfile(percorso):
        return errore("Il file non c'è più sul server: caricane una nuova versione.", 404)
    nome = (re.sub(r"[^\w\- ]", "", titolo).strip()[:70] or "documento") + "." + v["tipo"]
    return send_file(percorso, mimetype=MIME[v["tipo"]], as_attachment=v["tipo"] == "docx", download_name=nome)


@bp.route("/api/documenti/<int:doc_id>/file")
@accesso
def file_corrente(doc_id):
    """Il file in uso: PDF e testo si aprono nel browser (così #page=N porta alla pagina), il .docx si scarica."""
    doc = _documento(doc_id)
    if not doc:
        return errore("Documento non trovato.", 404)
    return _manda(una("select file, tipo from documenti_versioni where documento_id=? and corrente=1", (doc_id,)), doc["titolo"])


@bp.route("/api/documenti/versione/<int:vid>/file")
@solo_team
def file_versione(vid):
    v = una("select v.file, v.tipo, v.numero, d.titolo from documenti_versioni v join documenti d on d.id=v.documento_id where v.id=?", (vid,))
    if not v:
        return errore("Versione non trovata.", 404)
    return _manda(v, f"{v['titolo']} v{v['numero']}")


@bp.route("/api/documenti/categorie", methods=["POST"])
@solo_team
def salva_categorie():
    j = request.get_json(force=True, silent=True) or {}
    viste, nuove = set(), []
    for c in j.get("categorie") if isinstance(j.get("categorie"), list) else []:
        c = re.sub(r"\s+", " ", str(c)).strip()[:40]
        if c and c.lower() not in viste:
            viste.add(c.lower())
            nuove.append(c)
    if not nuove:
        return errore("Serve almeno una categoria.")
    if len(nuove) > 30:
        return errore("Troppe categorie: tienine al massimo 30.")
    metti_imp("documenti_categorie", json.dumps(nuove, ensure_ascii=False))
    registro("categorie dei documenti", ", ".join(nuove))
    return jsonify(ok=True, categorie=nuove)


# ---------------------------------------------------------------- cruscotto

@riquadro
def _riquadri():
    n = una("select count(*) n from documenti")["n"]
    da = (date.today() - timedelta(days=30)).isoformat()
    nuovi = una("select count(*) n from documenti where creato>=?", (da,))["n"]
    senza = una("select count(*) n from documenti_versioni where corrente=1 and stato_testo<>'ok'")["n"]
    return [dict(titolo="Documenti in archivio", valore=n, vista="documenti",
                 nota=(f"{senza} senza testo da cercare" if senza else "contratti, accordi, circolari")),
            dict(titolo="Documenti caricati in 30 giorni", valore=nuovi, vista="documenti", tono="bene" if nuovi else "",
                 nota="dal " + ".".join(reversed(da.split("-"))))]
