"""Ricerca in tutta la piattaforma: una sola rotta, usata dalla tavolozza dei comandi (Ctrl+K).

Ogni fonte (contatti, corsi, lezioni, post, documenti, sondaggi, assemblee, tavolo, regia, strumenti) è una funzione a
parte, chiamata dentro il suo try/except: se una tabella manca o è cambiata, quella fonte non dà risultati e le altre
continuano. Le viste e le azioni («Nuovo contatto», «Vai a Corsi»…) le conosce già il browser e non passano di qui.

Permessi: il team trova tutto. Gli altri trovano solo ciò che il loro livello apre (nucleo.ha_area) e che non è
riservato ad altri (nucleo.puo), mai bozze, mai contatti, tavolo o regia, mai mail o telefoni di altre persone.
"""
import re

from flask import Blueprint, g, jsonify, request

import nucleo
from nucleo import accesso, db, oggi, righe, testo, una

bp = Blueprint("ricerca", __name__)

PER_GRUPPO = 8          # risultati mostrati per ogni gruppo
PESCA = 40              # righe lette prima dei controlli sulle risorse riservate
STATI_CONTATTO = nucleo.STATI_CONTATTO


def _parole(q):
    return [p for p in re.split(r"\s+", q.strip()) if p][:6]


def _simile(colonne, parole):
    """-> (pezzo di where, parametri): ogni parola deve comparire in almeno una delle colonne."""
    unite = " || ' ' || ".join(f"coalesce({c},'')" for c in colonne)
    par = ["%" + p.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%" for p in parole]
    return " and ".join([f"({unite}) like ? escape '\\'"] * len(parole)), par


def _taglia(t, parole, n=110):
    """Un pezzo di testo intorno alla prima parola trovata."""
    t = " ".join(str(t or "").split())
    if len(t) <= n:
        return t
    basso = t.lower()
    dove = min([i for i in (basso.find(p.lower()) for p in parole) if i >= 0] or [0])
    da = max(0, dove - n // 3)
    return ("…" if da else "") + t[da:da + n].strip() + ("…" if da + n < len(t) else "")


def _data(t):
    return f"{t[8:10]}/{t[5:7]}/{t[:4]}" if t and len(t) >= 10 else ""


def _voce(titolo, sotto, vista, **altro):
    return dict(titolo=str(titolo or "").strip() or "Senza titolo", sotto=sotto or "", vista=vista, **altro)


# ---------------------------------------------------------------- le fonti

def _contatti(parole):
    if not g.team:
        return []
    dove, par = _simile(["nome", "cognome", "email", "telefono", "matricola", "uo"], parole)
    return [_voce(f"{r['nome']} {r['cognome']}".strip() or r["email"], " · ".join(x for x in (r["uo"], STATI_CONTATTO.get(r["stato"], r["stato"]), r["email"]) if x),
                  f"contatti/{r['id']}")
            for r in righe(f"select id, nome, cognome, email, uo, stato from contatti where {dove} order by cognome, nome limit ?", par + [PER_GRUPPO])]


def _corsi_visibili():
    """Pezzo di where (alias c) e parametri: per i non-team solo i corsi pubblicati aperti a loro."""
    if g.team:
        return "1=1", []
    return ("c.stato='pubblicato' and (c.accesso<>'iscritti' or exists(select 1 from corsi_iscrizioni i "
            "where i.corso_id=c.id and i.contatto_id=?))"), [g.utente.get("contatto_id") or 0]


def _corsi(parole):
    if not nucleo.ha_area("corsi"):
        return []
    dove, par = _simile(["c.titolo", "c.descrizione"], parole)
    chi, par2 = _corsi_visibili()
    fuori = []
    for r in righe(f"select c.id, c.titolo, c.descrizione, c.stato from corsi c where {dove} and {chi} "
                   f"order by (c.stato='bozza'), c.aggiornato desc limit ?", par + par2 + [PESCA]):
        if nucleo.puo("corso", r["id"]):
            fuori.append(_voce(r["titolo"], ("Bozza · " if r["stato"] == "bozza" else "") + _taglia(r["descrizione"], parole, 90), f"corsi/c/{r['id']}"))
    return fuori[:PER_GRUPPO]


def _lezioni(parole):
    if not nucleo.ha_area("corsi"):
        return []
    dove, par = _simile(["l.titolo", "l.testo"], parole)
    chi, par2 = _corsi_visibili()
    fuori = []
    for r in righe(f"select l.id, l.titolo, l.testo, c.id corso_id, c.titolo corso from corsi_lezioni l join corsi c on c.id=l.corso_id "
                   f"where {dove} and {chi} order by c.aggiornato desc, l.ordine limit ?", par + par2 + [PESCA]):
        if nucleo.puo("corso", r["corso_id"]):
            # il team apre la lezione; gli altri passano dalla pagina del corso, che sa se la lezione è già aperta per loro
            fuori.append(_voce(r["titolo"], f"Lezione di «{r['corso']}»", f"corsi/l/{r['id']}" if g.team else f"corsi/c/{r['corso_id']}"))
    return fuori[:PER_GRUPPO]


def _post(parole):
    if not nucleo.ha_area("community"):
        return []
    dove, par = _simile(["p.testo"], parole)
    fuori = []
    for r in righe(f"select p.id, p.testo, p.creato, p.spazio_id, s.nome spazio, u.nome autore from community_post p "
                   f"join community_spazi s on s.id=p.spazio_id left join utenti u on u.id=p.utente_id "
                   f"where {dove} order by p.id desc limit ?", par + [PESCA]):
        if nucleo.puo("spazio", r["spazio_id"]):
            fuori.append(_voce(_taglia(r["testo"], parole, 90), " · ".join(x for x in (r["autore"] or nucleo.imp("nome_sede"), r["spazio"], _data(r["creato"])) if x),
                               f"community/p{r['id']}"))
    return fuori[:PER_GRUPPO]


def _documenti(parole):
    if not nucleo.ha_area("documenti"):
        return []
    dove, par = _simile(["d.titolo", "d.categoria", "d.ente"], parole)
    chi = "1=1" if g.team else "d.visibile_soci=1"
    fuori = []
    for r in righe(f"select d.id, d.titolo, d.categoria, d.data_doc, d.ente from documenti d where {dove} and {chi} "
                   f"order by coalesce(nullif(d.data_doc,''), d.creato) desc limit ?", par + [PESCA]):
        if nucleo.puo("documento", r["id"]):
            fuori.append(_voce(r["titolo"], " · ".join(x for x in (r["categoria"], _data(r["data_doc"]), r["ente"]) if x), f"documenti/{r['id']}"))
    return fuori[:PER_GRUPPO]


def _pagine(parole):
    """Dentro al testo dei documenti, con l'indice a testo pieno del modulo Documenti (se c'è)."""
    if not nucleo.ha_area("documenti"):
        return []
    pulite = [re.sub(r"[^\w]", "", p, flags=re.UNICODE) for p in parole]
    pulite = [p for p in pulite if len(p) >= 2]
    if not pulite:
        return []
    chi = "1=1" if g.team else "d.visibile_soci=1"
    fuori, visti = [], set()
    for r in righe("select p.documento_id, p.pagina, d.titolo, snippet(documenti_fts, 1, '', '', ' … ', 18) brano "
                   "from documenti_fts join documenti_pagine p on p.id=documenti_fts.rowid join documenti d on d.id=p.documento_id "
                   f"where documenti_fts match ? and p.pagina>0 and {chi} order by bm25(documenti_fts) limit ?",
                   [" ".join(f'"{p}"*' for p in pulite), PESCA]):
        if r["documento_id"] in visti or not nucleo.puo("documento", r["documento_id"]):
            continue
        visti.add(r["documento_id"])
        fuori.append(_voce(r["titolo"], f"pag. {r['pagina']} · {' '.join(r['brano'].split())}", f"documenti/{r['documento_id']}/{r['pagina']}"))
    return fuori[:PER_GRUPPO]


def _sondaggi(parole):
    if not nucleo.ha_area("sondaggi"):
        return []
    dove, par = _simile(["s.titolo", "s.descrizione"], parole)
    if g.team:
        chi, par2 = "1=1", []
    else:
        chi, par2 = ("(s.stato='aperto' or (s.stato='chiuso' and exists(select 1 from sondaggi_votanti v "
                     "where v.sondaggio_id=s.id and v.utente_id=?)))"), [g.utente["id"]]
    nomi = dict(bozza="Bozza", aperto="Aperto", chiuso="Chiuso")
    return [_voce(r["titolo"], " · ".join(x for x in (nomi.get(r["stato"], r["stato"]), _taglia(r["descrizione"], parole, 80)) if x), f"sondaggi/{r['id']}")
            for r in righe(f"select s.id, s.titolo, s.descrizione, s.stato from sondaggi s where {dove} and {chi} "
                           f"order by case s.stato when 'aperto' then 0 when 'bozza' then 1 else 2 end, s.id desc limit ?", par + par2 + [PER_GRUPPO])]


def _assemblee(parole):
    if not nucleo.ha_area("assemblee"):
        return []
    dove, par = _simile(["e.titolo", "e.descrizione", "e.luogo"], parole)
    if g.team:
        return [_voce(r["titolo"], " · ".join(x for x in (_data(r["data"]), r["ora_inizio"], r["luogo"], r["stato"].capitalize()) if x), f"assemblee/{r['id']}")
                for r in righe(f"select e.id, e.titolo, e.data, e.ora_inizio, e.luogo, e.stato from assemblee_eventi e where {dove} "
                               f"order by e.data desc limit ?", par + [PER_GRUPPO])]
    # i soci: solo eventi pubblicati e in arrivo, per tutti, per la loro unità operativa o con un invito personale
    cid = g.utente.get("contatto_id") or 0
    mio = ((una("select uo from contatti where id=?", (cid,)) or {}).get("uo") or "").strip().lower()
    return [_voce(r["titolo"], " · ".join(x for x in (_data(r["data"]), r["ora_inizio"], r["luogo"]) if x), "assemblee")
            for r in righe(f"select e.id, e.titolo, e.data, e.ora_inizio, e.luogo from assemblee_eventi e where {dove} "
                           f"and e.stato='pubblicata' and e.data>=? and (trim(e.uo)='' or lower(trim(e.uo))=? or exists("
                           f"select 1 from assemblee_inviti i where i.evento_id=e.id and i.contatto_id=?)) order by e.data limit ?",
                           par + [oggi(), mio, cid, PER_GRUPPO])]


def _tavolo(parole):
    if not g.team:
        return []
    dove, par = _simile(["t.titolo", "t.controparte", "t.descrizione"], parole)
    fuori = [_voce(r["titolo"], " · ".join(x for x in ("Trattativa", r["controparte"] and "con " + r["controparte"]) if x), f"tavolo/{r['id']}")
             for r in righe(f"select t.id, t.titolo, t.controparte from tavolo_trattative t where {dove} order by t.aggiornata desc limit ?", par + [PER_GRUPPO])]
    dove, par = _simile(["p.richiesta", "p.nostra", "p.loro", "p.note"], parole)
    fuori += [_voce(_taglia(r["richiesta"], parole, 90), f"Punto di «{r['trattativa']}»", f"tavolo/{r['trattativa_id']}")
              for r in righe(f"select p.richiesta, p.trattativa_id, t.titolo trattativa from tavolo_punti p join tavolo_trattative t on t.id=p.trattativa_id "
                             f"where {dove} order by p.aggiornato desc limit ?", par + [PER_GRUPPO])]
    return fuori[:PER_GRUPPO]


def _regia(parole):
    if not g.team:
        return []
    dove, par = _simile(["titolo", "serie", "note"], parole)
    return [_voce(r["titolo"], " · ".join(x for x in (r["stato"].capitalize(), r["serie"], _data(r["data_prevista"])) if x), "regia")
            for r in righe(f"select titolo, stato, serie, data_prevista from regia_contenuti where {dove} order by aggiornato desc limit ?", par + [PER_GRUPPO])]


def _strumenti(parole):
    if not nucleo.ha_area("strumenti"):
        return []
    colonne = {r[1] for r in db().execute("pragma table_info(strumenti)")}
    if "titolo" not in colonne:
        return []
    if not g.team and "stato" not in colonne:
        return []   # senza sapere che cosa è pubblicato, a chi non è del team non si mostra niente
    dove, par = _simile([c for c in ("titolo", "descrizione", "categoria") if c in colonne], parole)
    chi = "1=1" if g.team else "stato='pubblicato'"
    descr = "descrizione" if "descrizione" in colonne else "''"
    stato = "stato" if "stato" in colonne else "''"
    fuori = []
    for r in righe(f"select id, titolo, {descr} descrizione, {stato} stato from strumenti where {dove} and {chi} order by titolo limit ?", par + [PESCA]):
        if nucleo.puo("strumento", r["id"]):
            fuori.append(_voce(r["titolo"], ("Bozza · " if r["stato"] == "bozza" else "") + _taglia(r["descrizione"], parole, 90), f"strumenti/{r['id']}"))
    return fuori[:PER_GRUPPO]


# id del gruppo, titolo, vista di cui usa l'icona, funzione
FONTI = [("contatti", "Contatti", "contatti", _contatti), ("corsi", "Corsi", "corsi", _corsi), ("lezioni", "Lezioni", "corsi", _lezioni),
         ("post", "Community", "community", _post), ("documenti", "Documenti", "documenti", _documenti),
         ("pagine", "Dentro i documenti", "documenti", _pagine), ("sondaggi", "Sondaggi", "sondaggi", _sondaggi),
         ("assemblee", "Assemblee ed eventi", "assemblee", _assemblee), ("tavolo", "Tavolo", "tavolo", _tavolo),
         ("regia", "Regia", "regia", _regia), ("strumenti", "Strumenti", "strumenti", _strumenti)]


@bp.route("/api/ricerca")
@accesso
def api_ricerca():
    q = testo(request.args, "q", 80)
    parole = _parole(q)
    if len(q) < 2 or not parole:
        return jsonify(q=q, gruppi=[])
    gruppi = []
    for gid, titolo, icona, fonte in FONTI:
        try:
            voci = fonte(parole)
        except Exception:
            voci = []       # tabella che manca o è cambiata: questa fonte tace, le altre no
        if voci:
            gruppi.append(dict(id=gid, titolo=titolo, icona=icona, voci=voci[:PER_GRUPPO]))
    return jsonify(q=q, gruppi=gruppi)
