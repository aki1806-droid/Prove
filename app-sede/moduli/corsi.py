"""Corsi — la formazione della sede: corsi fatti di moduli e lezioni (video, testo, allegati), quiz,
avanzamento di ogni persona, certificato in PDF con codice di verifica, andamento per il team.

Le iscrizioni e i progressi sono legati al contatto (contatto_id), non al profilo: così si può
iscrivere anche chi non si è ancora registrato, e trova il corso pronto quando entra.
Il team vede tutto in anteprima, senza che i suoi passaggi vengano registrati.
"""
import csv
import importlib
import io
import json
import os
import re
import secrets
import shutil
import threading
from datetime import date, datetime, timedelta
from urllib.parse import urlparse

from flask import Blueprint, Response, g, jsonify, render_template_string, request, send_file

import nucleo
from nucleo import (FILE, accesso, azione, db, errore, evento, imp, innesco, oggi, ora, registro, righe, riquadro, schema, solo_team,
                    testo, una)

bp = Blueprint("corsi", __name__)
CARTELLA = os.path.join(FILE, "corsi")
MAX_VIDEO, MAX_PDF, MAX_COVER = 40 * 1024 * 1024, 20 * 1024 * 1024, 8 * 1024 * 1024
MEDIA = {".mp4": "video/mp4", ".webm": "video/webm", ".mp3": "audio/mpeg"}
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]

schema("""
create table if not exists corsi(id integer primary key, titolo text not null, descrizione text not null default '', cover text,
  stato text not null default 'bozza', accesso text not null default 'tutti', certificato int not null default 1,
  soglia int not null default 70, in_ordine int not null default 0, creato text not null, aggiornato text not null,
  istruttore_nome text not null default '', istruttore_titolo text not null default '', istruttore_bio text not null default '',
  istruttore_foto text, difficolta text not null default '', argomento text not null default '', lingua text not null default '',
  commenti int not null default 0, accesso_giorni int);
create table if not exists corsi_moduli(id integer primary key, corso_id int not null references corsi(id) on delete cascade,
  titolo text not null, ordine int not null default 0, stato text not null default 'pubblicato');
create table if not exists corsi_lezioni(id integer primary key, corso_id int not null references corsi(id) on delete cascade,
  modulo_id int not null references corsi_moduli(id) on delete cascade, titolo text not null, testo text not null default '',
  video_tipo text not null default '', video_rif text, video_url text, video_nome text, durata int not null default 0,
  anteprima int not null default 0, ordine int not null default 0, stato text not null default 'pubblicato');
create index if not exists corsi_lezioni_corso on corsi_lezioni(corso_id);
create table if not exists corsi_allegati(id integer primary key, lezione_id int not null references corsi_lezioni(id) on delete cascade,
  tipo text not null default 'pdf', nome text not null, file text not null, peso int not null default 0, creato text not null);
create table if not exists corsi_quiz(id integer primary key, corso_id int not null references corsi(id) on delete cascade,
  lezione_id int references corsi_lezioni(id) on delete cascade, titolo text not null, soglia int, obbligatorio int not null default 1);
create table if not exists corsi_domande(id integer primary key, quiz_id int not null references corsi_quiz(id) on delete cascade,
  testo text not null, tipo text not null default 'singola', spiegazione text not null default '', ordine int not null default 0);
create table if not exists corsi_risposte(id integer primary key, domanda_id int not null references corsi_domande(id) on delete cascade,
  testo text not null, giusta int not null default 0, ordine int not null default 0);
create table if not exists corsi_tentativi(id integer primary key, quiz_id int not null references corsi_quiz(id) on delete cascade,
  contatto_id int not null references contatti(id) on delete cascade, quando text not null, punteggio int not null,
  superato int not null, risposte text);
create index if not exists corsi_tentativi_chi on corsi_tentativi(contatto_id, quiz_id);
create table if not exists corsi_iscrizioni(id integer primary key, corso_id int not null references corsi(id) on delete cascade,
  contatto_id int not null references contatti(id) on delete cascade, quando text not null, origine text not null default '',
  completato text, minuti int, codice text, inizio text, giorni int, revocato text, unique(corso_id, contatto_id));
create unique index if not exists corsi_iscrizioni_codice on corsi_iscrizioni(codice);
create table if not exists corsi_progressi(lezione_id int not null references corsi_lezioni(id) on delete cascade,
  contatto_id int not null references contatti(id) on delete cascade, aperta text, completata text, contata int not null default 0, da_team text, primary key(lezione_id, contatto_id));
create table if not exists corsi_commenti(id integer primary key, corso_id int not null references corsi(id) on delete cascade,
  lezione_id int not null references corsi_lezioni(id) on delete cascade, utente_id int not null, contatto_id int, autore text not null,
  team int not null default 0, risposta_a int references corsi_commenti(id) on delete cascade, testo text not null, quando text not null,
  nascosto int not null default 0);
create index if not exists corsi_commenti_lezione on corsi_commenti(lezione_id, id);
create table if not exists corsi_dirette(id integer primary key, corso_id int not null references corsi(id) on delete cascade,
  titolo text not null, descrizione text not null default '', quando text not null, durata int not null default 60, link text not null,
  stato text not null default 'programma', registrazione text, creato text not null);
create index if not exists corsi_dirette_corso on corsi_dirette(corso_id, quando);
""")

innesco("corso_iscritto", "Iscrizione a un corso", ["corso_id"])
innesco("lezione_completata", "Lezione completata", ["corso_id"])
innesco("quiz_superato", "Quiz superato", ["corso_id"])
innesco("corso_completato", "Corso completato", ["corso_id"])
innesco("lezione_commentata", "Commento a una lezione di un corso", ["corso_id"])

# Colonne aggiunte dopo la prima versione: nelle sedi già avviate le tabelle esistono già e «create table if not exists»
# non le tocca, quindi si aggiungono qui, una volta sola per processo, prima della prima richiesta.
AGGIUNTE = [("corsi", "istruttore_nome", "text not null default ''"), ("corsi", "istruttore_titolo", "text not null default ''"),
            ("corsi", "istruttore_bio", "text not null default ''"), ("corsi", "istruttore_foto", "text"),
            ("corsi", "difficolta", "text not null default ''"), ("corsi", "argomento", "text not null default ''"),
            ("corsi", "lingua", "text not null default ''"), ("corsi", "commenti", "int not null default 0"), ("corsi", "accesso_giorni", "int"),
            ("corsi_moduli", "stato", "text not null default 'pubblicato'"), ("corsi_lezioni", "stato", "text not null default 'pubblicato'"),
            ("corsi_iscrizioni", "inizio", "text"), ("corsi_iscrizioni", "giorni", "int"), ("corsi_iscrizioni", "revocato", "text"),
            ("corsi_progressi", "da_team", "text")]
_LUCCHETTO = threading.Lock()


def _pronto():
    if nucleo.app.config.get("CORSI_COLONNE"):
        return
    with _LUCCHETTO:
        if nucleo.app.config.get("CORSI_COLONNE"):
            return
        d = db()
        for tabella, colonna, tipo in AGGIUNTE:  # nomi fissi scritti qui sopra, mai dall'utente
            if colonna not in [r[1] for r in d.execute(f"pragma table_info({tabella})")]:
                d.execute(f"alter table {tabella} add column {colonna} {tipo}")
        d.commit()
        nucleo.app.config["CORSI_COLONNE"] = True


bp.before_app_request(_pronto)
DIFFICOLTA = {"": "", "base": "Base", "intermedio": "Intermedio", "avanzato": "Avanzato"}


# ---------------------------------------------------------------- attrezzi

def _j():
    j = request.get_json(force=True, silent=True)
    return j if isinstance(j, dict) else {}


def _intero(v, minimo, massimo, predefinito):
    try:
        return max(minimo, min(massimo, int(v)))
    except (TypeError, ValueError):
        return predefinito


def _esatto(v, minimo, massimo):
    """Un numero intero fra minimo e massimo, oppure None: a differenza di _intero non corregge, rifiuta."""
    try:
        n = int(str(v).strip()) if not isinstance(v, bool) else None
    except (TypeError, ValueError):
        return None
    return n if n is not None and minimo <= n <= massimo else None


def _chi():
    """Il contatto di chi sta seguendo i corsi. Il team guarda in anteprima: nessun contatto."""
    return None if g.team else g.utente.get("contatto_id")


def _iscrizione(corso_id, contatto_id):
    return una("select * from corsi_iscrizioni where corso_id=? and contatto_id=?", (corso_id, contatto_id)) if contatto_id else None


def _corso(corso_id):
    """Il corso, se chi chiede può vederlo: il team sempre; gli altri solo se è pubblicato, aperto a loro
    e non riservato a livelli diversi dal loro. Ogni rotta che mostra il corso o un suo pezzo (lezioni, video,
    allegati, quiz, certificato) passa da qui: per chi non può, il corso non esiste."""
    c = una("select * from corsi where id=?", (corso_id,))
    if not c or g.team:
        return c
    if c["stato"] != "pubblicato" or not nucleo.puo("corso", corso_id):
        return None
    if c["accesso"] == "iscritti" and not _iscrizione(corso_id, _chi()):
        return None
    return c


PUBBLICATA = "l.stato='pubblicato' and m.stato='pubblicato'"  # una lezione si vede se lei e il suo modulo sono pubblicati


def _lezioni(corso_id, pubblicate=False):
    """Le lezioni del corso in ordine. Con pubblicate=True solo quelle che i soci vedono (lezione e modulo non in bozza)."""
    return righe("select l.*, m.stato modulo_stato from corsi_lezioni l join corsi_moduli m on m.id=l.modulo_id where l.corso_id=? "
                 + ("and " + PUBBLICATA + " " if pubblicate else "") + "order by m.ordine, m.id, l.ordine, l.id", (corso_id,))


def _accesso(i):
    """L'accesso di un'iscrizione: attivo, non ancora cominciato, scaduto o revocato. La durata si conta dal giorno d'inizio
    (se manca, dal giorno dell'iscrizione): con 30 giorni dal 1° del mese, l'ultimo giorno buono è il 30."""
    if not i:
        return None
    inizio, fino = (i["inizio"] or i["quando"])[:10], None
    if i["giorni"]:
        fino = (date.fromisoformat(inizio) + timedelta(days=i["giorni"] - 1)).isoformat()
    stato = "revocato" if i["revocato"] else "non_iniziato" if inizio > oggi() else "scaduto" if fino and fino < oggi() else "attivo"
    return dict(stato=stato, inizio=inizio, data_inizio=i["inizio"], giorni=i["giorni"], fino=fino)


def _blocco(i):
    """La frase che spiega perché il corso non si apre, oppure None se l'accesso è attivo (o non c'è iscrizione)."""
    a = _accesso(i)
    if not a or a["stato"] == "attivo":
        return None
    if a["stato"] == "revocato":
        return "Il tuo accesso a questo corso è stato sospeso dalla sede. Scrivi alla sede per chiedere di riaprirlo."
    if a["stato"] == "non_iniziato":
        return f"Il tuo accesso a questo corso comincia il {_data_lunga(a['inizio'])}: fino a quel giorno il corso non si apre."
    return f"Il tuo accesso a questo corso è scaduto il {_data_lunga(a['fino'])}. Scrivi alla sede per chiedere di prolungarlo."


def _quadro(c, contatto_id, team=False):
    """A che punto è una persona in un corso: lezioni fatte, lezioni aperte, quiz superati, prossimo passo."""
    lez = _lezioni(c["id"], not team)  # le lezioni in bozza, per chi studia, non esistono
    quiz = righe("select q.*, (select count(*) from corsi_domande d where d.quiz_id=q.id) domande from corsi_quiz q where q.corso_id=?", (c["id"],))
    if not team:
        visibili = {l["id"] for l in lez} | {None}
        quiz = [q for q in quiz if q["domande"] and q["lezione_id"] in visibili]  # un quiz senza domande non esiste, per chi studia
    isc = _iscrizione(c["id"], contatto_id)
    fatte, migliori = set(), {}
    if contatto_id:
        fatte = {r["lezione_id"] for r in righe(
            "select p.lezione_id from corsi_progressi p join corsi_lezioni l on l.id=p.lezione_id "
            "where l.corso_id=? and p.contatto_id=? and p.completata is not null", (c["id"], contatto_id))}
        for r in righe("select t.quiz_id, max(t.punteggio) migliore, max(t.superato) superato, count(*) tentativi from corsi_tentativi t "
                       "join corsi_quiz q on q.id=t.quiz_id where q.corso_id=? and t.contatto_id=? group by t.quiz_id", (c["id"], contatto_id)):
            migliori[r["quiz_id"]] = r
    per_lezione = {q["lezione_id"]: q for q in quiz}

    def scheda_quiz(q):
        m = migliori.get(q["id"]) or {}
        return dict(id=q["id"], titolo=q["titolo"], obbligatorio=bool(q["obbligatorio"]), domande=q["domande"],
                    soglia=q["soglia"] if q["soglia"] is not None else c["soglia"], superato=bool(m.get("superato")),
                    migliore=m.get("migliore"), tentativi=m.get("tentativi", 0))

    fin_qui, fuori, prossima = True, [], None
    for l in lez:
        q = per_lezione.get(l["id"])
        s = dict(id=l["id"], modulo_id=l["modulo_id"], titolo=l["titolo"], durata=l["durata"], anteprima=bool(l["anteprima"]),
                 video=l["video_tipo"] or "", testo=bool(l["testo"]), fatta=l["id"] in fatte, quiz=scheda_quiz(q) if q else None,
                 stato=l["stato"], bozza=l["stato"] != "pubblicato" or l["modulo_stato"] != "pubblicato")
        s["aperta"] = bool(team or l["anteprima"] or (isc and (not c["in_ordine"] or fin_qui)))
        ok_quiz = not q or not q["obbligatorio"] or s["quiz"]["superato"]
        if isc and prossima is None and s["aperta"]:
            if not s["fatta"]:
                prossima = dict(tipo="l", id=l["id"])
            elif q and not ok_quiz:
                prossima = dict(tipo="q", id=q["id"])
        fin_qui = fin_qui and s["fatta"] and ok_quiz
        fuori.append(s)
    tutte = bool(lez) and all(s["fatta"] for s in fuori)
    finale = None
    if None in per_lezione:
        finale = scheda_quiz(per_lezione[None])
        finale["aperta"] = bool(team or (isc and tutte))
        if isc and prossima is None and finale["aperta"] and not finale["superato"]:
            prossima = dict(tipo="q", id=finale["id"])
    da_superare = [s["quiz"] for s in fuori if s["quiz"]] + ([finale] if finale else [])
    return dict(lezioni=fuori, finale=finale, iscrizione=isc, fatte=len([s for s in fuori if s["fatta"]]), totale=len(fuori),
                minuti=sum(s["durata"] for s in fuori), prossima=prossima,
                finito=tutte and all(q["superato"] for q in da_superare if q["obbligatorio"]))


def _iscrivi(corso_id, contatto_id, origine, inizio=None, giorni=None):
    """-> True se l'iscrizione è nuova. Fa partire l'evento corso_iscritto. Senza una durata scelta vale quella del corso, se c'è."""
    _pronto()
    c = una("select id, titolo, accesso_giorni from corsi where id=?", (corso_id,))
    if not c or not contatto_id or not una("select 1 from contatti where id=?", (contatto_id,)):
        return False
    nuova = db().execute("insert or ignore into corsi_iscrizioni(corso_id, contatto_id, quando, origine, inizio, giorni) values(?,?,?,?,?,?)",
                         (corso_id, contatto_id, ora(), origine, inizio, giorni or c["accesso_giorni"])).rowcount
    db().commit()
    if nuova:
        evento("corso_iscritto", contatto_id, corso_id=corso_id, corso=c["titolo"])
    return bool(nuova)


def _codice():
    alfabeto = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # senza 0/O e 1/I, che si confondono
    while True:
        k = "".join(secrets.choice(alfabeto) for _ in range(10))
        k = k[:5] + "-" + k[5:]
        if not una("select 1 from corsi_iscrizioni where codice=?", (k,)):
            return k


def _chiudi_se_finito(c, contatto_id):
    """Se la persona ha fatto tutto, segna il corso come completato (una volta sola). -> True se è appena successo."""
    q = _quadro(c, contatto_id)
    i = q["iscrizione"]
    if not i or i["completato"] or not q["finito"]:
        return False
    db().execute("update corsi_iscrizioni set completato=?, minuti=?, codice=? where id=? and completato is null",
                 (ora(), q["minuti"], _codice(), i["id"]))
    db().commit()
    evento("corso_completato", contatto_id, corso_id=c["id"], corso=c["titolo"])
    return True


def _percorso(nome):
    return os.path.join(CARTELLA, os.path.basename(nome or "-"))


def _butta(nome):
    if nome:
        try:
            os.remove(_percorso(nome))
        except OSError:
            pass


def _ricevi(campo, massimo, cosa):
    """Legge il file caricato e ne controlla il peso. -> (file, estensione, peso, primi byte) oppure (None, messaggio)."""
    f = request.files.get(campo)
    if not f or not f.filename:
        return None, "Scegli un file da caricare."
    f.stream.seek(0, 2)
    peso = f.stream.tell()
    f.stream.seek(0)
    if peso == 0:
        return None, "Il file è vuoto."
    if peso > massimo:
        return None, f"{cosa} troppo grande: il massimo è {massimo // (1024 * 1024)} MB."
    inizio = f.stream.read(16)
    f.stream.seek(0)
    return (f, os.path.splitext(f.filename)[1].lower(), peso, inizio), None


def _scrivi(f, est):
    os.makedirs(CARTELLA, exist_ok=True)
    nome = secrets.token_hex(16) + est
    f.save(_percorso(nome))
    return nome


def _tipo_media(est, inizio):
    """Controlla che il contenuto sia davvero quello che l'estensione dice."""
    if est == ".mp4":
        return inizio[4:8] == b"ftyp"
    if est == ".webm":
        return inizio[:4] == b"\x1a\x45\xdf\xa3"
    if est == ".mp3":
        return inizio[:3] == b"ID3" or (len(inizio) > 1 and inizio[0] == 0xFF and inizio[1] & 0xE0 == 0xE0)
    return False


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


def _video(l):
    """Come si guarda il video di una lezione, per il browser."""
    if l["video_tipo"] == "youtube":
        return dict(tipo="youtube", embed=f"https://www.youtube-nocookie.com/embed/{l['video_rif']}?rel=0")
    if l["video_tipo"] == "vimeo":
        n, _, h = (l["video_rif"] or "").partition(":")
        return dict(tipo="vimeo", embed=f"https://player.vimeo.com/video/{n}?dnt=1" + (f"&h={h}" if h else ""))
    if l["video_tipo"] == "file":
        est = os.path.splitext(l["video_rif"] or "")[1]
        return dict(tipo="audio" if est == ".mp3" else "file", url=f"/api/corsi/file/video/{l['id']}", mime=MEDIA.get(est, ""))
    return None


def _voce():
    """La funzione che genera l'audio, se il modulo Integrazioni la offre. Altrimenti None."""
    try:
        f = getattr(importlib.import_module("moduli.integrazioni"), "voce", None)
        return f if callable(f) else None
    except Exception:
        return None


def _nome_contatto(contatto_id):
    c = una("select trim(nome || ' ' || cognome) nome, email from contatti where id=?", (contatto_id,)) or {}
    if c.get("nome"):
        return c["nome"]
    u = una("select nome from utenti where contatto_id=?", (contatto_id,))
    return (u or {}).get("nome") or c.get("email") or "—"


def _data_lunga(t):
    try:
        d = datetime.fromisoformat(t)
        return f"{d.day} {MESI[d.month - 1]} {d.year}"
    except (TypeError, ValueError):
        return ""


def _ore(minuti):
    o, m = divmod(int(minuti or 0), 60)
    pezzi = ([f"{o} {'ora' if o == 1 else 'ore'}"] if o else []) + ([f"{m} {'minuto' if m == 1 else 'minuti'}"] if m else [])
    return " e ".join(pezzi)


def _pubblico(c):
    x = dict(id=c["id"], titolo=c["titolo"], descrizione=c["descrizione"], cover=bool(c["cover"]), stato=c["stato"],
             accesso=c["accesso"], certificato=bool(c["certificato"]), soglia=c["soglia"], in_ordine=bool(c["in_ordine"]),
             aggiornato=c["aggiornato"], difficolta=c["difficolta"], argomento=c["argomento"], lingua=c["lingua"],
             commenti=bool(c["commenti"]),
             istruttore=dict(nome=c["istruttore_nome"], titolo=c["istruttore_titolo"], bio=c["istruttore_bio"], foto=bool(c["istruttore_foto"])))
    if g.get("team"):
        x["accesso_giorni"] = c["accesso_giorni"]
        x["livelli"] = nucleo.livelli_di("corso", c["id"])  # a quali livelli è riservato (vuoto = a tutti quelli che hanno i corsi)
    return x


# ---------------------------------------------------------------- catalogo e pagina del corso

@bp.route("/api/corsi")
@accesso
def elenco():
    """Team: tutti i corsi con i numeri. Socio: i corsi pubblicati che può vedere, con il suo avanzamento."""
    fuori = []
    for c in righe("select * from corsi order by (stato='bozza'), aggiornato desc, id desc"):
        if g.team:
            n = una("select (select count(*) from corsi_lezioni where corso_id=:c) lezioni, "
                    "(select coalesce(sum(durata),0) from corsi_lezioni where corso_id=:c) minuti, "
                    "(select count(*) from corsi_iscrizioni where corso_id=:c) iscritti, "
                    "(select count(*) from corsi_iscrizioni where corso_id=:c and completato is not null) completati", {"c": c["id"]})
            fuori.append({**_pubblico(c), **n})
            continue
        if not _corso(c["id"]):
            continue
        q, i = _quadro(c, _chi()), None
        i = q["iscrizione"]
        fuori.append({**_pubblico(c), "lezioni": q["totale"], "minuti": q["minuti"], "fatte": q["fatte"], "iscritto": bool(i),
                      "completato": i["completato"] if i else None, "prossima": None if _blocco(i) else q["prossima"], "accesso": _accesso(i),
                      "anteprime": len([l for l in q["lezioni"] if l["anteprima"]])})
    return jsonify(corsi=fuori, team=g.team)


@bp.route("/api/corsi/conto")
@accesso
def conto():
    """Quanti corsi ha in corso chi chiede (per il numero accanto alla voce di menu)."""
    if g.team or not _chi():
        return jsonify(n=0)
    rr = righe("select c.id, i.quando, i.inizio, i.giorni, i.revocato from corsi_iscrizioni i join corsi c on c.id=i.corso_id "
               "where i.contatto_id=? and i.completato is null and c.stato='pubblicato'", (_chi(),))
    return jsonify(n=len(nucleo.visibili("corso", [r["id"] for r in rr if not _blocco(r)])))


@bp.route("/api/corsi/<int:corso_id>")
@accesso
def dettaglio(corso_id):
    c = _corso(corso_id)
    if not c:
        return errore("Questo corso non c'è, oppure non è ancora aperto.", 404)
    q = _quadro(c, _chi(), g.team)
    i = q["iscrizione"]
    codice = i["codice"] if i and i["completato"] and c["certificato"] else None
    if _blocco(i):  # accesso scaduto, sospeso o non ancora cominciato: il corso non si apre e si dice perché
        return jsonify(errore=_blocco(i), accesso=_accesso(i), corso=dict(id=c["id"], titolo=c["titolo"]), codice=codice), 403
    moduli = righe("select id, titolo, stato from corsi_moduli where corso_id=? order by ordine, id", (corso_id,))
    for m in moduli:
        m["lezioni"] = [l for l in q["lezioni"] if l["modulo_id"] == m["id"]]
    if not g.team:
        moduli = [m for m in moduli if m["lezioni"]]
    dirette = _dirette(corso_id)
    fuori = dict(corso=_pubblico(c), moduli=moduli, finale=q["finale"], fatte=q["fatte"], totale=q["totale"], minuti=q["minuti"],
                 prossima=q["prossima"], iscritto=bool(i), completato=i["completato"] if i else None, codice=codice, team=g.team,
                 accesso=_accesso(i), dirette=dirette if (i or g.team) else [], dirette_n=len([x for x in dirette if x["stato"] == "programma"]))
    if g.team:
        fuori.update(voce=bool(_voce()), iscritti=una("select count(*) n from corsi_iscrizioni where corso_id=?", (corso_id,))["n"])
    return jsonify(fuori)


@bp.route("/api/corsi/<int:corso_id>/iscrivimi", methods=["POST"])
@accesso
def iscrivimi(corso_id):
    c = _corso(corso_id)
    if not c:
        return errore("Questo corso non c'è, oppure non è ancora aperto.", 404)
    if g.team:
        return errore("Il team vede i corsi in anteprima e non ha bisogno di iscriversi.")
    if not _chi():
        return errore("Il tuo profilo non è collegato a una scheda contatto: chiedi al team di sistemarlo.")
    if _blocco(_iscrizione(corso_id, _chi())):
        return errore(_blocco(_iscrizione(corso_id, _chi())), 403)
    if c["accesso"] != "tutti":
        return errore("A questo corso iscrive il team: scrivi alla sede per chiedere di partecipare.", 403)
    _iscrivi(corso_id, _chi(), "da solo")
    return jsonify(ok=True, prossima=_quadro(c, _chi())["prossima"])


# ---------------------------------------------------------------- lezione

def _lezione(lezione_id):
    """-> (lezione, corso, quadro, scheda della lezione nel quadro) se chi chiede può aprirla, altrimenti (None, messaggio, codice)."""
    l = una("select * from corsi_lezioni where id=?", (lezione_id,))
    c = l and _corso(l["corso_id"])
    if not c:
        return None, "Questa lezione non c'è, oppure il corso non è ancora aperto.", 404
    q = _quadro(c, _chi(), g.team)
    s = next((x for x in q["lezioni"] if x["id"] == lezione_id), None)
    if not s:  # lezione in bozza: per chi studia non esiste
        return None, "Questa lezione non c'è, oppure il corso non è ancora aperto.", 404
    if _blocco(q["iscrizione"]):
        return None, _blocco(q["iscrizione"]), 403
    if not s["aperta"]:
        if not q["iscrizione"]:
            return None, "Per seguire questa lezione bisogna iscriversi al corso.", 403
        return None, "Questa lezione si apre quando hai completato quelle che vengono prima.", 403
    return (l, c, q, s), None, 200


@bp.route("/api/corsi/lezioni/<int:lezione_id>")
@accesso
def lezione(lezione_id):
    r, msg, codice = _lezione(lezione_id)
    if not r:  # se la lezione è solo chiusa (403) si dice anche di quale corso è, per poterci tornare
        return (jsonify(errore=msg, corso_id=una("select corso_id from corsi_lezioni where id=?", (lezione_id,))["corso_id"]), 403) if codice == 403 else errore(msg, codice)
    l, c, q, s = r
    i = q["iscrizione"]
    if i:
        db().execute("insert into corsi_progressi(lezione_id, contatto_id, aperta) values(?,?,?) "
                     "on conflict(lezione_id, contatto_id) do update set aperta=coalesce(aperta, excluded.aperta)", (lezione_id, _chi(), ora()))
        db().commit()
    n = [x["id"] for x in q["lezioni"]].index(lezione_id)
    vicina = lambda k: (dict(id=q["lezioni"][k]["id"], titolo=q["lezioni"][k]["titolo"], aperta=q["lezioni"][k]["aperta"])
                        if 0 <= k < len(q["lezioni"]) else None)
    moduli = righe("select id, titolo from corsi_moduli where corso_id=? order by ordine, id", (c["id"],))
    for m in moduli:
        m["lezioni"] = [x for x in q["lezioni"] if x["modulo_id"] == m["id"]]
    scheda = dict(id=l["id"], titolo=l["titolo"], testo=l["testo"], durata=l["durata"], anteprima=bool(l["anteprima"]),
                  modulo_id=l["modulo_id"], video=_video(l), fatta=s["fatta"], quiz=s["quiz"], stato=l["stato"], bozza=s["bozza"],
                  allegati=righe("select id, tipo, nome, peso from corsi_allegati where lezione_id=? order by id", (lezione_id,)))
    if g.team:
        scheda.update(video_url=l["video_url"] or "", video_nome=l["video_nome"] or "")
    return jsonify(corso=_pubblico(c), lezione=scheda, prec=vicina(n - 1), succ=vicina(n + 1), numero=n + 1, totale=q["totale"],
                   fatte=q["fatte"], moduli=[m for m in moduli if m["lezioni"]], finale=q["finale"], iscritto=bool(i),
                   completato=i["completato"] if i else None, prossima=q["prossima"], team=g.team,
                   voce=bool(_voce()) if g.team else False)


@bp.route("/api/corsi/lezioni/<int:lezione_id>/completa", methods=["POST"])
@accesso
def completa(lezione_id):
    r, msg, codice = _lezione(lezione_id)
    if not r:
        return errore(msg, codice)
    l, c, q, s = r
    i = q["iscrizione"]
    if g.team:
        return errore("Stai guardando in anteprima: i passaggi del team non vengono registrati.")
    if not i:
        return errore("Per segnare le lezioni bisogna iscriversi al corso.", 403)
    fatta = _j().get("fatta", True) is not False
    if not fatta:
        if i["completato"]:
            return errore("Il corso è già completato: le lezioni restano segnate.")
        db().execute("update corsi_progressi set completata=null, da_team=null where lezione_id=? and contatto_id=?", (lezione_id, _chi()))
        db().commit()
        return jsonify(ok=True, fatta=False, corso_completato=False)
    if s["fatta"]:
        return jsonify(ok=True, fatta=True, corso_completato=False, prossima=q["prossima"])
    prima = not una("select 1 from corsi_progressi where lezione_id=? and contatto_id=? and contata=1", (lezione_id, _chi()))
    db().execute("insert into corsi_progressi(lezione_id, contatto_id, aperta, completata, contata) values(?,?,?,?,1) "
                 "on conflict(lezione_id, contatto_id) do update set completata=excluded.completata, contata=1, da_team=null", (lezione_id, _chi(), ora(), ora()))
    db().commit()
    if prima:  # chi toglie il segno e lo rimette non fa ripartire le automazioni
        evento("lezione_completata", _chi(), corso_id=c["id"], lezione_id=lezione_id, lezione=l["titolo"])
    finito = _chiudi_se_finito(c, _chi())
    return jsonify(ok=True, fatta=True, corso_completato=finito, prossima=_quadro(c, _chi())["prossima"])


# ---------------------------------------------------------------- quiz

def _quiz(quiz_id):
    """-> (quiz, corso, scheda del quiz nel quadro) se chi chiede può farlo, altrimenti (None, messaggio, codice)."""
    z = una("select * from corsi_quiz where id=?", (quiz_id,))
    c = z and _corso(z["corso_id"])
    if not c:
        return None, "Questo quiz non c'è, oppure il corso non è ancora aperto.", 404
    q = _quadro(c, _chi(), g.team)
    if not g.team and not q["iscrizione"]:
        return None, "Per fare il quiz bisogna iscriversi al corso.", 403
    if _blocco(q["iscrizione"]):
        return None, _blocco(q["iscrizione"]), 403
    if z["lezione_id"] is None:
        s = q["finale"]
        if not s:
            return None, "Questo quiz non è ancora pronto.", 404
        if not s["aperta"]:
            return None, "Il quiz finale si apre quando hai completato tutte le lezioni.", 403
    else:
        l = next((x for x in q["lezioni"] if x["id"] == z["lezione_id"]), None)
        s = l and l["quiz"]
        if not s:
            return None, "Questo quiz non è ancora pronto.", 404
        if not l["aperta"]:
            return None, "Questo quiz si apre quando hai completato le lezioni che vengono prima.", 403
    return (z, c, s), None, 200


def _domande(quiz_id, con_soluzioni):
    dd = righe("select id, testo, tipo, spiegazione from corsi_domande where quiz_id=? order by ordine, id", (quiz_id,))
    rr = righe("select r.id, r.domanda_id, r.testo, r.giusta from corsi_risposte r join corsi_domande d on d.id=r.domanda_id "
               "where d.quiz_id=? order by r.ordine, r.id", (quiz_id,))
    for d in dd:
        d["risposte"] = [dict(id=r["id"], testo=r["testo"], **({"giusta": bool(r["giusta"])} if con_soluzioni else {}))
                         for r in rr if r["domanda_id"] == d["id"]]
        if not con_soluzioni:
            del d["spiegazione"]  # la spiegazione dice la risposta: arriva solo dopo la consegna
    return dd


@bp.route("/api/corsi/quiz/<int:quiz_id>")
@accesso
def quiz(quiz_id):
    """Il quiz da fare: domande e risposte possibili, mai quali sono giuste."""
    r, msg, codice = _quiz(quiz_id)
    if not r:
        return (jsonify(errore=msg, corso_id=una("select corso_id from corsi_quiz where id=?", (quiz_id,))["corso_id"]), 403) if codice == 403 else errore(msg, codice)
    z, c, s = r
    tentativi = righe("select quando, punteggio, superato from corsi_tentativi where quiz_id=? and contatto_id=? order by id desc limit 10",
                      (quiz_id, _chi())) if _chi() else []
    return jsonify(corso=dict(id=c["id"], titolo=c["titolo"]), quiz=dict(s, lezione_id=z["lezione_id"]),
                   domande=_domande(quiz_id, False), tentativi=tentativi, team=g.team)


@bp.route("/api/corsi/quiz/<int:quiz_id>/consegna", methods=["POST"])
@accesso
def consegna(quiz_id):
    r, msg, codice = _quiz(quiz_id)
    if not r:
        return errore(msg, codice)
    z, c, s = r
    dd = _domande(quiz_id, True)
    if not dd:
        return errore("Questo quiz non ha ancora domande.")
    date = _j().get("risposte")
    if not isinstance(date, dict):
        return errore("Mancano le risposte: scegli una risposta per ogni domanda e consegna di nuovo.")
    giuste, correzione, tenute = 0, [], {}
    for d in dd:
        valide = {x["id"] for x in d["risposte"]}
        v = date.get(str(d["id"])) or []
        scelte = {x for x in (v if isinstance(v, list) else [v]) if isinstance(x, int) and x in valide}
        if d["tipo"] == "singola" and len(scelte) > 1:
            scelte = set()
        corrette = {x["id"] for x in d["risposte"] if x["giusta"]}
        bene = bool(scelte) and scelte == corrette
        giuste += bene
        tenute[str(d["id"])] = sorted(scelte)
        correzione.append(dict(domanda_id=d["id"], giusta=bene, corrette=sorted(corrette), date=sorted(scelte), spiegazione=d["spiegazione"]))
    punteggio = round(100 * giuste / len(dd))
    superato = punteggio >= s["soglia"]
    finito, registrato = False, False
    if not g.team and _chi():
        gia = s["superato"]
        db().execute("insert into corsi_tentativi(quiz_id, contatto_id, quando, punteggio, superato, risposte) values(?,?,?,?,?,?)",
                     (quiz_id, _chi(), ora(), punteggio, int(superato), json.dumps(tenute)))
        db().commit()
        registrato = True
        if superato and not gia:
            evento("quiz_superato", _chi(), corso_id=c["id"], quiz_id=quiz_id, quiz=z["titolo"], punteggio=punteggio)
            finito = _chiudi_se_finito(c, _chi())
    return jsonify(punteggio=punteggio, superato=superato, soglia=s["soglia"], giuste=giuste, totale=len(dd), correzione=correzione,
                   corso_completato=finito, registrato=registrato,
                   prossima=_quadro(c, _chi())["prossima"] if registrato else None)


@bp.route("/api/corsi/<int:corso_id>/quiz/modifica")
@solo_team
def quiz_modifica(corso_id):
    """Per il team: il quiz di una lezione (?lezione=id) o quello finale, con le soluzioni. Se non c'è ancora, uno vuoto."""
    c = una("select id, titolo, soglia from corsi where id=?", (corso_id,))
    lid = request.args.get("lezione", type=int) or None
    l = una("select id, titolo from corsi_lezioni where id=? and corso_id=?", (lid, corso_id)) if lid else None
    if not c or (lid and not l):
        return errore("Corso o lezione non trovati.", 404)
    z = una("select * from corsi_quiz where corso_id=? and lezione_id is ?", (corso_id, lid))
    return jsonify(corso=c, lezione=l, quiz=dict(id=z["id"], titolo=z["titolo"], soglia=z["soglia"], obbligatorio=bool(z["obbligatorio"]),
                                                 domande=_domande(z["id"], True),
                                                 tentativi=una("select count(*) n from corsi_tentativi where quiz_id=?", (z["id"],))["n"]) if z else None)


@bp.route("/api/corsi/<int:corso_id>/quiz", methods=["POST"])
@solo_team
def quiz_salva(corso_id):
    """Salva tutto il quiz in una volta: titolo, soglia e domande con le risposte."""
    j = _j()
    c = una("select id from corsi where id=?", (corso_id,))
    lid = _intero(j.get("lezione_id"), 1, 10 ** 12, 0) or None
    if not c or (lid and not una("select 1 from corsi_lezioni where id=? and corso_id=?", (lid, corso_id))):
        return errore("Corso o lezione non trovati.", 404)
    domande = []
    for n, d in enumerate(j.get("domande") if isinstance(j.get("domande"), list) else [], 1):
        if not isinstance(d, dict):
            continue
        t, tipo = testo(d, "testo", 600), "multipla" if d.get("tipo") == "multipla" else "singola"
        risposte = [(testo(r, "testo", 300), 1 if r.get("giusta") else 0) for r in (d.get("risposte") or []) if isinstance(r, dict)]
        risposte = [r for r in risposte if r[0]]
        buone = sum(r[1] for r in risposte)
        if not t:
            return errore(f"La domanda {n} non ha il testo: scrivilo oppure togli la domanda.")
        if len(risposte) < 2:
            return errore(f"La domanda {n} deve avere almeno due risposte possibili.")
        if buone == 0:
            return errore(f"Nella domanda {n} segna qual è la risposta giusta.")
        if tipo == "singola" and buone > 1:
            return errore(f"La domanda {n} è a risposta singola ma ha più risposte giuste: tienine una, oppure scegli «più risposte».")
        domande.append((t, tipo, testo(d, "spiegazione", 1000), risposte[:10]))
    if len(domande) > 100:
        return errore("Un quiz può avere al massimo 100 domande.")
    soglia = None if j.get("soglia") in (None, "") else _intero(j.get("soglia"), 1, 100, None)
    titolo = testo(j, "titolo", 120) or ("Quiz della lezione" if lid else "Quiz finale")
    d = db()
    z = una("select id from corsi_quiz where corso_id=? and lezione_id is ?", (corso_id, lid))
    if z:
        d.execute("update corsi_quiz set titolo=?, soglia=?, obbligatorio=? where id=?", (titolo, soglia, 0 if j.get("obbligatorio") is False else 1, z["id"]))
        qid = z["id"]
        d.execute("delete from corsi_domande where quiz_id=?", (qid,))
    else:
        qid = d.execute("insert into corsi_quiz(corso_id, lezione_id, titolo, soglia, obbligatorio) values(?,?,?,?,?)",
                        (corso_id, lid, titolo, soglia, 0 if j.get("obbligatorio") is False else 1)).lastrowid
    for n, (t, tipo, sp, risposte) in enumerate(domande):
        did = d.execute("insert into corsi_domande(quiz_id, testo, tipo, spiegazione, ordine) values(?,?,?,?,?)", (qid, t, tipo, sp, n)).lastrowid
        d.executemany("insert into corsi_risposte(domanda_id, testo, giusta, ordine) values(?,?,?,?)",
                      [(did, r[0], r[1], k) for k, r in enumerate(risposte)])
    d.execute("update corsi set aggiornato=? where id=?", (ora(), corso_id))
    d.commit()
    return jsonify(ok=True, id=qid, domande=len(domande))


@bp.route("/api/corsi/quiz/<int:quiz_id>", methods=["DELETE"])
@solo_team
def quiz_elimina(quiz_id):
    db().execute("delete from corsi_quiz where id=?", (quiz_id,))
    db().commit()
    return jsonify(ok=True)


# ---------------------------------------------------------------- file: copertina, video, allegati

def _manda(nome, mimetype, come=None, scarica=False):
    p = _percorso(nome)
    if not nome or not os.path.isfile(p):
        return errore("Il file non c'è più: caricalo di nuovo.", 404)
    return send_file(p, mimetype=mimetype, conditional=True, download_name=come, as_attachment=scarica)  # conditional: richieste Range


@bp.route("/api/corsi/file/cover/<int:corso_id>")
@accesso
def file_cover(corso_id):
    c = _corso(corso_id)
    if not c or not c["cover"]:
        return errore("Nessuna copertina.", 404)
    return _manda(c["cover"], "image/jpeg")


@bp.route("/api/corsi/file/video/<int:lezione_id>")
@accesso
def file_video(lezione_id):
    r, msg, codice = _lezione(lezione_id)
    if not r:
        return errore(msg, codice)
    l = r[0]
    if l["video_tipo"] != "file":
        return errore("Questa lezione non ha un video caricato.", 404)
    return _manda(l["video_rif"], MEDIA.get(os.path.splitext(l["video_rif"])[1], "application/octet-stream"))


@bp.route("/api/corsi/file/allegato/<int:allegato_id>")
@accesso
def file_allegato(allegato_id):
    a = una("select * from corsi_allegati where id=?", (allegato_id,))
    if not a:  # stessa risposta di un allegato che c'è ma non si può vedere
        return errore("Questa lezione non c'è, oppure il corso non è ancora aperto.", 404)
    r, msg, codice = _lezione(a["lezione_id"])
    if not r:
        return errore(msg, codice)
    if a["tipo"] == "audio":
        return _manda(a["file"], "audio/mpeg")
    return _manda(a["file"], "application/pdf", come=a["nome"] if a["nome"].lower().endswith(".pdf") else a["nome"] + ".pdf",
                  scarica=request.args.get("scarica") == "1")


# ---------------------------------------------------------------- gestione (team): corso

@bp.route("/api/corsi", methods=["POST"])
@solo_team
def corso_salva():
    """Crea un corso (senza id) o ne cambia le impostazioni (con id: solo i campi presenti)."""
    j = _j()
    d = db()
    if not j.get("id"):
        titolo = testo(j, "titolo", 120)
        if len(titolo) < 3:
            return errore("Dai un titolo al corso (almeno 3 caratteri).")
        cid = d.execute("insert into corsi(titolo, descrizione, creato, aggiornato) values(?,?,?,?)",
                        (titolo, testo(j, "descrizione", 2000), ora(), ora())).lastrowid
        d.execute("insert into corsi_moduli(corso_id, titolo, ordine) values(?,?,0)", (cid, "Modulo 1"))
        d.commit()
        registro("creato corso", titolo)
        j = {**j, "id": cid, "titolo": titolo}
    c = una("select * from corsi where id=?", (j.get("id"),))
    if not c:
        return errore("Corso non trovato.", 404)
    n = dict(c)
    if "titolo" in j:
        n["titolo"] = testo(j, "titolo", 120)
        if len(n["titolo"]) < 3:
            return errore("Dai un titolo al corso (almeno 3 caratteri).")
    if "descrizione" in j:
        n["descrizione"] = testo(j, "descrizione", 2000)
    if j.get("accesso") in ("tutti", "iscritti"):
        n["accesso"] = j["accesso"]
    for k in ("certificato", "in_ordine"):
        if k in j:
            n[k] = 1 if j[k] in (True, 1, "1") else 0
    if "soglia" in j:
        n["soglia"] = _intero(j["soglia"], 1, 100, c["soglia"])
    if j.get("stato") in ("bozza", "pubblicato"):
        if j["stato"] == "pubblicato" and not _lezioni(c["id"], True):
            return errore("Prima di pubblicare aggiungi almeno una lezione (e controlla che non sia in bozza).")
        n["stato"] = j["stato"]
    # scheda del corso: chi lo tiene, per chi è, in che lingua
    for k, lungo in (("istruttore_nome", 80), ("istruttore_titolo", 120), ("argomento", 60), ("lingua", 40)):
        if k in j:
            n[k] = testo(j, k, lungo)
    if "istruttore_bio" in j:
        n["istruttore_bio"] = "\n".join(x.strip() for x in testo(j, "istruttore_bio", 1500).split("\n")).strip()
    if "difficolta" in j:
        if j["difficolta"] not in DIFFICOLTA:
            return errore("La difficoltà può essere: base, intermedio o avanzato (oppure vuota).")
        n["difficolta"] = j["difficolta"]
    if "commenti" in j:
        n["commenti"] = 1 if j["commenti"] in (True, 1, "1") else 0
    if "accesso_giorni" in j:
        if j["accesso_giorni"] in (None, "", 0, "0"):
            n["accesso_giorni"] = None
        else:
            n["accesso_giorni"] = _esatto(j["accesso_giorni"], 1, 3650)
            if not n["accesso_giorni"]:
                return errore("La durata dell'accesso va scritta in giorni, da 1 a 3650. Lascia vuoto per un accesso senza scadenza.")
    d.execute("update corsi set titolo=?, descrizione=?, accesso=?, certificato=?, in_ordine=?, soglia=?, stato=?, aggiornato=?, "
              "istruttore_nome=?, istruttore_titolo=?, istruttore_bio=?, difficolta=?, argomento=?, lingua=?, commenti=?, accesso_giorni=? where id=?",
              (n["titolo"], n["descrizione"], n["accesso"], n["certificato"], n["in_ordine"], n["soglia"], n["stato"], ora(),
               n["istruttore_nome"], n["istruttore_titolo"], n["istruttore_bio"], n["difficolta"], n["argomento"], n["lingua"],
               n["commenti"], n["accesso_giorni"], c["id"]))
    d.commit()
    if "livelli" in j:  # «Riservato ai livelli»: lista vuota = lo vede chiunque abbia la sezione Corsi
        prima = sorted(nucleo.livelli_di("corso", c["id"]))
        nucleo.metti_livelli("corso", c["id"], j["livelli"] if isinstance(j["livelli"], list) else [])
        if sorted(nucleo.livelli_di("corso", c["id"])) != prima:
            registro("corso: cambiati i livelli che lo vedono", n["titolo"])
    if n["stato"] != c["stato"]:
        registro("corso pubblicato" if n["stato"] == "pubblicato" else "corso riportato in bozza", n["titolo"])
    return jsonify(ok=True, id=c["id"])


@bp.route("/api/corsi/<int:corso_id>", methods=["DELETE"])
@solo_team
def corso_elimina(corso_id):
    c = una("select * from corsi where id=?", (corso_id,))
    if not c:
        return errore("Corso non trovato.", 404)
    da_buttare = [c["cover"], c["istruttore_foto"]] + [l["video_rif"] for l in righe("select video_rif from corsi_lezioni where corso_id=? and video_tipo='file'", (corso_id,))]
    da_buttare += [a["file"] for a in righe("select a.file from corsi_allegati a join corsi_lezioni l on l.id=a.lezione_id where l.corso_id=?", (corso_id,))]
    nucleo.metti_livelli("corso", corso_id, [])
    db().execute("delete from corsi where id=?", (corso_id,))
    db().commit()
    for f in da_buttare:
        _butta(f)
    registro("eliminato corso", c["titolo"])
    return jsonify(ok=True)


@bp.route("/api/corsi/<int:corso_id>/cover", methods=["POST", "DELETE"])
@solo_team
def corso_cover(corso_id):
    c = una("select * from corsi where id=?", (corso_id,))
    if not c:
        return errore("Corso non trovato.", 404)
    nuova = None
    if request.method == "POST":
        r, msg = _ricevi("file", MAX_COVER, "Immagine")
        if not r:
            return errore(msg)
        try:  # si riscrive l'immagine in JPEG: così si è certi che sia un'immagine e spariscono i dati nascosti della foto
            from PIL import Image, ImageOps
            im = Image.open(r[0].stream)
            if im.format not in ("JPEG", "PNG", "WEBP"):
                raise ValueError
            im = ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail((1280, 1280))
            os.makedirs(CARTELLA, exist_ok=True)
            nuova = secrets.token_hex(16) + ".jpg"
            im.save(_percorso(nuova), "JPEG", quality=85)
        except Exception:
            return errore("La copertina deve essere un'immagine JPG, PNG o WebP.")
    db().execute("update corsi set cover=?, aggiornato=? where id=?", (nuova, ora(), corso_id))
    db().commit()
    _butta(c["cover"])
    return jsonify(ok=True, cover=bool(nuova))


# ---------------------------------------------------------------- gestione (team): moduli e lezioni

def _riordina(tabella, ids):
    for n, i in enumerate(ids):
        db().execute(f"update {tabella} set ordine=? where id=?", (n, i))  # tabella: nome fisso scritto qui sotto, mai dall'utente


@bp.route("/api/corsi/<int:corso_id>/moduli", methods=["POST"])
@solo_team
def modulo_salva(corso_id):
    j = _j()
    titolo = testo(j, "titolo", 120)
    if not una("select 1 from corsi where id=?", (corso_id,)):
        return errore("Corso non trovato.", 404)
    if j.get("id") and "stato" in j:  # bozza o pubblicato: un modulo in bozza nasconde ai soci tutte le sue lezioni
        if j["stato"] not in ("bozza", "pubblicato"):
            return errore("Lo stato può essere «bozza» o «pubblicato».")
        if not db().execute("update corsi_moduli set stato=? where id=? and corso_id=?", (j["stato"], j["id"], corso_id)).rowcount:
            return errore("Modulo non trovato.", 404)
        if titolo:
            db().execute("update corsi_moduli set titolo=? where id=? and corso_id=?", (titolo, j["id"], corso_id))
        db().execute("update corsi set aggiornato=? where id=?", (ora(), corso_id))
        db().commit()
        return jsonify(ok=True, id=j["id"], stato=j["stato"])
    if not titolo:
        return errore("Scrivi il titolo del modulo.")
    if j.get("id"):
        db().execute("update corsi_moduli set titolo=? where id=? and corso_id=?", (titolo, j["id"], corso_id))
        mid = j["id"]
    else:
        n = una("select coalesce(max(ordine),-1)+1 n from corsi_moduli where corso_id=?", (corso_id,))["n"]
        mid = db().execute("insert into corsi_moduli(corso_id, titolo, ordine) values(?,?,?)", (corso_id, titolo, n)).lastrowid
    db().commit()
    return jsonify(ok=True, id=mid)


@bp.route("/api/corsi/moduli/<int:modulo_id>", methods=["DELETE"])
@solo_team
def modulo_elimina(modulo_id):
    if una("select 1 from corsi_lezioni where modulo_id=?", (modulo_id,)):
        return errore("Questo modulo ha ancora delle lezioni: spostale o eliminale prima.")
    db().execute("delete from corsi_moduli where id=?", (modulo_id,))
    db().commit()
    return jsonify(ok=True)


@bp.route("/api/corsi/moduli/<int:modulo_id>/sposta", methods=["POST"])
@solo_team
def modulo_sposta(modulo_id):
    m = una("select * from corsi_moduli where id=?", (modulo_id,))
    if not m:
        return errore("Modulo non trovato.", 404)
    ids = [x["id"] for x in righe("select id from corsi_moduli where corso_id=? order by ordine, id", (m["corso_id"],))]
    n, k = ids.index(modulo_id), ids.index(modulo_id) + (-1 if _j().get("verso") == -1 else 1)
    if 0 <= k < len(ids):
        ids[n], ids[k] = ids[k], ids[n]
        _riordina("corsi_moduli", ids)
        db().commit()
    return jsonify(ok=True)


@bp.route("/api/corsi/moduli/<int:modulo_id>/lezioni", methods=["POST"])
@solo_team
def lezione_crea(modulo_id):
    m = una("select * from corsi_moduli where id=?", (modulo_id,))
    titolo = testo(_j(), "titolo", 160)
    if not m:
        return errore("Modulo non trovato.", 404)
    if not titolo:
        return errore("Scrivi il titolo della lezione.")
    n = una("select coalesce(max(ordine),-1)+1 n from corsi_lezioni where modulo_id=?", (modulo_id,))["n"]
    lid = db().execute("insert into corsi_lezioni(corso_id, modulo_id, titolo, ordine) values(?,?,?,?)", (m["corso_id"], modulo_id, titolo, n)).lastrowid
    db().execute("update corsi set aggiornato=? where id=?", (ora(), m["corso_id"]))
    db().commit()
    return jsonify(ok=True, id=lid)


@bp.route("/api/corsi/lezioni/<int:lezione_id>", methods=["POST"])
@solo_team
def lezione_salva(lezione_id):
    l = una("select * from corsi_lezioni where id=?", (lezione_id,))
    if not l:
        return errore("Lezione non trovata.", 404)
    j, n, da_buttare = _j(), dict(l), None
    if "titolo" in j:
        n["titolo"] = testo(j, "titolo", 160)
        if not n["titolo"]:
            return errore("La lezione deve avere un titolo.")
    if "testo" in j:
        n["testo"] = "\n".join(x.strip() for x in testo(j, "testo", 30000).split("\n")).strip()
    if "durata" in j:
        n["durata"] = _intero(j["durata"] or 0, 0, 1000, l["durata"])
    if "anteprima" in j:
        n["anteprima"] = 1 if j["anteprima"] in (True, 1, "1") else 0
    if "stato" in j:
        if j["stato"] not in ("bozza", "pubblicato"):
            return errore("Lo stato può essere «bozza» o «pubblicato».")
        n["stato"] = j["stato"]
    if "video_url" in j:
        u = testo(j, "video_url", 300)
        if u and u != (l["video_url"] or ""):
            v = _video_da_link(u)
            if not v:
                return errore("Il link del video non è stato riconosciuto: incolla l'indirizzo di un video di YouTube o di Vimeo.")
            if l["video_tipo"] == "file":
                da_buttare = l["video_rif"]
            n.update(video_tipo=v[0], video_rif=v[1], video_url=u, video_nome=None)
        elif not u and l["video_tipo"] in ("youtube", "vimeo"):
            n.update(video_tipo="", video_rif=None, video_url=None)
    db().execute("update corsi_lezioni set titolo=?, testo=?, durata=?, anteprima=?, video_tipo=?, video_rif=?, video_url=?, video_nome=?, stato=? where id=?",
                 (n["titolo"], n["testo"], n["durata"], n["anteprima"], n["video_tipo"], n["video_rif"], n["video_url"], n["video_nome"], n["stato"], lezione_id))
    db().execute("update corsi set aggiornato=? where id=?", (ora(), l["corso_id"]))
    db().commit()
    _butta(da_buttare)
    return jsonify(ok=True)


@bp.route("/api/corsi/lezioni/<int:lezione_id>", methods=["DELETE"])
@solo_team
def lezione_elimina(lezione_id):
    l = una("select * from corsi_lezioni where id=?", (lezione_id,))
    if not l:
        return errore("Lezione non trovata.", 404)
    da_buttare = [a["file"] for a in righe("select file from corsi_allegati where lezione_id=?", (lezione_id,))]
    if l["video_tipo"] == "file":
        da_buttare.append(l["video_rif"])
    db().execute("delete from corsi_lezioni where id=?", (lezione_id,))
    db().commit()
    for f in da_buttare:
        _butta(f)
    return jsonify(ok=True)


@bp.route("/api/corsi/lezioni/<int:lezione_id>/sposta", methods=["POST"])
@solo_team
def lezione_sposta(lezione_id):
    """Su o giù di un posto; arrivata in cima o in fondo al modulo, passa al modulo vicino."""
    l = una("select * from corsi_lezioni where id=?", (lezione_id,))
    if not l:
        return errore("Lezione non trovata.", 404)
    su = _j().get("verso") == -1
    ids = [x["id"] for x in righe("select id from corsi_lezioni where modulo_id=? order by ordine, id", (l["modulo_id"],))]
    n = ids.index(lezione_id)
    k = n + (-1 if su else 1)
    if 0 <= k < len(ids):
        ids[n], ids[k] = ids[k], ids[n]
        _riordina("corsi_lezioni", ids)
    else:
        mm = [x["id"] for x in righe("select id from corsi_moduli where corso_id=? order by ordine, id", (l["corso_id"],))]
        p = mm.index(l["modulo_id"]) + (-1 if su else 1)
        if 0 <= p < len(mm):
            altri = [x["id"] for x in righe("select id from corsi_lezioni where modulo_id=? order by ordine, id", (mm[p],))]
            db().execute("update corsi_lezioni set modulo_id=? where id=?", (mm[p], lezione_id))
            _riordina("corsi_lezioni", altri + [lezione_id] if su else [lezione_id] + altri)
            ids.remove(lezione_id)
            _riordina("corsi_lezioni", ids)
    db().commit()
    return jsonify(ok=True)


@bp.route("/api/corsi/lezioni/<int:lezione_id>/video", methods=["POST", "DELETE"])
@solo_team
def lezione_video(lezione_id):
    l = una("select * from corsi_lezioni where id=?", (lezione_id,))
    if not l:
        return errore("Lezione non trovata.", 404)
    nuovo, nome = None, None
    if request.method == "POST":
        r, msg = _ricevi("file", MAX_VIDEO, "File")
        if not r:
            return errore(msg)
        f, est, _peso, inizio = r
        if est not in MEDIA or not _tipo_media(est, inizio):
            return errore("Si possono caricare solo video MP4 o WebM e audio MP3. Per gli altri formati usa un link di YouTube o di Vimeo.")
        nuovo, nome = _scrivi(f, est), testo({"n": os.path.basename(f.filename)}, "n", 120)
    db().execute("update corsi_lezioni set video_tipo=?, video_rif=?, video_url=null, video_nome=? where id=?",
                 ("file" if nuovo else "", nuovo, nome, lezione_id))
    db().commit()
    if l["video_tipo"] == "file":
        _butta(l["video_rif"])
    return jsonify(ok=True)


@bp.route("/api/corsi/lezioni/<int:lezione_id>/allegati", methods=["POST"])
@solo_team
def allegato_carica(lezione_id):
    if not una("select 1 from corsi_lezioni where id=?", (lezione_id,)):
        return errore("Lezione non trovata.", 404)
    r, msg = _ricevi("file", MAX_PDF, "PDF")
    if not r:
        return errore(msg)
    f, est, peso, inizio = r
    if est != ".pdf" or not inizio.startswith(b"%PDF-"):
        return errore("Gli allegati devono essere file PDF.")
    nome = testo({"n": os.path.basename(f.filename)}, "n", 120) or "allegato.pdf"
    aid = db().execute("insert into corsi_allegati(lezione_id, tipo, nome, file, peso, creato) values(?,?,?,?,?,?)",
                       (lezione_id, "pdf", nome, _scrivi(f, ".pdf"), peso, ora())).lastrowid
    db().commit()
    return jsonify(ok=True, id=aid)


@bp.route("/api/corsi/allegati/<int:allegato_id>", methods=["DELETE"])
@solo_team
def allegato_elimina(allegato_id):
    a = una("select * from corsi_allegati where id=?", (allegato_id,))
    if a:
        db().execute("delete from corsi_allegati where id=?", (allegato_id,))
        db().commit()
        _butta(a["file"])
    return jsonify(ok=True)


@bp.route("/api/corsi/lezioni/<int:lezione_id>/audio", methods=["POST"])
@solo_team
def lezione_audio(lezione_id):
    """Fa leggere il testo della lezione alla voce collegata nelle Integrazioni e allega l'mp3."""
    l = una("select * from corsi_lezioni where id=?", (lezione_id,))
    if not l:
        return errore("Lezione non trovata.", 404)
    voce = _voce()
    if not voce:
        return errore("La generazione dell'audio non è disponibile: va prima collegata una voce nelle Integrazioni.")
    piano = re.sub(r"\*\*(.+?)\*\*", r"\1", re.sub(r"(?m)^- ", "", l["testo"] or "")).strip()
    if len(piano) < 20:
        return errore("Scrivi e salva prima il testo della lezione: è quello che viene letto.")
    try:
        sorgente = voce(l["titolo"] + ".\n\n" + piano)
    except Exception as e:
        return errore(f"L'audio non è stato generato: {str(e)[:200] or 'errore del servizio della voce'}. Riprova più tardi.", 502)
    if not sorgente or not os.path.isfile(str(sorgente)) or not 0 < os.path.getsize(str(sorgente)) <= MAX_VIDEO:
        try:  # se le Integrazioni sanno dire perché non è riuscita, lo si riporta
            motivo = str(importlib.import_module("moduli.integrazioni").voce_errore() or "")[:300]
        except Exception:
            motivo = ""
        return errore("L'audio non è stato generato: " + (motivo or "controlla nelle Integrazioni che la voce sia collegata e abbia credito."), 502)
    os.makedirs(CARTELLA, exist_ok=True)
    nome = secrets.token_hex(16) + ".mp3"
    shutil.copyfile(str(sorgente), _percorso(nome))
    aid = db().execute("insert into corsi_allegati(lezione_id, tipo, nome, file, peso, creato) values(?,?,?,?,?,?)",
                       (lezione_id, "audio", "Audio della lezione", nome, os.path.getsize(_percorso(nome)), ora())).lastrowid
    db().commit()
    registro("generato audio di una lezione", l["titolo"])
    return jsonify(ok=True, id=aid)


# ---------------------------------------------------------------- andamento e iscrizioni (team)

def _andamento(corso_id):
    lez = _lezioni(corso_id, True)  # l'avanzamento si misura sulle lezioni pubblicate
    isc = righe(
        "select i.contatto_id, i.quando, i.origine, i.completato, i.codice, i.inizio, i.giorni, i.revocato, trim(c.nome || ' ' || c.cognome) nome, c.email, "
        "(select u.id from utenti u where u.contatto_id=c.id and u.attivo=1 limit 1) utente, "
        "(select count(*) from corsi_progressi p join corsi_lezioni l on l.id=p.lezione_id join corsi_moduli m on m.id=l.modulo_id "
        f" where l.corso_id=i.corso_id and {PUBBLICATA} and p.contatto_id=i.contatto_id and p.completata is not null) fatte, "
        "(select max(coalesce(p.completata, p.aperta)) from corsi_progressi p join corsi_lezioni l on l.id=p.lezione_id "
        " where l.corso_id=i.corso_id and p.contatto_id=i.contatto_id) ultima "
        "from corsi_iscrizioni i join contatti c on c.id=i.contatto_id where i.corso_id=? order by i.quando desc, i.id desc", (corso_id,))
    chi = {i["contatto_id"] for i in isc}
    migliori = {}
    for t in righe("select t.contatto_id, t.quiz_id, max(t.punteggio) m from corsi_tentativi t join corsi_quiz q on q.id=t.quiz_id "
                   "where q.corso_id=? group by t.contatto_id, t.quiz_id", (corso_id,)):
        if t["contatto_id"] in chi:
            migliori.setdefault(t["contatto_id"], []).append(t["m"])
    for i in isc:
        v = migliori.get(i["contatto_id"])
        i["quiz"] = round(sum(v) / len(v)) if v else None
        i["nome"] = i["nome"] or i["email"] or "Senza nome"
        i["accesso"] = _accesso(i)
        i["percento"] = 100 if i["completato"] else (round(100 * min(i["fatte"], len(lez)) / len(lez)) if lez else 0)
    conti = {r["lezione_id"]: r for r in righe(
        "select p.lezione_id, count(p.aperta) aperte, count(p.completata) completate from corsi_progressi p "
        "join corsi_lezioni l on l.id=p.lezione_id join corsi_iscrizioni i on i.corso_id=l.corso_id and i.contatto_id=p.contatto_id "
        "where l.corso_id=? group by p.lezione_id", (corso_id,))}
    passi = [dict(id=l["id"], titolo=l["titolo"], aperte=(conti.get(l["id"]) or {}).get("aperte", 0),
                  completate=(conti.get(l["id"]) or {}).get("completate", 0)) for l in lez]
    tutti = [x for v in migliori.values() for x in v]
    finiti = len([i for i in isc if i["completato"]])
    return dict(iscritti=len(isc), completati=finiti, tasso=round(100 * finiti / len(isc)) if isc else None,
                media_quiz=round(sum(tutti) / len(tutti)) if tutti else None, lezioni=passi, persone=isc, totale=len(lez),
                attivi=len([i for i in isc if not i["completato"] and i["fatte"]]))


@bp.route("/api/corsi/<int:corso_id>/andamento")
@solo_team
def andamento(corso_id):
    c = una("select * from corsi where id=?", (corso_id,))
    if not c:
        return errore("Corso non trovato.", 404)
    return jsonify(corso=_pubblico(c), **_andamento(corso_id))


@bp.route("/api/corsi/<int:corso_id>/andamento.csv")
@solo_team
def andamento_csv(corso_id):
    c = una("select * from corsi where id=?", (corso_id,))
    if not c:
        return errore("Corso non trovato.", 404)
    a = _andamento(corso_id)
    sicuro = lambda v: ("'" + v) if isinstance(v, str) and v and v[0] in "=+-@\t" else v  # niente formule nel foglio di calcolo
    b = io.StringIO()
    w = csv.writer(b, delimiter=";")
    w.writerow(["Nome", "Mail", "Iscritto il", "Lezioni completate", "Lezioni del corso", "Avanzamento %", "Media dei quiz %",
                "Ultima attività", "Completato il", "Codice del certificato", "Ha un profilo"])
    for p in a["persone"]:
        w.writerow([sicuro(x) for x in (p["nome"], p["email"] or "", (p["quando"] or "")[:10], p["fatte"], a["totale"], p["percento"],
                                         "" if p["quiz"] is None else p["quiz"], (p["ultima"] or "")[:10], (p["completato"] or "")[:10],
                                         p["codice"] or "", "sì" if p["utente"] else "no")])
    registro("esportato andamento corso", c["titolo"])
    return Response("﻿" + b.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="corso-{corso_id}-andamento.csv"'})


@bp.route("/api/corsi/<int:corso_id>/persone")
@solo_team
def persone(corso_id):
    """Cerca tra i contatti chi non è ancora iscritto a questo corso. Senza testo: i soci registrati più recenti."""
    q = testo(request.args, "q", 60)
    par = [corso_id]
    dove = ""
    if q:
        for parola in q.split()[:4]:
            dove += " and (c.nome || ' ' || c.cognome || ' ' || ifnull(c.email,'') || ' ' || ifnull(c.matricola,'')) like ? escape '\\'"
            par.append("%" + parola.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%")
    else:
        dove = " and exists(select 1 from utenti u where u.contatto_id=c.id and u.attivo=1)"
    return jsonify(persone=righe(
        "select c.id, trim(c.nome || ' ' || c.cognome) nome, c.email, c.uo, "
        "exists(select 1 from utenti u where u.contatto_id=c.id and u.attivo=1) profilo from contatti c "
        "where c.id not in (select contatto_id from corsi_iscrizioni where corso_id=?)" + dove + " order by c.aggiornato desc, c.id desc limit 20", par))


@bp.route("/api/corsi/<int:corso_id>/iscrizioni", methods=["POST"])
@solo_team
def iscrizione_aggiungi(corso_id):
    """Il team concede il corso a una persona. Facoltativi: «inizio» (AAAA-MM-GG) e «giorni» di durata dell'accesso.
    Se la persona era già iscritta ma con l'accesso revocato, glielo riapre."""
    j = _j()
    cid = _intero(j.get("contatto_id"), 1, 10 ** 12, 0)
    if not una("select 1 from corsi where id=?", (corso_id,)) or not una("select 1 from contatti where id=?", (cid,)):
        return errore("Corso o persona non trovati.", 404)
    inizio, giorni, msg = _tempi(j)
    if msg:
        return errore(msg)
    nuova = _iscrivi(corso_id, cid, "team", inizio, giorni)
    riaperta = False
    if not nuova:
        riaperta = bool(db().execute("update corsi_iscrizioni set revocato=null where corso_id=? and contatto_id=? and revocato is not null",
                                     (corso_id, cid)).rowcount)
        db().commit()
        if riaperta:
            registro("riaperto l'accesso a un corso", f"corso {corso_id}, contatto {cid}")
    return jsonify(ok=True, nuova=nuova, riaperta=riaperta, accesso=_accesso(_iscrizione(corso_id, cid)))


def _tempi(j):
    """Legge «inizio» e «giorni» da una richiesta. -> (inizio o None, giorni o None, messaggio d'errore o None)"""
    inizio, giorni = None, None
    if j.get("inizio") not in (None, ""):
        try:
            inizio = date.fromisoformat(str(j["inizio"])[:10]).isoformat()
        except ValueError:
            return None, None, "La data d'inizio non è valida: scrivila come giorno, mese e anno."
    if j.get("giorni") not in (None, "", 0, "0"):
        giorni = _esatto(j["giorni"], 1, 3650)
        if not giorni:
            return None, None, "La durata dell'accesso va scritta in giorni, da 1 a 3650. Lascia vuoto per un accesso senza scadenza."
    return inizio, giorni, None


@bp.route("/api/corsi/<int:corso_id>/iscrizioni/<int:contatto_id>/accesso", methods=["POST"])
@solo_team
def iscrizione_accesso(corso_id, contatto_id):
    """Cambia l'accesso di un iscritto: data d'inizio e durata («inizio», «giorni»: vuoti = nessun limite),
    «prolunga» di N giorni a partire dalla scadenza (o da oggi, se è già scaduto), «revocato» vero/falso.
    Revocare non cancella niente: progressi, quiz e certificato restano, ma il corso non si apre."""
    i = _iscrizione(corso_id, contatto_id)
    if not i:
        return errore("Questa persona non è iscritta al corso: prima va iscritta.", 404)
    j, fatto = _j(), []
    nuovo = dict(inizio=i["inizio"], giorni=i["giorni"], revocato=i["revocato"])
    if "inizio" in j or "giorni" in j:
        inizio, giorni, msg = _tempi(j)
        if msg:
            return errore(msg)
        if "inizio" in j:
            nuovo["inizio"] = inizio
        if "giorni" in j:
            nuovo["giorni"] = giorni
        fatto.append("cambiati inizio e durata")
    if j.get("prolunga") not in (None, "", 0, "0"):
        n = _esatto(j["prolunga"], 1, 3650)
        if not n:
            return errore("Di quanti giorni prolungare? Scrivi un numero da 1 a 3650.")
        a = _accesso({**i, **nuovo})
        if not a["fino"]:
            return errore("Questo accesso non ha una scadenza, quindi non c'è niente da prolungare. Per metterne una scrivi la durata in giorni.")
        fino = date.fromisoformat(max(a["fino"], (date.today() - timedelta(days=1)).isoformat())) + timedelta(days=n)
        nuovo["giorni"] = (fino - date.fromisoformat(a["inizio"])).days + 1
        fatto.append(f"prolungato di {n} giorni")
    if "revocato" in j:
        nuovo["revocato"] = (i["revocato"] or ora()) if j["revocato"] in (True, 1, "1") else None
        if bool(nuovo["revocato"]) != bool(i["revocato"]):
            fatto.append("revocato" if nuovo["revocato"] else "riaperto")
    if not fatto:
        return errore("Niente da cambiare: indica la data d'inizio, la durata, i giorni di proroga oppure la revoca.")
    db().execute("update corsi_iscrizioni set inizio=?, giorni=?, revocato=? where id=?", (nuovo["inizio"], nuovo["giorni"], nuovo["revocato"], i["id"]))
    db().commit()
    registro("accesso a un corso: " + ", ".join(fatto), f"corso {corso_id}, contatto {contatto_id}")
    return jsonify(ok=True, accesso=_accesso(_iscrizione(corso_id, contatto_id)))


@bp.route("/api/corsi/<int:corso_id>/iscrizioni/<int:contatto_id>", methods=["DELETE"])
@solo_team
def iscrizione_togli(corso_id, contatto_id):
    """Toglie l'iscrizione e, con lei, i progressi, i tentativi dei quiz e la validità del certificato."""
    d = db()
    d.execute("delete from corsi_progressi where contatto_id=? and lezione_id in (select id from corsi_lezioni where corso_id=?)", (contatto_id, corso_id))
    d.execute("delete from corsi_tentativi where contatto_id=? and quiz_id in (select id from corsi_quiz where corso_id=?)", (contatto_id, corso_id))
    n = d.execute("delete from corsi_iscrizioni where corso_id=? and contatto_id=?", (corso_id, contatto_id)).rowcount
    d.commit()
    if n:
        registro("tolta iscrizione a un corso", f"corso {corso_id}, contatto {contatto_id}")
    return jsonify(ok=True)


# ---------------------------------------------------------------- scheda del corso: foto dell'istruttore, duplica

@bp.route("/api/corsi/<int:corso_id>/istruttore/foto", methods=["POST", "DELETE"])
@solo_team
def istruttore_foto(corso_id):
    c = una("select * from corsi where id=?", (corso_id,))
    if not c:
        return errore("Corso non trovato.", 404)
    nuova = None
    if request.method == "POST":
        r, msg = _ricevi("file", MAX_COVER, "Immagine")
        if not r:
            return errore(msg)
        try:  # riscritta in JPEG quadrata: è di certo un'immagine e non porta con sé i dati nascosti della foto
            from PIL import Image, ImageOps
            im = Image.open(r[0].stream)
            if im.format not in ("JPEG", "PNG", "WEBP"):
                raise ValueError
            im = ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"), (400, 400))
            os.makedirs(CARTELLA, exist_ok=True)
            nuova = secrets.token_hex(16) + ".jpg"
            im.save(_percorso(nuova), "JPEG", quality=85)
        except Exception:
            return errore("La foto deve essere un'immagine JPG, PNG o WebP.")
    db().execute("update corsi set istruttore_foto=?, aggiornato=? where id=?", (nuova, ora(), corso_id))
    db().commit()
    _butta(c["istruttore_foto"])
    return jsonify(ok=True, foto=bool(nuova))


@bp.route("/api/corsi/file/istruttore/<int:corso_id>")
@accesso
def file_istruttore(corso_id):
    c = _corso(corso_id)
    if not c or not c["istruttore_foto"]:
        return errore("Nessuna foto.", 404)
    return _manda(c["istruttore_foto"], "image/jpeg")


def _copia(nome):
    """Copia un file del corso sotto un nome nuovo: così ogni corso ha i suoi file e cancellarne uno non tocca l'altro.
    -> il nome nuovo, oppure None se l'originale non c'è più."""
    if not nome or not os.path.isfile(_percorso(nome)):
        return None
    nuovo = secrets.token_hex(16) + os.path.splitext(nome)[1]
    shutil.copyfile(_percorso(nome), _percorso(nuovo))
    return nuovo


@bp.route("/api/corsi/<int:corso_id>/duplica", methods=["POST"])
@solo_team
def corso_duplica(corso_id):
    """Copia il corso: impostazioni, scheda, moduli, lezioni, video e allegati (copiati), quiz, livelli. La copia nasce in bozza.
    Non si copiano le iscrizioni, i progressi, i commenti e le sessioni dal vivo, che sono di quel corso."""
    c = una("select * from corsi where id=?", (corso_id,))
    if not c:
        return errore("Corso non trovato.", 404)
    d, copiati, mappa = db(), [], {}

    def copia(nome):
        n = _copia(nome)
        if n:
            copiati.append(n)
        return n

    titolo = c["titolo"][:112] + " (copia)"
    try:
        nid = d.execute(
            "insert into corsi(titolo, descrizione, cover, stato, accesso, certificato, soglia, in_ordine, creato, aggiornato, istruttore_nome, "
            "istruttore_titolo, istruttore_bio, istruttore_foto, difficolta, argomento, lingua, commenti, accesso_giorni) "
            "values(?,?,?,'bozza',?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (titolo, c["descrizione"], copia(c["cover"]), c["accesso"], c["certificato"], c["soglia"], c["in_ordine"], ora(), ora(),
             c["istruttore_nome"], c["istruttore_titolo"], c["istruttore_bio"], copia(c["istruttore_foto"]), c["difficolta"], c["argomento"],
             c["lingua"], c["commenti"], c["accesso_giorni"])).lastrowid
        for m in righe("select * from corsi_moduli where corso_id=? order by ordine, id", (corso_id,)):
            mid = d.execute("insert into corsi_moduli(corso_id, titolo, ordine, stato) values(?,?,?,?)", (nid, m["titolo"], m["ordine"], m["stato"])).lastrowid
            for l in righe("select * from corsi_lezioni where modulo_id=? order by ordine, id", (m["id"],)):
                tipo, rif, nome = l["video_tipo"], l["video_rif"], l["video_nome"]
                if tipo == "file":
                    rif = copia(rif)
                    if not rif:
                        tipo, nome = "", None
                lid = d.execute("insert into corsi_lezioni(corso_id, modulo_id, titolo, testo, video_tipo, video_rif, video_url, video_nome, durata, "
                                "anteprima, ordine, stato) values(?,?,?,?,?,?,?,?,?,?,?,?)",
                                (nid, mid, l["titolo"], l["testo"], tipo, rif, l["video_url"], nome, l["durata"], l["anteprima"], l["ordine"], l["stato"])).lastrowid
                mappa[l["id"]] = lid
                for a in righe("select * from corsi_allegati where lezione_id=? order by id", (l["id"],)):
                    f = copia(a["file"])
                    if f:
                        d.execute("insert into corsi_allegati(lezione_id, tipo, nome, file, peso, creato) values(?,?,?,?,?,?)",
                                  (lid, a["tipo"], a["nome"], f, a["peso"], ora()))
        for z in righe("select * from corsi_quiz where corso_id=? order by id", (corso_id,)):
            qid = d.execute("insert into corsi_quiz(corso_id, lezione_id, titolo, soglia, obbligatorio) values(?,?,?,?,?)",
                            (nid, mappa.get(z["lezione_id"]), z["titolo"], z["soglia"], z["obbligatorio"])).lastrowid
            for dom in righe("select * from corsi_domande where quiz_id=? order by ordine, id", (z["id"],)):
                did = d.execute("insert into corsi_domande(quiz_id, testo, tipo, spiegazione, ordine) values(?,?,?,?,?)",
                                (qid, dom["testo"], dom["tipo"], dom["spiegazione"], dom["ordine"])).lastrowid
                d.executemany("insert into corsi_risposte(domanda_id, testo, giusta, ordine) values(?,?,?,?)",
                              [(did, r["testo"], r["giusta"], r["ordine"]) for r in righe("select * from corsi_risposte where domanda_id=? order by ordine, id", (dom["id"],))])
        d.commit()
    except Exception:  # a metà non si lascia niente: né righe né file
        d.rollback()
        for f in copiati:
            _butta(f)
        return errore("La copia non è riuscita (forse manca spazio per i file). Il corso di partenza non è stato toccato: riprova.", 500)
    nucleo.metti_livelli("corso", nid, nucleo.livelli_di("corso", corso_id))
    registro("duplicato corso", f"{c['titolo']} → {titolo}")
    return jsonify(ok=True, id=nid, titolo=titolo)


# ---------------------------------------------------------------- sessioni dal vivo

def _https(u):
    """Un indirizzo https scritto bene, oppure None. Niente http, niente javascript:, niente credenziali nel link."""
    u = str(u or "").strip()
    if not u or len(u) > 500 or re.search(r"[\s<>\"'\\]", u):
        return None
    try:
        p = urlparse(u)
        if p.scheme != "https" or not p.hostname or "." not in p.hostname or p.username or p.password or p.port not in (None, 443):
            return None
    except ValueError:
        return None
    return u


def _dirette(corso_id):
    """Prima quelle in programma (la più vicina in cima), poi le concluse (la più recente in cima)."""
    rr = righe("select id, corso_id, titolo, descrizione, quando, durata, link, stato, registrazione from corsi_dirette where corso_id=? order by quando, id", (corso_id,))
    return [r for r in rr if r["stato"] == "programma"] + [r for r in reversed(rr) if r["stato"] != "programma"]


@bp.route("/api/corsi/<int:corso_id>/dirette")
@accesso
def dirette(corso_id):
    c = _corso(corso_id)
    if not c:
        return errore("Questo corso non c'è, oppure non è ancora aperto.", 404)
    if not g.team:
        i = _iscrizione(corso_id, _chi())
        if not i:
            return errore("Le sessioni dal vivo sono riservate a chi è iscritto al corso.", 403)
        if _blocco(i):
            return errore(_blocco(i), 403)
    return jsonify(corso=dict(id=c["id"], titolo=c["titolo"]), dirette=_dirette(corso_id), team=g.team)


@bp.route("/api/corsi/<int:corso_id>/dirette", methods=["POST"])
@solo_team
def diretta_salva(corso_id):
    """Crea una sessione dal vivo (senza id) o la cambia (con id: solo i campi presenti)."""
    if not una("select 1 from corsi where id=?", (corso_id,)):
        return errore("Corso non trovato.", 404)
    j = _j()
    v = una("select * from corsi_dirette where id=? and corso_id=?", (j.get("id"), corso_id)) if j.get("id") else None
    if j.get("id") and not v:
        return errore("Sessione non trovata.", 404)
    n = dict(v) if v else dict(titolo="", descrizione="", quando="", durata=60, link="", stato="programma", registrazione=None)
    if "titolo" in j or not v:
        n["titolo"] = testo(j, "titolo", 160)
        if len(n["titolo"]) < 3:
            return errore("Dai un titolo alla sessione (almeno 3 caratteri).")
    if "descrizione" in j:
        n["descrizione"] = testo(j, "descrizione", 1000)
    if "quando" in j or not v:
        try:
            n["quando"] = datetime.fromisoformat(str(j.get("quando") or "")).isoformat(timespec="minutes")[:16]
        except ValueError:
            return errore("Scegli il giorno e l'ora della sessione.")
    if "durata" in j:
        n["durata"] = _esatto(j["durata"], 5, 1440)
        if not n["durata"]:
            return errore("La durata va scritta in minuti, da 5 a 1440.")
    if "link" in j or not v:
        n["link"] = _https(j.get("link"))
        if not n["link"]:
            return errore("Il link per partecipare deve essere un indirizzo completo che comincia con https:// (per esempio quello di Meet, Zoom o Teams).")
    if "stato" in j:
        if j["stato"] not in ("programma", "conclusa"):
            return errore("Lo stato può essere «in programma» o «conclusa».")
        n["stato"] = j["stato"]
    if "registrazione" in j:
        n["registrazione"] = None
        if str(j["registrazione"] or "").strip():
            n["registrazione"] = _https(j["registrazione"])
            if not n["registrazione"]:
                return errore("Il link alla registrazione deve essere un indirizzo completo che comincia con https://.")
    if n["registrazione"] and n["stato"] != "conclusa":
        return errore("La registrazione si aggiunge quando la sessione è conclusa: segna prima la sessione come conclusa.")
    d = db()
    if v:
        d.execute("update corsi_dirette set titolo=?, descrizione=?, quando=?, durata=?, link=?, stato=?, registrazione=? where id=?",
                  (n["titolo"], n["descrizione"], n["quando"], n["durata"], n["link"], n["stato"], n["registrazione"], v["id"]))
        did = v["id"]
    else:
        did = d.execute("insert into corsi_dirette(corso_id, titolo, descrizione, quando, durata, link, stato, registrazione, creato) values(?,?,?,?,?,?,?,?,?)",
                        (corso_id, n["titolo"], n["descrizione"], n["quando"], n["durata"], n["link"], n["stato"], n["registrazione"], ora())).lastrowid
        registro("nuova sessione dal vivo di un corso", n["titolo"])
    d.commit()
    return jsonify(ok=True, id=did)


@bp.route("/api/corsi/dirette/<int:diretta_id>", methods=["DELETE"])
@solo_team
def diretta_elimina(diretta_id):
    db().execute("delete from corsi_dirette where id=?", (diretta_id,))
    db().commit()
    return jsonify(ok=True)


# ---------------------------------------------------------------- commenti alle lezioni

COMMENTI = {}


def _commenti(lezione_id):
    """I commenti di una lezione, a due piani: commento e risposte. Chi studia non vede quelli nascosti dal team."""
    rr = righe("select id, utente_id, autore, team, risposta_a, testo, quando, nascosto from corsi_commenti where lezione_id=? order by id", (lezione_id,))
    if not g.team:
        rr = [r for r in rr if not r["nascosto"]]
    fuori, per_id = [], {}
    for r in rr:
        x = dict(id=r["id"], autore=r["autore"], team=bool(r["team"]), testo=r["testo"], quando=r["quando"], mio=r["utente_id"] == g.utente["id"],
                 risposte=[], **({"nascosto": bool(r["nascosto"])} if g.team else {}))
        per_id[r["id"]] = x
        if r["risposta_a"] is None:
            fuori.append(x)
        elif r["risposta_a"] in per_id:  # la risposta a un commento nascosto resta nascosta con lui
            per_id[r["risposta_a"]]["risposte"].append(x)
    return list(reversed(fuori))


@bp.route("/api/corsi/lezioni/<int:lezione_id>/commenti", methods=["GET", "POST"])
@accesso
def commenti(lezione_id):
    r, msg, codice = _lezione(lezione_id)
    if not r:
        return errore(msg, codice)
    l, c, q, _s = r
    if not c["commenti"]:
        return errore("In questo corso i commenti alle lezioni non sono attivi.", 403)
    puo_scrivere = bool(g.team or q["iscrizione"])
    if request.method == "GET":
        return jsonify(commenti=_commenti(lezione_id), puo_scrivere=puo_scrivere, team=g.team)
    if not puo_scrivere:
        return errore("Per commentare bisogna essere iscritti al corso.", 403)
    j = _j()
    t = "\n".join(x.strip() for x in testo(j, "testo", 2000).split("\n")).strip()
    if len(t) < 2:
        return errore("Scrivi il commento prima di inviarlo.")
    padre = None
    if j.get("risposta_a"):
        padre = una("select id, risposta_a, nascosto from corsi_commenti where id=? and lezione_id=?", (j["risposta_a"], lezione_id))
        if not padre or (padre["nascosto"] and not g.team):
            return errore("Il commento a cui stai rispondendo non c'è più.", 404)
        padre = padre["risposta_a"] or padre["id"]  # due piani soli: la risposta a una risposta va sotto lo stesso commento
    if not g.team:
        if nucleo.troppi(COMMENTI, g.utente["id"], 10, 600):
            return errore("Hai scritto molti commenti in poco tempo: aspetta qualche minuto e riprova.", 429)
        COMMENTI.setdefault(g.utente["id"], []).append(datetime.now().timestamp())
    cid = db().execute("insert into corsi_commenti(corso_id, lezione_id, utente_id, contatto_id, autore, team, risposta_a, testo, quando) values(?,?,?,?,?,?,?,?,?)",
                       (c["id"], lezione_id, g.utente["id"], _chi(), g.utente["nome"], 1 if g.team else 0, padre, t, ora())).lastrowid
    db().commit()
    if not g.team:
        evento("lezione_commentata", _chi(), corso_id=c["id"], corso=c["titolo"], lezione_id=lezione_id, lezione=l["titolo"], commento_id=cid)
    return jsonify(ok=True, id=cid, commenti=_commenti(lezione_id))


@bp.route("/api/corsi/commenti/<int:commento_id>", methods=["POST", "DELETE"])
@accesso
def commento_modera(commento_id):
    """POST {nascosto}: il team nasconde o rimostra. DELETE: il team elimina qualunque commento, chi l'ha scritto elimina il suo."""
    k = una("select * from corsi_commenti where id=?", (commento_id,))
    if not k or not _corso(k["corso_id"]):
        return errore("Commento non trovato.", 404)
    if request.method == "POST":
        if not g.team:
            return errore("Questa parte è riservata al team.", 403)
        db().execute("update corsi_commenti set nascosto=? where id=?", (1 if _j().get("nascosto") in (True, 1, "1") else 0, commento_id))
        db().commit()
        return jsonify(ok=True)
    if not g.team and (k["utente_id"] != g.utente["id"] or k["nascosto"]):
        return errore("Puoi eliminare solo i commenti che hai scritto tu.", 403)
    db().execute("delete from corsi_commenti where id=?", (commento_id,))
    db().commit()
    if g.team:
        registro("eliminato un commento a una lezione", f"di {k['autore']}")
    return jsonify(ok=True)


@bp.route("/api/corsi/commenti/recenti")
@solo_team
def commenti_recenti():
    """Gli ultimi commenti di tutti i corsi (o di uno: ?corso=id). «da_rispondere»: commento di un socio senza risposte del team."""
    corso_id = request.args.get("corso", type=int)
    rr = righe("select k.id, k.corso_id, k.lezione_id, k.autore, k.team, k.risposta_a, k.testo, k.quando, k.nascosto, k.contatto_id, "
               "c.titolo corso, l.titolo lezione, "
               "exists(select 1 from corsi_commenti r where r.risposta_a=coalesce(k.risposta_a, k.id) and r.team=1 and r.id>k.id) risposto "
               "from corsi_commenti k join corsi c on c.id=k.corso_id join corsi_lezioni l on l.id=k.lezione_id "
               + ("where k.corso_id=? " if corso_id else "") + "order by k.id desc limit 100", (corso_id,) if corso_id else ())
    for r in rr:
        r.update(team=bool(r["team"]), nascosto=bool(r["nascosto"]), da_rispondere=not r["team"] and not r["risposto"] and not r["nascosto"])
        del r["risposto"]
    return jsonify(commenti=rr, da_rispondere=len([r for r in rr if r["da_rispondere"]]),
                   attivi=una("select count(*) n from corsi where commenti=1")["n"])


# ---------------------------------------------------------------- iscritti: elenco e dettaglio di una persona (team)

@bp.route("/api/corsi/iscritti")
@solo_team
def iscritti():
    """Tutte le persone iscritte ad almeno un corso, con quanti corsi seguono e l'ultima attività."""
    q, par, dove = testo(request.args, "q", 60), [], ""
    for parola in q.split()[:4]:
        dove += " and (c.nome || ' ' || c.cognome || ' ' || ifnull(c.email,'')) like ? escape '\\'"
        par.append("%" + parola.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%")
    rr = righe("select c.id contatto_id, trim(c.nome || ' ' || c.cognome) nome, c.email, count(i.id) corsi, count(i.completato) completati, "
               "max(i.quando) ultima_iscrizione, "
               "(select max(coalesce(p.completata, p.aperta)) from corsi_progressi p where p.contatto_id=c.id) ultima, "
               "exists(select 1 from utenti u where u.contatto_id=c.id and u.attivo=1) profilo "
               "from corsi_iscrizioni i join contatti c on c.id=i.contatto_id where 1=1" + dove +
               " group by c.id order by coalesce(ultima, ultima_iscrizione) desc, c.id desc limit 300", par)
    for r in rr:
        r["nome"] = r["nome"] or r["email"] or "Senza nome"
    return jsonify(persone=rr)


@bp.route("/api/corsi/iscritti/<int:contatto_id>")
@solo_team
def iscritto(contatto_id):
    """Tutto quello che una persona ha fatto nei corsi: per ogni corso i moduli e le lezioni (aperta, completata, da chi), i quiz, l'accesso."""
    k = una("select id, trim(nome || ' ' || cognome) nome, email, uo from contatti where id=?", (contatto_id,))
    if not k:
        return errore("Persona non trovata.", 404)
    u = una("select ultimo from utenti where contatto_id=? and attivo=1 order by ultimo desc limit 1", (contatto_id,))
    corsi_, ultima = [], None
    for i in righe("select * from corsi_iscrizioni where contatto_id=? order by quando desc, id desc", (contatto_id,)):
        c = una("select * from corsi where id=?", (i["corso_id"],))
        prog = {p["lezione_id"]: p for p in righe(
            "select p.* from corsi_progressi p join corsi_lezioni l on l.id=p.lezione_id where l.corso_id=? and p.contatto_id=?", (c["id"], contatto_id))}
        lez = _lezioni(c["id"])
        moduli = righe("select id, titolo, stato from corsi_moduli where corso_id=? order by ordine, id", (c["id"],))
        for m in moduli:
            m["lezioni"] = [dict(id=l["id"], titolo=l["titolo"], bozza=l["stato"] != "pubblicato" or l["modulo_stato"] != "pubblicato",
                                 aperta=(prog.get(l["id"]) or {}).get("aperta"), completata=(prog.get(l["id"]) or {}).get("completata"),
                                 da_team=(prog.get(l["id"]) or {}).get("da_team")) for l in lez if l["modulo_id"] == m["id"]]
            buone = [x for x in m["lezioni"] if not x["bozza"]]
            m.update(fatte=len([x for x in buone if x["completata"]]), totale=len(buone))
        totale, fatte = sum(m["totale"] for m in moduli), sum(m["fatte"] for m in moduli)
        quiz = righe("select q.id, q.titolo, q.lezione_id, coalesce(q.soglia, ?) soglia, l.titolo lezione, count(t.id) tentativi, max(t.punteggio) migliore, "
                     "max(t.superato) superato, max(t.quando) ultimo from corsi_quiz q left join corsi_lezioni l on l.id=q.lezione_id "
                     "left join corsi_tentativi t on t.quiz_id=q.id and t.contatto_id=? where q.corso_id=? group by q.id order by q.lezione_id is null, q.id",
                     (c["soglia"], contatto_id, c["id"]))
        for z in quiz:
            z["superato"] = bool(z["superato"])
        for t in [p.get("completata") or p.get("aperta") for p in prog.values()] + [z["ultimo"] for z in quiz]:
            ultima = max(ultima or "", t or "") or None
        corsi_.append(dict(corso=dict(id=c["id"], titolo=c["titolo"], stato=c["stato"], certificato=bool(c["certificato"])),
                           iscrizione=dict(quando=i["quando"], origine=i["origine"], completato=i["completato"], codice=i["codice"]),
                           accesso=_accesso(i), moduli=moduli, quiz=quiz, fatte=fatte, totale=totale,
                           percento=100 if i["completato"] else (round(100 * fatte / totale) if totale else 0)))
    altri = righe("select id, titolo, stato from corsi where id not in (select corso_id from corsi_iscrizioni where contatto_id=?) order by titolo", (contatto_id,))
    return jsonify(persona=dict(id=k["id"], nome=k["nome"] or k["email"] or "Senza nome", email=k["email"], uo=k["uo"], profilo=bool(u),
                                ultimo_accesso=(u or {}).get("ultimo"), ultima_attivita=ultima), corsi=corsi_, altri=altri)


@bp.route("/api/corsi/lezioni/<int:lezione_id>/completa-team", methods=["POST"])
@solo_team
def completa_team(lezione_id):
    """Il team segna (o toglie) una lezione come completata per conto di un iscritto. Resta scritto chi l'ha fatto."""
    l = una("select * from corsi_lezioni where id=?", (lezione_id,))
    j = _j()
    cid = _intero(j.get("contatto_id"), 1, 10 ** 12, 0)
    if not l:
        return errore("Lezione non trovata.", 404)
    c, i = una("select * from corsi where id=?", (l["corso_id"],)), _iscrizione(l["corso_id"], cid)
    if not i:
        return errore("Questa persona non è iscritta al corso: prima va iscritta.", 404)
    d = db()
    if j.get("fatta", True) is False:
        if i["completato"]:
            return errore("Il corso è già completato: le lezioni restano segnate.")
        d.execute("update corsi_progressi set completata=null, da_team=null where lezione_id=? and contatto_id=?", (lezione_id, cid))
        d.commit()
        registro("tolto il segno a una lezione per conto di un iscritto", f"{l['titolo']} · {_nome_contatto(cid)}")
        return jsonify(ok=True, fatta=False, corso_completato=False)
    prima = not una("select 1 from corsi_progressi where lezione_id=? and contatto_id=? and contata=1", (lezione_id, cid))
    gia = una("select 1 from corsi_progressi where lezione_id=? and contatto_id=? and completata is not null", (lezione_id, cid))
    if not gia:
        d.execute("insert into corsi_progressi(lezione_id, contatto_id, completata, contata, da_team) values(?,?,?,1,?) "
                  "on conflict(lezione_id, contatto_id) do update set completata=excluded.completata, contata=1, da_team=excluded.da_team",
                  (lezione_id, cid, ora(), g.utente["nome"]))
        d.commit()
        registro("lezione segnata come completata per conto di un iscritto", f"{l['titolo']} · {_nome_contatto(cid)}")
        if prima:
            evento("lezione_completata", cid, corso_id=c["id"], lezione_id=lezione_id, lezione=l["titolo"], dal_team=g.utente["nome"])
    return jsonify(ok=True, fatta=True, da_team=g.utente["nome"] if not gia else None, corso_completato=_chiudi_se_finito(c, cid))


# ---------------------------------------------------------------- valutazioni: i tentativi dei quiz (team)

def _tentativi(limite):
    """I tentativi dei quiz secondo i filtri della richiesta (?corso=id, ?esito=superato|non_superato). -> (righe, riassunto)"""
    dove, par = "", []
    corso_id = request.args.get("corso", type=int)
    if corso_id:
        dove += " and c.id=?"
        par.append(corso_id)
    if request.args.get("esito") in ("superato", "non_superato"):
        dove += " and t.superato=?"
        par.append(1 if request.args["esito"] == "superato" else 0)
    da = ("from corsi_tentativi t join corsi_quiz q on q.id=t.quiz_id join corsi c on c.id=q.corso_id "
          "left join corsi_lezioni l on l.id=q.lezione_id join contatti k on k.id=t.contatto_id where 1=1" + dove)
    rr = righe("select t.id, t.quando, t.punteggio, t.superato, t.contatto_id, q.titolo quiz, coalesce(q.soglia, c.soglia) soglia, c.id corso_id, "
               "c.titolo corso, l.titolo lezione, trim(k.nome || ' ' || k.cognome) nome, k.email " + da + " order by t.id desc limit ?", par + [limite])
    for r in rr:
        r.update(superato=bool(r["superato"]), nome=r["nome"] or r["email"] or "Senza nome", lezione=r["lezione"] or "Quiz finale del corso")
    n = una("select count(*) tentativi, coalesce(sum(t.superato), 0) superati, avg(t.punteggio) media " + da, par)
    n["media"] = None if n["media"] is None else round(n["media"], 1)
    return rr, n


@bp.route("/api/corsi/valutazioni")
@solo_team
def valutazioni():
    rr, n = _tentativi(500)
    return jsonify(tentativi=rr, riassunto=n, corsi=righe("select id, titolo from corsi where id in (select corso_id from corsi_quiz) order by titolo"))


@bp.route("/api/corsi/valutazioni.csv")
@solo_team
def valutazioni_csv():
    rr, _n = _tentativi(20000)
    sicuro = lambda v: ("'" + v) if isinstance(v, str) and v and v[0] in "=+-@\t" else v  # niente formule nel foglio di calcolo
    b = io.StringIO()
    w = csv.writer(b, delimiter=";")
    w.writerow(["Quando", "Nome", "Mail", "Corso", "Lezione", "Quiz", "Punteggio %", "Soglia %", "Esito"])
    for r in rr:
        w.writerow([sicuro(x) for x in (r["quando"].replace("T", " "), r["nome"], r["email"] or "", r["corso"], r["lezione"], r["quiz"], r["punteggio"],
                                         r["soglia"], "superato" if r["superato"] else "non superato")])
    registro("esportate le valutazioni dei quiz", f"{len(rr)} tentativi")
    return Response("﻿" + b.getvalue(), mimetype="text/csv", headers={"Content-Disposition": 'attachment; filename="corsi-valutazioni.csv"'})


# ---------------------------------------------------------------- cruscotto dei corsi (team)
#
# Le formule, tutte sulle iscrizioni fatte nel periodo scelto (30, 90 o 180 giorni fino a oggi):
#   completamento    = iscrizioni completate ÷ iscrizioni del periodo
#   avanzamento medio = media, sulle iscrizioni del periodo, di lezioni completate ÷ lezioni pubblicate del corso
#   tempo medio      = media dei giorni fra l'iscrizione e il completamento
#   variazione %     = (corrente − precedente) ÷ precedente; se il precedente è 0 o manca, non si calcola (None → «—»)
# Il periodo precedente è quello di pari durata subito prima, guardato com'era alla sua fine.

def _numeri_periodo(da, a):
    isc = righe("select id, corso_id, contatto_id, quando, completato from corsi_iscrizioni where quando>=? and quando<?", (da, a))
    vuoto = dict(iscritti=len(isc), iniziati=0, completati=0, completamento=None, avanzamento=None, tempo_medio=None, corsi={})
    if not isc:
        return vuoto
    pubblicate = {}
    for l in righe(f"select l.id, l.corso_id from corsi_lezioni l join corsi_moduli m on m.id=l.modulo_id where {PUBBLICATA}"):
        pubblicate.setdefault(l["corso_id"], set()).add(l["id"])
    passi = {}
    for p in righe("select p.lezione_id, p.contatto_id, p.aperta, p.completata, l.corso_id from corsi_progressi p join corsi_lezioni l on l.id=p.lezione_id"):
        passi.setdefault((p["corso_id"], p["contatto_id"]), []).append(p)
    quote, giorni, corsi_ = [], [], {}
    for i in isc:
        pp = passi.get((i["corso_id"], i["contatto_id"]), [])
        finita = bool(i["completato"] and i["completato"] < a)
        iniziata = finita or any((p["aperta"] and p["aperta"] < a) or (p["completata"] and p["completata"] < a) for p in pp)
        lez = pubblicate.get(i["corso_id"]) or set()
        if lez:
            quote.append(len({p["lezione_id"] for p in pp if p["completata"] and p["completata"] < a and p["lezione_id"] in lez}) / len(lez))
        if finita:
            giorni.append((datetime.fromisoformat(i["completato"]) - datetime.fromisoformat(i["quando"])).total_seconds() / 86400)
        k = corsi_.setdefault(i["corso_id"], dict(iscritti=0, completati=0))
        k["iscritti"] += 1
        k["completati"] += finita
        vuoto["iniziati"] += iniziata
        vuoto["completati"] += finita
    vuoto.update(completamento=round(100 * vuoto["completati"] / len(isc), 1), corsi=corsi_,
                 avanzamento=round(100 * sum(quote) / len(quote), 1) if quote else None,
                 tempo_medio=round(sum(giorni) / len(giorni), 1) if giorni else None)
    return vuoto


def _variazione(corrente, precedente):
    """(corrente − precedente) ÷ precedente, in percento. Con il precedente a zero (o senza dati) non si calcola: mai infinito."""
    if corrente is None or not precedente:
        return None
    return round(100 * (corrente - precedente) / precedente, 1)


@bp.route("/api/corsi/cruscotto")
@solo_team
def cruscotto():
    giorni = request.args.get("giorni", type=int)
    if giorni not in (30, 90, 180):
        giorni = 30
    adesso = datetime.now().replace(microsecond=0)
    fine = (adesso + timedelta(seconds=1)).isoformat()
    meta, inizio = (adesso - timedelta(days=giorni)).isoformat(), (adesso - timedelta(days=2 * giorni)).isoformat()
    ora_, prima = _numeri_periodo(meta, fine), _numeri_periodo(inizio, meta)
    if not ora_["iscritti"]:  # niente iscrizioni nel periodo: nessun numero da mostrare
        return jsonify(giorni=giorni, vuoto=True, corsi_totali=una("select count(*) n from corsi")["n"],
                       iscrizioni_totali=una("select count(*) n from corsi_iscrizioni")["n"])
    titoli = {c["id"]: c["titolo"] for c in righe("select id, titolo from corsi")}
    corsi_ = sorted([dict(id=k, titolo=titoli.get(k, "—"), iscritti=v["iscritti"], completati=v["completati"],
                          tasso=round(100 * v["completati"] / v["iscritti"], 1)) for k, v in ora_["corsi"].items()],
                    key=lambda x: (-x["tasso"], -x["iscritti"], x["titolo"]))
    peggiore = corsi_[-1] if len(corsi_) > 1 else None  # con un corso solo non c'è un «peggiore»
    chiavi = ("iscritti", "iniziati", "completati", "completamento", "avanzamento", "tempo_medio")
    return jsonify(giorni=giorni, vuoto=False, corrente={k: ora_[k] for k in chiavi}, precedente={k: prima[k] for k in chiavi},
                   variazione={k: _variazione(ora_[k], prima[k]) for k in chiavi}, corsi=corsi_, migliore=corsi_[0], peggiore=peggiore,
                   imbuto=[dict(nome="Iscritti", n=ora_["iscritti"]), dict(nome="Hanno iniziato", n=ora_["iniziati"]),
                           dict(nome="Hanno completato", n=ora_["completati"])])


# ---------------------------------------------------------------- certificato

def _pdf_certificato(sede, nome, titolo, quando, minuti, codice, indirizzo):
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.utils import simpleSplit
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas

    serif, serif_b, serif_i, sans, sans_b = "Times-Roman", "Times-Bold", "Times-Italic", "Helvetica", "Helvetica-Bold"
    try:
        (sede + nome + titolo).encode("cp1252")
    except UnicodeEncodeError:  # nomi con lettere che i caratteri di base non hanno: si passa a DejaVu, se c'è
        base = "/usr/share/fonts/truetype/dejavu/"
        try:
            for n, f in (("SedeSerif", "DejaVuSerif.ttf"), ("SedeSerifB", "DejaVuSerif-Bold.ttf"), ("SedeSans", "DejaVuSans.ttf"), ("SedeSansB", "DejaVuSans-Bold.ttf")):
                if n not in pdfmetrics.getRegisteredFontNames():
                    pdfmetrics.registerFont(TTFont(n, base + f))
            serif, serif_b, serif_i, sans, sans_b = "SedeSerif", "SedeSerifB", "SedeSerif", "SedeSans", "SedeSansB"
        except Exception:
            pass
    L, A = landscape(A4)
    verde, oro, inchiostro, grigio = HexColor("#0f6b4a"), HexColor("#c9962b"), HexColor("#101815"), HexColor("#5f6b65")
    b = io.BytesIO()
    c = canvas.Canvas(b, pagesize=(L, A))
    c.setTitle(f"Certificato — {titolo}")
    c.setAuthor(sede)
    c.setFillColor(HexColor("#fcfbf6"))
    c.rect(0, 0, L, A, stroke=0, fill=1)
    c.setStrokeColor(verde)
    c.setLineWidth(2.4)
    c.rect(26, 26, L - 52, A - 52)
    c.setStrokeColor(oro)
    c.setLineWidth(0.8)
    c.rect(34, 34, L - 68, A - 68)
    c.setFillColor(oro)
    for x, y in ((34, 34), (L - 34, 34), (34, A - 34), (L - 34, A - 34)):  # un piccolo rombo a ogni angolo
        p = c.beginPath()
        p.moveTo(x, y + 7), p.lineTo(x + 7, y), p.lineTo(x, y - 7), p.lineTo(x - 7, y)
        p.close()
        c.drawPath(p, stroke=0, fill=1)

    def centrato(t, y, font, corpo, colore, largo=L - 180, minimo=11, spazio=0):
        while corpo > minimo and pdfmetrics.stringWidth(t, font, corpo) + spazio * max(len(t) - 1, 0) > largo:
            corpo -= 1
        c.setFont(font, corpo)
        c.setFillColor(colore)
        c.drawCentredString(L / 2, y, t, charSpace=spazio)
        return corpo

    centrato(sede.upper(), A - 92, sans_b, 12, verde, spazio=2.5)
    c.setStrokeColor(oro)
    c.setLineWidth(1)
    c.line(L / 2 - 34, A - 106, L / 2 + 34, A - 106)
    centrato("Certificato di completamento", A - 160, serif_i, 38, inchiostro)
    centrato("Si attesta che", A - 204, sans, 13, grigio)
    centrato(nome, A - 256, serif_b, 36, verde, minimo=18)
    c.setStrokeColor(HexColor("#d9ded9"))
    c.setLineWidth(0.7)
    c.line(L / 2 - 190, A - 272, L / 2 + 190, A - 272)
    centrato("ha completato il corso", A - 302, sans, 13, grigio)
    corpo = 25
    linee = simpleSplit(titolo, serif_b, corpo, L - 200)
    while len(linee) > 2 and corpo > 14:
        corpo -= 1
        linee = simpleSplit(titolo, serif_b, corpo, L - 200)
    y = A - 342 + (0 if len(linee) > 1 else -8)
    for riga in linee[:3]:
        centrato(riga, y, serif_b, corpo, inchiostro)
        y -= corpo + 5
    if minuti:
        centrato(f"Durata complessiva della formazione: {_ore(minuti)}", y - 10, sans, 12, grigio)

    def piede(x, etichetta, valore, allinea):
        c.setFont(sans, 9.5)
        c.setFillColor(grigio)
        (c.drawString if allinea == "sx" else c.drawRightString)(x, 96, etichetta.upper())
        c.setFont(sans_b, 14)
        c.setFillColor(inchiostro)
        (c.drawString if allinea == "sx" else c.drawRightString)(x, 76, valore)

    piede(86, "Data", _data_lunga(quando), "sx")
    piede(L - 86, "Codice di verifica", codice, "dx")
    c.setStrokeColor(verde)
    c.setLineWidth(1.4)
    c.circle(L / 2, 88, 24)
    c.setStrokeColor(oro)
    c.setLineWidth(0.6)
    c.circle(L / 2, 88, 20)
    c.setStrokeColor(verde)
    c.setLineWidth(2.2)
    c.setLineCap(1)
    c.setLineJoin(1)
    p = c.beginPath()
    p.moveTo(L / 2 - 9, 88), p.lineTo(L / 2 - 2.5, 81), p.lineTo(L / 2 + 10, 96)
    c.drawPath(p)
    centrato(f"Si può verificare questo certificato su {indirizzo}/certificato/{codice}", 47, sans, 8.5, grigio, minimo=6)
    c.showPage()
    c.save()
    b.seek(0)
    return b


@bp.route("/api/corsi/<int:corso_id>/certificato")
@accesso
def certificato(corso_id):
    """Il PDF del certificato: il socio scarica il suo, il team quello di chiunque (?contatto=id)."""
    c = _corso(corso_id)
    if not c:
        return errore("Questo corso non c'è, oppure non è ancora aperto.", 404)
    contatto = request.args.get("contatto", type=int) if g.team else _chi()
    i = _iscrizione(corso_id, contatto)
    if not c["certificato"]:
        return errore("Questo corso non rilascia un certificato.", 404)
    if not i or not i["completato"] or not i["codice"]:
        return errore("Il certificato si scarica quando il corso è completato: tutte le lezioni fatte e i quiz richiesti superati.", 403)
    pdf = _pdf_certificato(imp("nome_sede"), _nome_contatto(contatto), c["titolo"], i["completato"], i["minuti"], i["codice"], nucleo.indirizzo_base())
    return send_file(pdf, mimetype="application/pdf", download_name=f"certificato-{i['codice']}.pdf",
                     as_attachment=request.args.get("scarica") == "1")


VERIFICHE = {}
PAGINA_VERIFICA = """<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>Verifica del certificato — {{ sede }}</title>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#f4f6f4;color:#101815;font:16px/1.5 Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{background:#fff;border:1px solid #e1e6e2;border-radius:18px;padding:28px;width:min(480px,calc(100vw - 32px));box-sizing:border-box;box-shadow:0 8px 24px rgba(16,24,21,.06)}
small{color:#5f6b65;text-transform:uppercase;letter-spacing:.08em;font-size:12px;font-weight:600}h1{font-size:22px;margin:6px 0 16px}
.esito{border-radius:12px;padding:12px 14px;font-weight:700;margin-bottom:18px}.si{background:#e6f2ec;color:#0f6b4a}.no{background:#fbe9e5;color:#c2412d}
dl{display:grid;grid-template-columns:auto 1fr;gap:8px 18px;margin:0}dt{color:#5f6b65}dd{margin:0;font-weight:600;overflow-wrap:anywhere}p{color:#5f6b65;margin:16px 0 0;font-size:14px}</style></head>
<body><main><small>{{ sede }}</small><h1>Verifica del certificato</h1>
{% if c %}<div class="esito si">Certificato valido</div>
<dl><dt>Corso</dt><dd>{{ c.titolo }}</dd><dt>Rilasciato a</dt><dd>{{ c.nome }}</dd><dt>Data</dt><dd>{{ c.data }}</dd></dl>
<p>Questo certificato è stato rilasciato da {{ sede }} e risulta nei suoi registri.</p>
{% else %}<div class="esito no">Certificato non valido</div>
<p>{{ messaggio }}</p>{% endif %}</main></body></html>"""


@bp.route("/certificato/<codice>")
def verifica(codice):
    """Pagina pubblica, senza accesso: dice solo se il certificato è valido, per quale corso, a chi e quando."""
    ip = nucleo.ip_cliente()
    if nucleo.troppi(VERIFICHE, ip, 30, 600):
        return render_template_string(PAGINA_VERIFICA, sede=imp("nome_sede"), c=None,
                                      messaggio="Troppe verifiche da questo collegamento: riprova fra dieci minuti."), 429
    VERIFICHE.setdefault(ip, []).append(datetime.now().timestamp())
    k = re.sub(r"[^A-Z0-9]", "", codice.upper())[:10]
    i = len(k) == 10 and una(
        "select i.contatto_id, i.completato, c.titolo from corsi_iscrizioni i join corsi c on c.id=i.corso_id "
        "where i.codice=? and i.completato is not null and c.certificato=1", (k[:5] + "-" + k[5:],))
    if not i:
        return render_template_string(PAGINA_VERIFICA, sede=imp("nome_sede"), c=None,
                                      messaggio="Con questo codice non risulta nessun certificato. Controlla di averlo scritto giusto: "
                                                "dieci caratteri, come sul documento."), 404
    return render_template_string(PAGINA_VERIFICA, sede=imp("nome_sede"),
                                  c=dict(titolo=i["titolo"], nome=_nome_contatto(i["contatto_id"]), data=_data_lunga(i["completato"])))


# ---------------------------------------------------------------- automazioni e cruscotto

def _scelte_corsi():
    return [(str(c["id"]), c["titolo"] + ("" if c["stato"] == "pubblicato" else " (bozza)")) for c in righe("select id, titolo, stato from corsi order by titolo")]


@azione("iscrivi_corso", "Iscrivi il contatto a un corso", [dict(nome="corso", etichetta="Corso", tipo="scelta", scelte=_scelte_corsi)])
def _az_iscrivi(contatto_id, p, _dati):
    """L'iscrizione è legata al contatto: vale anche per chi non si è ancora registrato, e la trova quando entra."""
    c = una("select id, titolo from corsi where id=?", (_intero(p.get("corso"), 1, 10 ** 12, 0),))
    if not c:
        return "corso non trovato"
    if not contatto_id:
        return "nessun contatto da iscrivere"
    return f"iscritto a «{c['titolo']}»" if _iscrivi(c["id"], contatto_id, "automazione") else "era già iscritto"


@riquadro
def _riquadri():
    da = (datetime.now() - timedelta(days=30)).isoformat(timespec="seconds")
    n = una("select (select count(*) from corsi where stato='pubblicato') pubblicati, (select count(*) from corsi where stato='bozza') bozze, "
            "(select count(*) from corsi_iscrizioni i join corsi c on c.id=i.corso_id where i.completato is null and c.stato='pubblicato') attive, "
            "(select count(*) from corsi_iscrizioni where completato >= ?) finiti", (da,))
    return [dict(titolo="Corsi pubblicati", valore=n["pubblicati"], nota=f"{n['bozze']} in bozza" if n["bozze"] else "", vista="corsi"),
            dict(titolo="Iscrizioni attive", valore=n["attive"], nota="persone che stanno seguendo un corso", vista="corsi"),
            dict(titolo="Corsi completati", valore=n["finiti"], nota="negli ultimi 30 giorni", vista="corsi", tono="bene" if n["finiti"] else "")]
