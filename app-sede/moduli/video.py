"""Video — statistiche dei video caricati nelle lezioni dei corsi: chi guarda, quanto, dove smette, cosa riguarda.

Il browser di chi studia manda un «battito» ogni dieci secondi circa con i pezzi di video appena visti
(intervalli in secondi). Qui i pezzi vengono fusi sessione per sessione: così si sa quanta parte del video è
stata vista davvero (senza contare due volte i pezzi riguardati) e quali punti vengono riguardati di più.

Si misurano solo i video caricati come file: quelli di YouTube e di Vimeo girano dentro la pagina del loro
servizio e da qui non si possono osservare. Non si registrano indirizzi IP né paesi: solo il profilo, i secondi
visti e la larghezza dello schermo (da cui si deduce telefono, tablet o computer).
Le visualizzazioni del team, che guarda in anteprima, non vengono registrate.
"""
import csv
import io
import json
import math
import os
import re
from datetime import datetime, timedelta

from flask import Blueprint, Response, g, jsonify, request

import nucleo
from moduli import corsi
from nucleo import accesso, db, errore, ora, registro, righe, schema, solo_team, una

bp = Blueprint("video", __name__)
GIORNI_GREZZI = 180        # le righe delle sessioni più vecchie di così si possono cancellare: restano i totali
DURATA_MAX = 4 * 3600      # oltre le quattro ore un video non si misura
BATTITO_MAX = 900          # secondi di video che un solo battito può portare (dieci secondi a velocità normale: c'è margine)
FINITO = 0.95              # un video è «finito» quando se ne è visto almeno il 95%
TOLLERANZA = 0.05          # due pezzi che si toccano (a meno di 5 centesimi) sono lo stesso pezzo

schema("""
create table if not exists video_sessioni(id integer primary key, chiave text unique not null,
  lezione_id int not null references corsi_lezioni(id) on delete cascade, file text not null, utente_id int not null, contatto_id int,
  inizio text not null, ultimo text not null, durata real not null default 0, intervalli text not null default '[]',
  volte text not null default '[]', visto real not null default 0, riprodotto real not null default 0,
  dispositivo text not null default '', battiti int not null default 0);
create index if not exists video_sessioni_lezione on video_sessioni(lezione_id, file);
create index if not exists video_sessioni_ultimo on video_sessioni(ultimo);
create table if not exists video_spettatori(lezione_id int not null references corsi_lezioni(id) on delete cascade, file text not null,
  utente_id int not null, prima text not null, primary key(lezione_id, file, utente_id));
create table if not exists video_archivio(lezione_id int not null references corsi_lezioni(id) on delete cascade, file text not null,
  sessioni int not null default 0, riprodotto real not null default 0, quote real not null default 0, q25 int not null default 0,
  q50 int not null default 0, q75 int not null default 0, finiti int not null default 0, telefono int not null default 0,
  tablet int not null default 0, computer int not null default 0, durata real not null default 0, permanenza text not null default '[]',
  riascolti text not null default '[]', aggiornato text not null, primary key(lezione_id, file));
""")


# ---------------------------------------------------------------- conti sugli intervalli (funzioni pure: si provano a mano)

def fondi(intervalli):
    """Unisce i pezzi che si sovrappongono o si toccano. [[0,10],[5,15],[20,30]] -> [[0,15],[20,30]]"""
    fuori = []
    for a, b in sorted((float(a), float(b)) for a, b in intervalli if b > a):
        if fuori and a <= fuori[-1][1] + TOLLERANZA:
            fuori[-1][1] = max(fuori[-1][1], b)
        else:
            fuori.append([a, b])
    return [[round(a, 2), round(b, 2)] for a, b in fuori]


def somma(intervalli):
    """Quanti secondi coprono in tutto questi pezzi (se sono già fusi: secondi di video visti senza ripetizioni)."""
    return round(sum(b - a for a, b in intervalli), 2)


def conta_volte(volte, intervalli, secondi):
    """Aggiunge i pezzi al conto, secondo per secondo, di quante volte ogni secondo è stato riprodotto.
    Un secondo visto per intero vale 1; visto due volte, 2; visto a metà, 0,5."""
    v = (list(volte) + [0.0] * secondi)[:secondi]
    for a, b in intervalli:
        for s in range(max(0, int(a)), min(secondi, int(math.ceil(b)))):
            v[s] = round(v[s] + max(0.0, min(b, s + 1) - max(a, s)), 2)
    return v


def per_secondo(fusi, secondi):
    """1 per ogni secondo del video che la sessione ha visto (almeno per metà), 0 per gli altri."""
    v = [0.0] * secondi
    for a, b in fusi:
        for s in range(max(0, int(a)), min(secondi, int(math.ceil(b)))):
            v[s] += max(0.0, min(b, s + 1) - max(a, s))
    return [1 if x >= 0.5 else 0 for x in v]


def dispositivo(larghezza):
    """Il tipo di apparecchio, dedotto dalla sola larghezza dello schermo."""
    try:
        n = int(larghezza)
    except (TypeError, ValueError):
        return ""
    if n <= 0:
        return ""
    return "telefono" if n < 600 else "tablet" if n < 1024 else "computer"


def _piu(a, b):
    """Somma due liste elemento per elemento (la più corta si allunga con degli zeri)."""
    n = max(len(a), len(b))
    return [round((a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0), 2) for i in range(n)]


def _quota(s):
    return min(1.0, s["visto"] / s["durata"]) if s["durata"] else 0.0


def _vuoto():
    return dict(sessioni=0, riprodotto=0.0, quote=0.0, q25=0, q50=0, q75=0, finiti=0, telefono=0, tablet=0, computer=0, durata=0.0,
                permanenza=[], riascolti=[])


def riassumi(sessioni, curve=False):
    """Mette insieme più sessioni dello stesso video: i totali e, se servono, le due curve secondo per secondo."""
    t = _vuoto()
    for s in sessioni:
        q = _quota(s)
        t["sessioni"] += 1
        t["riprodotto"] += s["riprodotto"]
        t["quote"] += q
        t["q25"] += q >= 0.25
        t["q50"] += q >= 0.5
        t["q75"] += q >= 0.75
        t["finiti"] += q >= FINITO
        if s["dispositivo"] in ("telefono", "tablet", "computer"):
            t[s["dispositivo"]] += 1
        t["durata"] = max(t["durata"], s["durata"])
        if curve:
            n = int(math.ceil(s["durata"]))
            t["permanenza"] = _piu(t["permanenza"], per_secondo(json.loads(s["intervalli"]), n))
            t["riascolti"] = _piu(t["riascolti"], [max(0.0, x - 1) for x in json.loads(s["volte"])[:n]])
    return t


def _unisci(a, b):
    """Somma due riassunti (le sessioni ancora in tabella e quelle già archiviate)."""
    t = {k: a[k] + b[k] for k in ("sessioni", "riprodotto", "quote", "q25", "q50", "q75", "finiti", "telefono", "tablet", "computer")}
    t.update(durata=max(a["durata"], b["durata"]), permanenza=_piu(a["permanenza"], b["permanenza"]), riascolti=_piu(a["riascolti"], b["riascolti"]))
    return t


def numeri(t):
    """Dal riassunto ai numeri che si leggono. Senza sessioni le percentuali non esistono (None), non valgono zero."""
    n = t["sessioni"]
    return dict(visualizzazioni=n, tempo=round(t["riprodotto"]), coinvolgimento=round(100 * t["quote"] / n, 1) if n else None,
                fine=round(100 * t["finiti"] / n, 1) if n else None)


def blocchi(t, quanti=60):
    """Le due curve a blocchi: per ogni blocco di secondi, quante sessioni erano ancora lì (media sui suoi secondi)
    e quante volte in più, in media, ogni secondo del blocco è stato riguardato."""
    n, tot = len(t["permanenza"]), t["sessioni"]
    if not n or not tot:
        return []
    passo = int(math.ceil(n / min(quanti, n)))
    fuori = []
    for da in range(0, n, passo):
        a = min(n, da + passo)
        media = sum(t["permanenza"][da:a]) / (a - da)
        ri = t["riascolti"][da:a]
        fuori.append(dict(da=da, a=a, spettatori=round(media, 2), quota=round(100 * media / tot, 1), riascolti=round(sum(ri) / (a - da), 2)))
    return fuori


# ---------------------------------------------------------------- il battito (chi studia)

def _j():
    j = request.get_json(force=True, silent=True)
    return j if isinstance(j, dict) else {}


def _numero(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None


NUOVE = {}


@bp.route("/api/video/battito", methods=["POST"])
@accesso
def battito():
    """Riceve {sessione, lezione, durata, intervalli: [[da, a], …], larghezza} e fonde gli intervalli in quelli della sessione.
    «video» non è un'area dei livelli (la vista è solo del team), quindi qui si controlla a mano che chi manda il battito
    abbia la sezione Corsi e possa davvero aprire quella lezione."""
    j = _j()
    if g.team:
        return jsonify(ok=True, registrato=False)  # il team guarda in anteprima: niente viene registrato
    if not nucleo.ha_area("corsi"):
        return errore("Questa sezione non è compresa nel tuo livello.", 403)
    chiave = str(j.get("sessione") or "")
    if not re.fullmatch(r"[a-f0-9]{16,40}", chiave):
        return errore("Manca il codice della sessione di visione.")
    try:
        lezione_id = int(j.get("lezione"))
    except (TypeError, ValueError):
        return errore("Manca la lezione.")
    r, msg, codice = corsi._lezione(lezione_id)
    if not r:
        return errore(msg, codice)
    l = r[0]
    if l["video_tipo"] != "file" or os.path.splitext(l["video_rif"] or "")[1] == ".mp3":
        return errore("Questa lezione non ha un video caricato da misurare.", 404)
    durata = _numero(j.get("durata"))
    if durata is None or not 0.5 <= durata <= DURATA_MAX:
        return errore("La durata del video non è valida.")
    grezzi = j.get("intervalli")
    if not isinstance(grezzi, list) or len(grezzi) > 60:
        return errore("Gli intervalli visti non sono validi.")
    nuovi = []
    for x in grezzi:
        if not isinstance(x, list) or len(x) != 2 or _numero(x[0]) is None or _numero(x[1]) is None:
            return errore("Gli intervalli visti non sono validi.")
        a, b = max(0.0, float(x[0])), min(durata, float(x[1]))
        if b - a >= 0.05:
            nuovi.append([round(a, 2), round(b, 2)])
    if somma(nuovi) > BATTITO_MAX:
        return errore("Troppi secondi in un solo invio.")
    d = db()
    s = una("select * from video_sessioni where chiave=?", (chiave,))
    if s and (s["utente_id"] != g.utente["id"] or s["lezione_id"] != lezione_id or s["file"] != l["video_rif"]):
        return errore("Questa sessione di visione non è la tua.", 403)
    if not s:
        if not nuovi:
            return jsonify(ok=True, registrato=False)  # aperta la pagina ma non ancora partito il video
        if nucleo.troppi(NUOVE, g.utente["id"], 120, 3600):
            return errore("Troppe sessioni di visione in poco tempo: riprova più tardi.", 429)
        NUOVE.setdefault(g.utente["id"], []).append(datetime.now().timestamp())
        d.execute("insert into video_sessioni(chiave, lezione_id, file, utente_id, contatto_id, inizio, ultimo, durata, dispositivo) values(?,?,?,?,?,?,?,?,?)",
                  (chiave, lezione_id, l["video_rif"], g.utente["id"], g.utente.get("contatto_id"), ora(), ora(), round(durata, 2), dispositivo(j.get("larghezza"))))
        d.execute("insert or ignore into video_spettatori values(?,?,?,?)", (lezione_id, l["video_rif"], g.utente["id"], ora()))
        s = una("select * from video_sessioni where chiave=?", (chiave,))
    durata = s["durata"] or durata
    nuovi = [[a, min(b, durata)] for a, b in nuovi if a < durata]
    fusi = fondi(json.loads(s["intervalli"]) + nuovi)
    volte = conta_volte(json.loads(s["volte"]), nuovi, int(math.ceil(durata)))
    d.execute("update video_sessioni set intervalli=?, volte=?, visto=?, riprodotto=?, ultimo=?, battiti=battiti+1 where id=?",
              (json.dumps(fusi), json.dumps(volte), min(somma(fusi), durata), round(s["riprodotto"] + somma(nuovi), 2), ora(), s["id"]))
    d.commit()
    return jsonify(ok=True, registrato=True, visto=min(somma(fusi), durata))


# ---------------------------------------------------------------- statistiche (team)

DA_MISURARE = "l.video_tipo='file' and l.video_rif not like '%.mp3'"


def _archivio(lezione_id, file):
    a = una("select * from video_archivio where lezione_id=? and file=?", (lezione_id, file))
    if not a:
        return _vuoto()
    return {**{k: a[k] for k in _vuoto() if k not in ("permanenza", "riascolti")}, "permanenza": json.loads(a["permanenza"]), "riascolti": json.loads(a["riascolti"])}


def _righe_elenco():
    lez = righe("select l.id, l.titolo, l.video_rif, l.video_nome, l.durata minuti, c.id corso_id, c.titolo corso, c.stato corso_stato "
                f"from corsi_lezioni l join corsi c on c.id=l.corso_id join corsi_moduli m on m.id=l.modulo_id where {DA_MISURARE} "
                "order by c.titolo, m.ordine, m.id, l.ordine, l.id")
    fuori = []
    for l in lez:
        ss = righe("select durata, visto, riprodotto, dispositivo from video_sessioni where lezione_id=? and file=?", (l["id"], l["video_rif"]))
        t = _unisci(riassumi(ss), _archivio(l["id"], l["video_rif"]))
        fuori.append(dict(id=l["id"], titolo=l["titolo"], corso_id=l["corso_id"], corso=l["corso"], corso_stato=l["corso_stato"],
                          durata=round(t["durata"]) or None, **numeri(t)))
    return fuori


def _vecchie():
    return (datetime.now() - timedelta(days=GIORNI_GREZZI)).isoformat(timespec="seconds")


@bp.route("/api/video/elenco")
@solo_team
def elenco():
    rr = _righe_elenco()
    n = una("select (select count(*) from corsi_lezioni where video_tipo in ('youtube', 'vimeo')) incorporati, "
            "(select count(*) from video_sessioni where ultimo < ?) vecchie, (select count(*) from video_sessioni) grezze", (_vecchie(),))
    return jsonify(video=rr, giorni_grezzi=GIORNI_GREZZI, **n)


@bp.route("/api/video/elenco.csv")
@solo_team
def elenco_csv():
    sicuro = lambda v: ("'" + v) if isinstance(v, str) and v and v[0] in "=+-@\t" else v  # niente formule nel foglio di calcolo
    b = io.StringIO()
    w = csv.writer(b, delimiter=";")
    w.writerow(["Corso", "Lezione", "Durata (secondi)", "Visualizzazioni", "Tempo guardato (secondi)", "Coinvolgimento medio %", "Tasso di fine %"])
    for r in sorted(_righe_elenco(), key=lambda x: -x["visualizzazioni"]):
        w.writerow([sicuro(x) for x in (r["corso"], r["titolo"], r["durata"] or "", r["visualizzazioni"], r["tempo"],
                                         "" if r["coinvolgimento"] is None else str(r["coinvolgimento"]).replace(".", ","),
                                         "" if r["fine"] is None else str(r["fine"]).replace(".", ","))])
    registro("esportate le statistiche dei video")
    return Response("﻿" + b.getvalue(), mimetype="text/csv", headers={"Content-Disposition": 'attachment; filename="video-statistiche.csv"'})


@bp.route("/api/video/<int:lezione_id>")
@solo_team
def dettaglio(lezione_id):
    l = una("select l.id, l.titolo, l.video_tipo, l.video_rif, l.video_nome, c.id corso_id, c.titolo corso from corsi_lezioni l "
            "join corsi c on c.id=l.corso_id where l.id=?", (lezione_id,))
    if not l:
        return errore("Lezione non trovata.", 404)
    if l["video_tipo"] != "file" or os.path.splitext(l["video_rif"] or "")[1] == ".mp3":
        return errore("Questa lezione non ha un video caricato: i video di YouTube e di Vimeo non si possono misurare da qui.", 404)
    ss = righe("select * from video_sessioni where lezione_id=? and file=? order by id desc", (lezione_id, l["video_rif"]))
    t = _unisci(riassumi(ss, True), _archivio(lezione_id, l["video_rif"]))
    n = t["sessioni"]
    nomi = {u["id"]: u["nome"] for u in righe("select id, nome from utenti where id in (select utente_id from video_sessioni where lezione_id=?)", (lezione_id,))}
    recenti = [dict(chi=nomi.get(s["utente_id"], "Profilo non più attivo"), quando=s["inizio"], ultimo=s["ultimo"], guardato=round(s["riprodotto"]),
                    visto=round(s["visto"]), quota=round(100 * _quota(s)), finito=_quota(s) >= FINITO, dispositivo=s["dispositivo"]) for s in ss[:20]]
    return jsonify(
        lezione=dict(id=l["id"], titolo=l["titolo"], corso_id=l["corso_id"], corso=l["corso"], file=l["video_nome"] or ""),
        durata=round(t["durata"]) or None, **numeri(t),
        spettatori=una("select count(*) n from video_spettatori where lezione_id=? and file=?", (lezione_id, l["video_rif"]))["n"],
        imbuto=[dict(nome="Iniziato", n=n), dict(nome="25%", n=t["q25"]), dict(nome="50%", n=t["q50"]), dict(nome="75%", n=t["q75"]),
                dict(nome="Finito", n=t["finiti"])] if n else [],
        blocchi=blocchi(t),
        dispositivi=[dict(nome=k, n=t[k]) for k in ("telefono", "tablet", "computer")] + [dict(nome="non riconosciuto", n=n - t["telefono"] - t["tablet"] - t["computer"])],
        recenti=recenti, archiviate=n - len(ss), finito_da=round(100 * FINITO))


@bp.route("/api/video/pulizia", methods=["POST"])
@solo_team
def pulizia():
    """Cancella le righe delle sessioni più vecchie di 180 giorni. Prima le somma nell'archivio del loro video:
    visualizzazioni, tempo guardato, imbuto, curve e dispositivi restano; si perdono solo i nomi e le singole sessioni."""
    limite = _vecchie()
    d, per_video = db(), {}
    for s in righe("select * from video_sessioni where ultimo < ? order by id", (limite,)):
        per_video.setdefault((s["lezione_id"], s["file"]), []).append(s)
    tolte = 0
    for (lezione_id, file), ss in per_video.items():
        t = _unisci(riassumi(ss, True), _archivio(lezione_id, file))
        d.execute("insert or replace into video_archivio(lezione_id, file, sessioni, riprodotto, quote, q25, q50, q75, finiti, telefono, tablet, "
                  "computer, durata, permanenza, riascolti, aggiornato) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                  (lezione_id, file, t["sessioni"], t["riprodotto"], t["quote"], t["q25"], t["q50"], t["q75"], t["finiti"], t["telefono"],
                   t["tablet"], t["computer"], t["durata"], json.dumps(t["permanenza"]), json.dumps(t["riascolti"]), ora()))
        tolte += d.execute(f"delete from video_sessioni where id in ({','.join('?' * len(ss))})", [s["id"] for s in ss]).rowcount
    d.commit()
    if tolte:
        registro("cancellate le righe vecchie delle sessioni video", f"{tolte} sessioni oltre {GIORNI_GREZZI} giorni")
    return jsonify(ok=True, tolte=tolte)
