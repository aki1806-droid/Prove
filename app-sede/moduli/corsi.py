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
from datetime import datetime, timedelta

from flask import Blueprint, Response, g, jsonify, render_template_string, request, send_file

import nucleo
from nucleo import (FILE, accesso, azione, db, errore, evento, imp, innesco, ora, registro, righe, riquadro, schema, solo_team,
                    testo, una)

bp = Blueprint("corsi", __name__)
CARTELLA = os.path.join(FILE, "corsi")
MAX_VIDEO, MAX_PDF, MAX_COVER = 40 * 1024 * 1024, 20 * 1024 * 1024, 8 * 1024 * 1024
MEDIA = {".mp4": "video/mp4", ".webm": "video/webm", ".mp3": "audio/mpeg"}
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]

schema("""
create table if not exists corsi(id integer primary key, titolo text not null, descrizione text not null default '', cover text,
  stato text not null default 'bozza', accesso text not null default 'tutti', certificato int not null default 1,
  soglia int not null default 70, in_ordine int not null default 0, creato text not null, aggiornato text not null);
create table if not exists corsi_moduli(id integer primary key, corso_id int not null references corsi(id) on delete cascade,
  titolo text not null, ordine int not null default 0);
create table if not exists corsi_lezioni(id integer primary key, corso_id int not null references corsi(id) on delete cascade,
  modulo_id int not null references corsi_moduli(id) on delete cascade, titolo text not null, testo text not null default '',
  video_tipo text not null default '', video_rif text, video_url text, video_nome text, durata int not null default 0,
  anteprima int not null default 0, ordine int not null default 0);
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
  completato text, minuti int, codice text, unique(corso_id, contatto_id));
create unique index if not exists corsi_iscrizioni_codice on corsi_iscrizioni(codice);
create table if not exists corsi_progressi(lezione_id int not null references corsi_lezioni(id) on delete cascade,
  contatto_id int not null references contatti(id) on delete cascade, aperta text, completata text, contata int not null default 0, primary key(lezione_id, contatto_id));
""")

innesco("corso_iscritto", "Iscrizione a un corso", ["corso_id"])
innesco("lezione_completata", "Lezione completata", ["corso_id"])
innesco("quiz_superato", "Quiz superato", ["corso_id"])
innesco("corso_completato", "Corso completato", ["corso_id"])


# ---------------------------------------------------------------- attrezzi

def _j():
    j = request.get_json(force=True, silent=True)
    return j if isinstance(j, dict) else {}


def _intero(v, minimo, massimo, predefinito):
    try:
        return max(minimo, min(massimo, int(v)))
    except (TypeError, ValueError):
        return predefinito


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


def _lezioni(corso_id):
    return righe("select l.* from corsi_lezioni l join corsi_moduli m on m.id=l.modulo_id where l.corso_id=? "
                 "order by m.ordine, m.id, l.ordine, l.id", (corso_id,))


def _quadro(c, contatto_id, team=False):
    """A che punto è una persona in un corso: lezioni fatte, lezioni aperte, quiz superati, prossimo passo."""
    lez = _lezioni(c["id"])
    quiz = righe("select q.*, (select count(*) from corsi_domande d where d.quiz_id=q.id) domande from corsi_quiz q where q.corso_id=?", (c["id"],))
    if not team:
        quiz = [q for q in quiz if q["domande"]]  # un quiz ancora senza domande non esiste, per chi studia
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
                 video=l["video_tipo"] or "", testo=bool(l["testo"]), fatta=l["id"] in fatte, quiz=scheda_quiz(q) if q else None)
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


def _iscrivi(corso_id, contatto_id, origine):
    """-> True se l'iscrizione è nuova. Fa partire l'evento corso_iscritto."""
    c = una("select id, titolo from corsi where id=?", (corso_id,))
    if not c or not contatto_id or not una("select 1 from contatti where id=?", (contatto_id,)):
        return False
    nuova = db().execute("insert or ignore into corsi_iscrizioni(corso_id, contatto_id, quando, origine) values(?,?,?,?)",
                         (corso_id, contatto_id, ora(), origine)).rowcount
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
             aggiornato=c["aggiornato"])
    if g.get("team"):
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
                      "completato": i["completato"] if i else None, "prossima": q["prossima"],
                      "anteprime": len([l for l in q["lezioni"] if l["anteprima"]])})
    return jsonify(corsi=fuori, team=g.team)


@bp.route("/api/corsi/conto")
@accesso
def conto():
    """Quanti corsi ha in corso chi chiede (per il numero accanto alla voce di menu)."""
    if g.team or not _chi():
        return jsonify(n=0)
    rr = righe("select c.id from corsi_iscrizioni i join corsi c on c.id=i.corso_id "
               "where i.contatto_id=? and i.completato is null and c.stato='pubblicato'", (_chi(),))
    return jsonify(n=len(nucleo.visibili("corso", [r["id"] for r in rr])))


@bp.route("/api/corsi/<int:corso_id>")
@accesso
def dettaglio(corso_id):
    c = _corso(corso_id)
    if not c:
        return errore("Questo corso non c'è, oppure non è ancora aperto.", 404)
    q = _quadro(c, _chi(), g.team)
    i = q["iscrizione"]
    moduli = righe("select id, titolo from corsi_moduli where corso_id=? order by ordine, id", (corso_id,))
    for m in moduli:
        m["lezioni"] = [l for l in q["lezioni"] if l["modulo_id"] == m["id"]]
    if not g.team:
        moduli = [m for m in moduli if m["lezioni"]]
    fuori = dict(corso=_pubblico(c), moduli=moduli, finale=q["finale"], fatte=q["fatte"], totale=q["totale"], minuti=q["minuti"],
                 prossima=q["prossima"], iscritto=bool(i), completato=i["completato"] if i else None,
                 codice=i["codice"] if i and i["completato"] and c["certificato"] else None, team=g.team)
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
    s = next(x for x in q["lezioni"] if x["id"] == lezione_id)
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
                  modulo_id=l["modulo_id"], video=_video(l), fatta=s["fatta"], quiz=s["quiz"],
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
        db().execute("update corsi_progressi set completata=null where lezione_id=? and contatto_id=?", (lezione_id, _chi()))
        db().commit()
        return jsonify(ok=True, fatta=False, corso_completato=False)
    if s["fatta"]:
        return jsonify(ok=True, fatta=True, corso_completato=False, prossima=q["prossima"])
    prima = not una("select 1 from corsi_progressi where lezione_id=? and contatto_id=? and contata=1", (lezione_id, _chi()))
    db().execute("insert into corsi_progressi(lezione_id, contatto_id, aperta, completata, contata) values(?,?,?,?,1) "
                 "on conflict(lezione_id, contatto_id) do update set completata=excluded.completata, contata=1", (lezione_id, _chi(), ora(), ora()))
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
    if z["lezione_id"] is None:
        s = q["finale"]
        if not s:
            return None, "Questo quiz non è ancora pronto.", 404
        if not s["aperta"]:
            return None, "Il quiz finale si apre quando hai completato tutte le lezioni.", 403
    else:
        l = next(x for x in q["lezioni"] if x["id"] == z["lezione_id"])
        s = l["quiz"]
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
        if j["stato"] == "pubblicato" and not una("select 1 from corsi_lezioni where corso_id=?", (c["id"],)):
            return errore("Prima di pubblicare aggiungi almeno una lezione.")
        n["stato"] = j["stato"]
    d.execute("update corsi set titolo=?, descrizione=?, accesso=?, certificato=?, in_ordine=?, soglia=?, stato=?, aggiornato=? where id=?",
              (n["titolo"], n["descrizione"], n["accesso"], n["certificato"], n["in_ordine"], n["soglia"], n["stato"], ora(), c["id"]))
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
    da_buttare = [c["cover"]] + [l["video_rif"] for l in righe("select video_rif from corsi_lezioni where corso_id=? and video_tipo='file'", (corso_id,))]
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
    db().execute("update corsi_lezioni set titolo=?, testo=?, durata=?, anteprima=?, video_tipo=?, video_rif=?, video_url=?, video_nome=? where id=?",
                 (n["titolo"], n["testo"], n["durata"], n["anteprima"], n["video_tipo"], n["video_rif"], n["video_url"], n["video_nome"], lezione_id))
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
    lez = _lezioni(corso_id)
    isc = righe(
        "select i.contatto_id, i.quando, i.origine, i.completato, i.codice, trim(c.nome || ' ' || c.cognome) nome, c.email, "
        "(select u.id from utenti u where u.contatto_id=c.id and u.attivo=1 limit 1) utente, "
        "(select count(*) from corsi_progressi p join corsi_lezioni l on l.id=p.lezione_id where l.corso_id=i.corso_id "
        " and p.contatto_id=i.contatto_id and p.completata is not null) fatte, "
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
    sicuro = lambda v: ("'" + v) if isinstance(v, str) and v[:1] in "=+-@\t" else v  # niente formule nel foglio di calcolo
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
    cid = _intero(_j().get("contatto_id"), 1, 10 ** 12, 0)
    if not una("select 1 from corsi where id=?", (corso_id,)) or not una("select 1 from contatti where id=?", (cid,)):
        return errore("Corso o persona non trovati.", 404)
    return jsonify(ok=True, nuova=_iscrivi(corso_id, cid, "team"))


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
