"""Pratiche — vertenze individuali, ricorsi, conciliazioni e tesseramenti seguiti passo per passo.

Ogni «percorso» è una bacheca con le sue fasi in ordine; ogni pratica sta in una fase finché non viene
chiusa con un esito (vinta, persa, abbandonata). Di ogni pratica resta la storia: chi ha fatto che cosa e quando.

Sono dati delicati (vertenze di lavoratori): tutte le rotte sono riservate al team, non c'è nessuna parte per
i soci e nessuna rotta pubblica. Negli eventi non finiscono né il titolo né le note della pratica.
I soldi si tengono in centesimi interi, così le somme non perdono mai un centesimo.
"""
import csv
import io
import os
import re
import secrets
from datetime import date, datetime

from flask import Blueprint, Response, g, jsonify, request, send_file

import nucleo
from nucleo import FILE, azione, db, errore, evento, innesco, registro, righe, riquadro, schema, solo_team, testo, una

bp = Blueprint("pratiche", __name__)

CARTELLA = os.path.join(FILE, "pratiche")
COLORI = {"blu": "Blu", "verde": "Verde", "oro": "Oro", "rosso": "Rosso", "grigio": "Grigio"}
ESITI = {"aperta": "Aperta", "vinta": "Vinta", "persa": "Persa", "abbandonata": "Abbandonata"}
CHIUSI = ("vinta", "persa", "abbandonata")
FONTI = ["Sportello", "Assemblea", "Delegato", "Telefono", "Passaparola", "Sito", "Altro sindacato"]
ORDINI = {"scadenza": "p.scadenza is null, p.scadenza, p.id desc", "valore": "p.valore_cent is null, p.valore_cent desc, p.id desc",
          "recenti": "p.aggiornata desc, p.id desc", "nuove": "p.id desc", "titolo": "p.titolo collate nocase, p.id"}
MAX_PERCORSI, MAX_FASI, MAX_BLOCCO = 20, 12, 200
MAX_FILE, MAX_ALLEGATI = 10 * 1024 * 1024, 20
MAX_CENT = 100_000_000_00
# (nome fase, colore, probabilità di buon esito %): punti di partenza, la sede li corregge con la sua esperienza
MODELLI = {
    "vertenza": ("Vertenza individuale", "Dal primo colloquio alla chiusura: documenti, lettera all'azienda, trattativa, ricorso.",
                 [("Primo colloquio", "blu", 10), ("Raccolta documenti", "blu", 25), ("Valutazione con il legale", "oro", 40),
                  ("Lettera all'azienda", "oro", 55), ("Trattativa", "oro", 65), ("Ricorso depositato", "verde", 75)]),
    "tesseramento": ("Tesseramento", "Dal primo contatto alla delega firmata e alla trattenuta in busta paga.",
                     [("Contatto interessato", "blu", 10), ("Colloquio fatto", "blu", 30), ("Modulo consegnato", "oro", 60),
                      ("Delega firmata", "verde", 85), ("In attesa della trattenuta", "verde", 95)]),
    "conciliazione": ("Conciliazione", "Tentativo di conciliazione: dalla richiesta al verbale firmato.",
                      [("Richiesta ricevuta", "blu", 15), ("Istanza depositata", "blu", 35), ("Convocazione fissata", "oro", 50),
                       ("Incontro in corso", "oro", 65), ("Verbale da firmare", "verde", 90)]),
}

schema("""
create table if not exists pratiche_percorsi(id integer primary key, nome text not null, descrizione text not null default '',
  ordine int not null default 0, creato text not null);
create table if not exists pratiche_fasi(id integer primary key, percorso_id int not null references pratiche_percorsi(id) on delete cascade,
  nome text not null, colore text not null default 'blu', conta int not null default 1, prob int not null default 50,
  ordine int not null default 0);
create index if not exists pratiche_fasi_percorso on pratiche_fasi(percorso_id, ordine);
create table if not exists pratiche(id integer primary key, percorso_id int not null references pratiche_percorsi(id), fase_id int,
  titolo text not null, contatto_id int, assegnata_a int, valore_cent int, scadenza text, fonte text not null default '',
  note text not null default '', esito text not null default 'aperta', motivo text not null default '',
  creata text not null, aggiornata text not null, chiusa_il text, in_fase_dal text not null, creata_da int);
create index if not exists pratiche_percorso on pratiche(percorso_id, esito);
create index if not exists pratiche_assegnata on pratiche(assegnata_a, esito, scadenza);
create index if not exists pratiche_contatto on pratiche(contatto_id);
create table if not exists pratiche_storia(id integer primary key, pratica_id int not null references pratiche(id) on delete cascade,
  quando text not null, utente_id int, chi text not null default '', tipo text not null, testo text not null default '');
create index if not exists pratiche_storia_pratica on pratiche_storia(pratica_id, id);
create table if not exists pratiche_allegati(id integer primary key, pratica_id int not null references pratiche(id) on delete cascade,
  nome text not null, disco text not null, tipo text not null, dimensione int not null, caricato_da int, creato text not null);
create index if not exists pratiche_allegati_pratica on pratiche_allegati(pratica_id);
""")

innesco("pratica_creata", "Una pratica è stata aperta", ["percorso"])
innesco("pratica_spostata", "Una pratica è passata a un'altra fase", ["fase"])
innesco("pratica_chiusa", "Una pratica è stata chiusa", ["esito"])

NON_C_E = "Questa pratica non c'è: forse è stata eliminata. Ricarica la pagina."
SENZA_PERCORSO = "Questo percorso non c'è più: ricarica la pagina."


# ---------------------------------------------------------------- attrezzi

def _adesso():
    """L'ora di Roma, senza fuso: un punto solo, che le prove possono sostituire."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Europe/Rome")).replace(tzinfo=None, microsecond=0)
    except Exception:
        return datetime.now().replace(microsecond=0)


def _ora():
    return _adesso().isoformat(timespec="seconds")


def _oggi():
    return _adesso().date().isoformat()


def _json():
    j = request.get_json(silent=True)
    return j if isinstance(j, dict) else {}


def _lungo(j, campo, n):
    """Testo su più righe: si tengono gli a capo, si tolgono i caratteri di controllo."""
    t = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str((j or {}).get(campo) or "")).replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"\n{4,}", "\n\n\n", t).strip()[:n]


def _vero(v):
    return v in (True, 1, "1", "true", "on", "si", "sì")


def _intero(v):
    try:
        if isinstance(v, bool) or isinstance(v, float) and v != int(v):
            return None
        return int(v)
    except (TypeError, ValueError):
        return None


def _data(j, campo):
    """-> (data ISO o None, ok)"""
    s = testo(j, campo, 10)
    if not s:
        return None, True
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
            raise ValueError
        date.fromisoformat(s)
        return s, True
    except ValueError:
        return None, False


def _euro(v):
    """Un importo scritto all'italiana («1.250,50») o come numero -> (centesimi o None, ok)."""
    if v is None or isinstance(v, bool):
        return None, v is None
    if isinstance(v, (int, float)):
        s = repr(v)
    else:
        s = re.sub(r"[\s€]", "", str(v))
        if not s:
            return None, True
        if "," in s:
            s = s.replace(".", "").replace(",", ".")
        elif re.fullmatch(r"\d{1,3}(\.\d{3})+", s):
            s = s.replace(".", "")
    if not re.fullmatch(r"\d{1,11}(\.\d{1,2})?", s):
        return None, False
    intera, _, dec = s.partition(".")
    cent = int(intera) * 100 + int((dec + "00")[:2])
    return (cent, True) if cent <= MAX_CENT else (None, False)


def _soldi(cent):
    """Per i testi della storia e per il CSV: 125050 -> «1.250,50»."""
    if cent is None:
        return ""
    return f"{cent // 100:,}".replace(",", ".") + f",{cent % 100:02d}"


def _team():
    return righe("select id, nome from utenti where ruolo in ('admin','team') and attivo=1 order by nome collate nocase")


def _chi():
    u = g.get("utente") or {}
    return u.get("id"), u.get("nome") or "Automazione"


def _storia(pid, tipo, cosa):
    uid, nome = _chi()
    db().execute("insert into pratiche_storia(pratica_id, quando, utente_id, chi, tipo, testo) values(?,?,?,?,?,?)",
                 (pid, _ora(), uid, nome, tipo, cosa[:2000]))


def _fasi(pid):
    return righe("select id, nome, colore, conta, prob, ordine from pratiche_fasi where percorso_id=? order by ordine, id", (pid,))


def _percorsi():
    pp = righe("select id, nome, descrizione from pratiche_percorsi order by ordine, id")
    aperte = {(r["percorso_id"], r["fase_id"]): r["n"] for r in
              righe("select percorso_id, fase_id, count(*) n from pratiche where esito='aperta' group by percorso_id, fase_id")}
    tutte = {r["percorso_id"]: r["n"] for r in righe("select percorso_id, count(*) n from pratiche group by percorso_id")}
    for p in pp:
        p["fasi"] = _fasi(p["id"])
        for f in p["fasi"]:
            f["aperte"] = aperte.get((p["id"], f["id"]), 0)
        p["pratiche"] = tutte.get(p["id"], 0)
    return pp


def _quadro():
    return dict(percorsi=_percorsi(), team=_team(), colori=COLORI, esiti=ESITI, fonti=FONTI, io=g.utente["id"],
                modelli=[dict(id=k, nome=v[0], descrizione=v[1], fasi=[f[0] for f in v[2]]) for k, v in MODELLI.items()])


DA = ("from pratiche p left join pratiche_fasi f on f.id=p.fase_id left join pratiche_percorsi pe on pe.id=p.percorso_id "
      "left join contatti c on c.id=p.contatto_id left join utenti u on u.id=p.assegnata_a")
CAMPI = ("select p.*, f.nome fase, f.colore, pe.nome percorso, trim(coalesce(c.nome,'') || ' ' || coalesce(c.cognome,'')) contatto, "
         "coalesce(u.nome,'') assegnata_nome, (select count(*) from pratiche_allegati a where a.pratica_id=p.id) allegati ")


def _veste(r):
    """Aggiunge ciò che il frontend non deve calcolare da solo."""
    oggi = _oggi()
    r["scaduta"] = bool(r["esito"] == "aperta" and r["scadenza"] and r["scadenza"] < oggi)
    r["giorni_fase"] = max(0, (_adesso() - datetime.fromisoformat(r["in_fase_dal"])).days) if r["esito"] == "aperta" else None
    return r


def _pratica(pid):
    r = una(f"{CAMPI}{DA} where p.id=?", (pid,))
    return _veste(r) if r else None


def _filtri(a):
    """-> (where, parametri) dai filtri dell'elenco. Tutto con parametri."""
    dove, par = ["1=1"], []
    pid = _intero(a.get("percorso"))
    if pid:
        dove.append("p.percorso_id=?")
        par.append(pid)
    q = testo(a, "q", 80)
    if q:
        k = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        dove.append("(p.titolo like ? escape '\\' or coalesce(c.nome,'') || ' ' || coalesce(c.cognome,'') like ? escape '\\' "
                    "or coalesce(c.cognome,'') || ' ' || coalesce(c.nome,'') like ? escape '\\' or p.fonte like ? escape '\\')")
        par += [k, k, k, k]
    ass = testo(a, "assegnata", 12)
    if ass == "io":
        dove.append("p.assegnata_a=?")
        par.append(g.utente["id"])
    elif ass == "nessuno":
        dove.append("p.assegnata_a is null")
    elif ass.isdigit():
        dove.append("p.assegnata_a=?")
        par.append(int(ass))
    if _vero(a.get("scadute")):
        dove.append("p.esito='aperta' and p.scadenza is not null and p.scadenza<?")
        par.append(_oggi())
    es = testo(a, "esito", 12)
    if es in ESITI:
        dove.append("p.esito=?")
        par.append(es)
    elif es == "chiuse":
        dove.append("p.esito<>'aperta'")
    return " where " + " and ".join(dove), par


def _elenco(a):
    dove, par = _filtri(a)
    return [_veste(r) for r in righe(f"{CAMPI}{DA}{dove} order by {ORDINI.get(testo(a, 'ordine', 12), ORDINI['scadenza'])}", par)]


def _colonne(rr):
    """Conteggio e somma dei valori: per ogni fase (solo le aperte) e per ogni esito di chiusura."""
    fasi, esiti = {}, {e: dict(n=0, valore_cent=0) for e in CHIUSI}
    for r in rr:
        x = fasi.setdefault(str(r["fase_id"] or 0), dict(n=0, valore_cent=0)) if r["esito"] == "aperta" else esiti[r["esito"]]
        x["n"] += 1
        x["valore_cent"] += r["valore_cent"] or 0
    return dict(fasi=fasi, esiti=esiti)


def _scadute_mie():
    return una("select count(*) n from pratiche where esito='aperta' and assegnata_a=? and scadenza is not null and scadenza<?",
               (g.utente["id"], _oggi()))["n"]


# ---------------------------------------------------------------- percorsi e fasi

def _leggi_fasi(lista):
    """-> (lista ripulita, None) oppure (None, frase)."""
    if not isinstance(lista, list) or not lista:
        return None, "Un percorso ha bisogno di almeno una fase: aggiungine una."
    if len(lista) > MAX_FASI:
        return None, f"Un percorso può avere al massimo {MAX_FASI} fasi: toglierne qualcuna lo rende anche più leggibile."
    out, nomi = [], set()
    for x in lista:
        if not isinstance(x, dict):
            return None, "Le fasi non sono scritte nel modo giusto: ricarica la pagina e riprova."
        nome = testo(x, "nome", 40)
        if len(nome) < 2:
            return None, "Ogni fase ha bisogno di un nome di almeno 2 lettere."
        if nome.lower() in nomi:
            return None, f"Due fasi si chiamano «{nome}»: cambia uno dei due nomi."
        nomi.add(nome.lower())
        colore = x.get("colore") or "blu"
        if colore not in COLORI:
            return None, f"Il colore della fase «{nome}» non è tra quelli disponibili: scegline uno dall'elenco."
        prob = _intero(x.get("prob", 50))
        if prob is None or not 0 <= prob <= 100:
            return None, f"La probabilità di buon esito della fase «{nome}» deve essere un numero intero da 0 a 100."
        out.append(dict(id=_intero(x.get("id")), nome=nome, colore=colore, conta=0 if x.get("conta") in (False, 0, "0", "") else 1, prob=prob))
    return out, None


def _crea_percorso(nome, descrizione, fasi):
    d = db()
    n = d.execute("select coalesce(max(ordine),0) from pratiche_percorsi").fetchone()[0]
    pid = d.execute("insert into pratiche_percorsi(nome, descrizione, ordine, creato) values(?,?,?,?)", (nome, descrizione, n + 1, _ora())).lastrowid
    for i, f in enumerate(fasi):
        d.execute("insert into pratiche_fasi(percorso_id, nome, colore, conta, prob, ordine) values(?,?,?,?,?,?)",
                  (pid, f["nome"], f["colore"], f["conta"], f["prob"], i))
    return pid


@bp.route("/api/pratiche/avvio")
@solo_team
def api_avvio():
    return jsonify(n=_scadute_mie())


@bp.route("/api/pratiche/percorsi")
@solo_team
def api_percorsi():
    return jsonify(**_quadro(), n=_scadute_mie())


@bp.route("/api/pratiche/percorsi", methods=["POST"])
@solo_team
def api_percorso_nuovo():
    j = _json()
    nome = testo(j, "nome", 60)
    if len(nome) < 3:
        return errore("Dai un nome al percorso (almeno 3 lettere), per esempio «Vertenza individuale».")
    if una("select 1 from pratiche_percorsi where lower(nome)=lower(?)", (nome,)):
        return errore(f"C'è già un percorso che si chiama «{nome}»: scegli un altro nome.", 409)
    if una("select count(*) n from pratiche_percorsi")["n"] >= MAX_PERCORSI:
        return errore(f"Ci sono già {MAX_PERCORSI} percorsi: elimina quelli che non servono prima di crearne altri.", 409)
    fasi, err = _leggi_fasi(j.get("fasi") or [dict(nome="Da fare", colore="blu", prob=20), dict(nome="In corso", colore="oro", prob=50),
                                              dict(nome="Quasi chiusa", colore="verde", prob=80)])
    if err:
        return errore(err)
    pid = _crea_percorso(nome, _lungo(j, "descrizione", 300), fasi)
    db().commit()
    registro("pratiche: creato un percorso", nome)
    return jsonify(ok=True, id=pid, **_quadro())


@bp.route("/api/pratiche/percorsi/pronti", methods=["POST"])
@solo_team
def api_percorsi_pronti():
    """Crea i percorsi già pronti scelti (tutti, se non si dice quali). Quelli che esistono già con lo stesso nome si saltano."""
    j = _json()
    quali = j.get("modelli") if isinstance(j.get("modelli"), list) and j.get("modelli") else list(MODELLI)
    if any(k not in MODELLI for k in quali):
        return errore("Questo percorso già pronto non esiste: ricarica la pagina e scegli dall'elenco.")
    creati = []
    for k in dict.fromkeys(quali):
        nome, descr, fasi = MODELLI[k]
        if una("select 1 from pratiche_percorsi where lower(nome)=lower(?)", (nome,)):
            continue
        if una("select count(*) n from pratiche_percorsi")["n"] >= MAX_PERCORSI:
            break
        _crea_percorso(nome, descr, [dict(nome=n, colore=c, conta=1, prob=p) for n, c, p in fasi])
        creati.append(nome)
    db().commit()
    if creati:
        registro("pratiche: creati i percorsi già pronti", ", ".join(creati))
    return jsonify(ok=True, creati=creati, **_quadro())


@bp.route("/api/pratiche/percorsi/<int:pid>", methods=["POST"])
@solo_team
def api_percorso_salva(pid):
    """Nome, descrizione e fasi. Le fasi arrivano tutte, nell'ordine voluto: quelle che mancano vengono tolte."""
    p = una("select * from pratiche_percorsi where id=?", (pid,))
    if not p:
        return errore(SENZA_PERCORSO, 404)
    j, d = _json(), db()
    nome = testo(j, "nome", 60) if "nome" in j else p["nome"]
    if len(nome) < 3:
        return errore("Il nome del percorso deve avere almeno 3 lettere.")
    if una("select 1 from pratiche_percorsi where lower(nome)=lower(?) and id<>?", (nome, pid)):
        return errore(f"C'è già un altro percorso che si chiama «{nome}»: scegli un altro nome.", 409)
    descr = _lungo(j, "descrizione", 300) if "descrizione" in j else p["descrizione"]
    if "fasi" in j:
        fasi, err = _leggi_fasi(j["fasi"])
        if err:
            return errore(err)
        vecchie = {f["id"]: f for f in _fasi(pid)}
        if any(f["id"] is not None and f["id"] not in vecchie for f in fasi) or len({f["id"] for f in fasi if f["id"]}) != len([f for f in fasi if f["id"]]):
            return errore("Qualche fase è cambiata nel frattempo: ricarica la pagina e rifai la modifica.", 409)
        tolte = [v for k, v in vecchie.items() if k not in {f["id"] for f in fasi}]
        for v in tolte:
            n = una("select count(*) n from pratiche where fase_id=? and esito='aperta'", (v["id"],))["n"]
            if n:
                return errore(f"Nella fase «{v['nome']}» ci {'è una pratica aperta' if n == 1 else f'sono {n} pratiche aperte'}: "
                              "spostale in un'altra fase e poi togli questa.", 409)
        for v in tolte:
            d.execute("update pratiche set fase_id=null where fase_id=?", (v["id"],))   # restano solo pratiche chiuse: la fase è scritta nella storia
            d.execute("delete from pratiche_fasi where id=?", (v["id"],))
        for i, f in enumerate(fasi):
            if f["id"]:
                d.execute("update pratiche_fasi set nome=?, colore=?, conta=?, prob=?, ordine=? where id=?",
                          (f["nome"], f["colore"], f["conta"], f["prob"], i, f["id"]))
            else:
                d.execute("insert into pratiche_fasi(percorso_id, nome, colore, conta, prob, ordine) values(?,?,?,?,?,?)",
                          (pid, f["nome"], f["colore"], f["conta"], f["prob"], i))
    d.execute("update pratiche_percorsi set nome=?, descrizione=? where id=?", (nome, descr, pid))
    d.commit()
    registro("pratiche: modificato un percorso", nome)
    return jsonify(ok=True, **_quadro())


@bp.route("/api/pratiche/percorsi/<int:pid>", methods=["DELETE"])
@solo_team
def api_percorso_elimina(pid):
    p = una("select * from pratiche_percorsi where id=?", (pid,))
    if not p:
        return errore(SENZA_PERCORSO, 404)
    n = una("select count(*) n from pratiche where percorso_id=?", (pid,))["n"]
    if n:
        return errore(f"Nel percorso «{p['nome']}» ci {'è ancora una pratica' if n == 1 else f'sono ancora {n} pratiche'} (anche chiuse): "
                      "un percorso si elimina solo quando è vuoto, così non si perde nessuna storia.", 409)
    db().execute("delete from pratiche_percorsi where id=?", (pid,))
    db().commit()
    registro("pratiche: eliminato un percorso", p["nome"])
    return jsonify(ok=True, **_quadro())


# ---------------------------------------------------------------- pratiche: elenco, creazione, scheda

@bp.route("/api/pratiche")
@solo_team
def api_elenco():
    rr = _elenco(request.args)
    return jsonify(pratiche=rr, colonne=_colonne(rr), oggi=_oggi(), n=_scadute_mie())


def _leggi_campi(j, p=None):
    """Controlla i campi che si possono scrivere a mano. -> (dict dei soli campi presenti, None) oppure (None, frase)."""
    out = {}
    if "titolo" in j or p is None:
        out["titolo"] = testo(j, "titolo", 120)
        if len(out["titolo"]) < 3:
            return None, "Scrivi un titolo di almeno 3 lettere, per esempio «Ricalcolo straordinari 2025»."
    if "contatto_id" in j:
        cid = _intero(j["contatto_id"]) if j["contatto_id"] not in ("", None) else None
        if j["contatto_id"] not in ("", None) and (cid is None or not una("select 1 from contatti where id=?", (cid,))):
            return None, "Il contatto scelto non c'è più: cercalo di nuovo oppure lascia la pratica senza contatto."
        out["contatto_id"] = cid
    if "assegnata_a" in j:
        uid = _intero(j["assegnata_a"]) if j["assegnata_a"] not in ("", None) else None
        if j["assegnata_a"] not in ("", None) and (uid is None or uid not in {u["id"] for u in _team()}):
            return None, "La pratica si può assegnare solo a una persona del team ancora attiva: scegline una dall'elenco."
        out["assegnata_a"] = uid
    if "valore" in j:
        cent, ok = _euro(j["valore"])
        if not ok:
            return None, "Il valore deve essere un importo in euro, per esempio 1.250,50. Se non c'è un valore, lascia vuoto."
        out["valore_cent"] = cent
    if "scadenza" in j:
        s, ok = _data(j, "scadenza")
        if not ok:
            return None, "La scadenza non è una data valida: sceglila dal calendario oppure lasciala vuota."
        out["scadenza"] = s
    if "fonte" in j:
        out["fonte"] = testo(j, "fonte", 60)
    if "note" in j:
        out["note"] = _lungo(j, "note", 4000)
    return out, None


def _crea(percorso_id, fase, campi):
    """Scrive la pratica e la prima riga di storia (senza commit). -> id"""
    adesso = _ora()
    uid, _ = _chi()
    nomi = ["percorso_id", "fase_id", "creata", "aggiornata", "in_fase_dal", "creata_da"] + list(campi)
    pid = db().execute(f"insert into pratiche({', '.join(nomi)}) values({', '.join('?' * len(nomi))})",
                       [percorso_id, fase["id"], adesso, adesso, adesso, uid] + list(campi.values())).lastrowid
    _storia(pid, "creata", f"Pratica aperta nella fase «{fase['nome']}»")
    return pid


@bp.route("/api/pratiche", methods=["POST"])
@solo_team
def api_nuova():
    j = _json()
    pe = una("select * from pratiche_percorsi where id=?", (_intero(j.get("percorso_id")),))
    if not pe:
        return errore("Scegli il percorso in cui aprire la pratica. Se non ce ne sono, creane uno dalla scheda «Percorsi».")
    fasi = _fasi(pe["id"])
    fase = next((f for f in fasi if f["id"] == _intero(j.get("fase_id"))), None) if j.get("fase_id") not in ("", None) else (fasi[0] if fasi else None)
    if not fase:
        return errore("La fase scelta non fa parte di questo percorso: ricarica la pagina e scegli di nuovo.")
    campi, err = _leggi_campi(j)
    if err:
        return errore(err)
    pid = _crea(pe["id"], fase, campi)
    db().commit()
    evento("pratica_creata", campi.get("contatto_id"), pratica_id=pid, percorso=pe["nome"], fase=fase["nome"])
    return jsonify(ok=True, id=pid, pratica=_pratica(pid))


def _scheda(pid):
    p = _pratica(pid)
    return dict(pratica=p, storia=righe("select id, quando, chi, tipo, testo from pratiche_storia where pratica_id=? order by id desc", (pid,)),
                allegati=righe("select id, nome, tipo, dimensione, creato from pratiche_allegati where pratica_id=? order by id", (pid,)))


@bp.route("/api/pratiche/<int:pid>")
@solo_team
def api_pratica(pid):
    if not una("select 1 from pratiche where id=?", (pid,)):
        return errore(NON_C_E, 404)
    return jsonify(**_scheda(pid))


@bp.route("/api/pratiche/<int:pid>", methods=["POST"])
@solo_team
def api_modifica(pid):
    p = _pratica(pid)
    if not p:
        return errore(NON_C_E, 404)
    campi, err = _leggi_campi(_json(), p)
    if err:
        return errore(err)
    cambi = {k: v for k, v in campi.items() if v != p[k]}
    if cambi:
        cosa = []
        if "titolo" in cambi:
            cosa.append(f"titolo: «{cambi['titolo']}»")
        if "contatto_id" in cambi:
            c = cambi["contatto_id"] and una("select trim(nome || ' ' || cognome) n from contatti where id=?", (cambi["contatto_id"],))
            cosa.append(f"contatto: {c['n'] or 'senza nome'}" if c else "contatto tolto")
        if "assegnata_a" in cambi:
            u = cambi["assegnata_a"] and una("select nome from utenti where id=?", (cambi["assegnata_a"],))
            cosa.append(f"assegnata a {u['nome']}" if u else "non più assegnata")
        if "valore_cent" in cambi:
            cosa.append(f"valore: {_soldi(cambi['valore_cent'])} €" if cambi["valore_cent"] is not None else "valore tolto")
        if "scadenza" in cambi:
            cosa.append(f"scadenza: {cambi['scadenza'][8:]}/{cambi['scadenza'][5:7]}/{cambi['scadenza'][:4]}" if cambi["scadenza"] else "scadenza tolta")
        if "fonte" in cambi:
            cosa.append(f"fonte: {cambi['fonte'] or 'tolta'}")
        if "note" in cambi:
            cosa.append("note aggiornate")
        db().execute(f"update pratiche set {', '.join(k + '=?' for k in cambi)}, aggiornata=? where id=?", list(cambi.values()) + [_ora(), pid])
        _storia(pid, "modifica", "Modificata — " + "; ".join(cosa))
        db().commit()
    return jsonify(ok=True, cambiati=sorted(cambi), **_scheda(pid))


@bp.route("/api/pratiche/<int:pid>/nota", methods=["POST"])
@solo_team
def api_nota(pid):
    if not una("select 1 from pratiche where id=?", (pid,)):
        return errore(NON_C_E, 404)
    t = _lungo(_json(), "testo", 2000)
    if len(t) < 2:
        return errore("Scrivi la nota prima di aggiungerla.")
    _storia(pid, "nota", t)
    db().execute("update pratiche set aggiornata=? where id=?", (_ora(), pid))
    db().commit()
    return jsonify(ok=True, **_scheda(pid))


# ---------------------------------------------------------------- spostare, chiudere, riaprire (una o tante)

def _sposta(p, fase):
    """Senza commit. -> dati dell'evento da lanciare dopo il commit, oppure None se non c'è niente da spostare."""
    riapre = p["esito"] != "aperta"
    if not riapre and p["fase_id"] == fase["id"]:
        return None
    adesso = _ora()
    db().execute("update pratiche set fase_id=?, esito='aperta', motivo='', chiusa_il=null, in_fase_dal=?, aggiornata=? where id=?",
                 (fase["id"], adesso, adesso, p["id"]))
    if riapre:
        _storia(p["id"], "riaperta", f"Riaperta (era {ESITI[p['esito']].lower()}) nella fase «{fase['nome']}»")
        if p["fase_id"] == fase["id"]:
            return None
    else:
        _storia(p["id"], "spostata", f"Da «{p['fase'] or 'fase tolta'}» a «{fase['nome']}»")
    return ("pratica_spostata", p["contatto_id"], dict(pratica_id=p["id"], percorso=p["percorso"], fase=fase["nome"], da=p["fase"] or ""))


def _chiudi(p, esito, motivo):
    if p["esito"] == esito:
        return None
    adesso = _ora()
    db().execute("update pratiche set esito=?, motivo=?, chiusa_il=?, aggiornata=? where id=?", (esito, motivo, adesso, adesso, p["id"]))
    _storia(p["id"], "chiusa", f"Chiusa come {ESITI[esito].lower()}" + (f" — {motivo}" if motivo else ""))
    return ("pratica_chiusa", p["contatto_id"], dict(pratica_id=p["id"], percorso=p["percorso"], fase=p["fase"] or "", esito=esito))


def _leggi_chiusura(j):
    esito = j.get("esito")
    if esito not in CHIUSI:
        return None, None, "Scegli come si è chiusa la pratica: vinta, persa oppure abbandonata."
    motivo = _lungo(j, "motivo", 500)
    if esito != "vinta" and len(motivo) < 3:
        return None, None, f"Scrivi in due parole perché la pratica è {ESITI[esito].lower()}: serve a capire, col tempo, che cosa non funziona."
    return esito, motivo, None


def _lancia(eventi):
    for nome, cid, dati in eventi:
        evento(nome, cid, **dati)


@bp.route("/api/pratiche/<int:pid>/sposta", methods=["POST"])
@solo_team
def api_sposta(pid):
    p = _pratica(pid)
    if not p:
        return errore(NON_C_E, 404)
    fase = una("select * from pratiche_fasi where id=? and percorso_id=?", (_intero(_json().get("fase_id")), p["percorso_id"]))
    if not fase:
        return errore("Questa fase non fa parte del percorso della pratica: ricarica la pagina e riprova.")
    era_chiusa = p["esito"] != "aperta"
    ev = _sposta(p, fase)
    db().commit()
    _lancia([ev] if ev else [])
    return jsonify(ok=True, spostata=bool(ev), riaperta=era_chiusa, pratica=_pratica(pid))


@bp.route("/api/pratiche/<int:pid>/chiudi", methods=["POST"])
@solo_team
def api_chiudi(pid):
    p = _pratica(pid)
    if not p:
        return errore(NON_C_E, 404)
    esito, motivo, err = _leggi_chiusura(_json())
    if err:
        return errore(err)
    if p["esito"] == esito:
        return errore(f"Questa pratica è già chiusa come {ESITI[esito].lower()}.", 409)
    ev = _chiudi(p, esito, motivo)
    db().commit()
    _lancia([ev])
    return jsonify(ok=True, pratica=_pratica(pid))


@bp.route("/api/pratiche/<int:pid>/riapri", methods=["POST"])
@solo_team
def api_riapri(pid):
    p = _pratica(pid)
    if not p:
        return errore(NON_C_E, 404)
    if p["esito"] == "aperta":
        return errore("Questa pratica è già aperta.", 409)
    fasi = _fasi(p["percorso_id"])
    fase = next((f for f in fasi if f["id"] == p["fase_id"]), fasi[0] if fasi else None)
    if not fase:
        return errore("Il percorso non ha più fasi: aggiungine una dalla scheda «Percorsi» e riprova.", 409)
    ev = _sposta(p, fase)
    db().commit()
    _lancia([ev] if ev else [])
    return jsonify(ok=True, pratica=_pratica(pid))


@bp.route("/api/pratiche/blocco", methods=["POST"])
@solo_team
def api_blocco():
    """Una stessa azione su tante pratiche: sposta in una fase, assegna, chiudi. Prima si controlla tutto, poi si scrive."""
    j = _json()
    ids = j.get("ids")
    if not isinstance(ids, list) or not ids or any(_intero(i) is None for i in ids):
        return errore("Scegli almeno una pratica dall'elenco, con la casella a sinistra.")
    ids = list(dict.fromkeys(int(i) for i in ids))
    if len(ids) > MAX_BLOCCO:
        return errore(f"Si possono cambiare al massimo {MAX_BLOCCO} pratiche per volta: scegline meno e ripeti.")
    pp = [_pratica(i) for i in ids]
    if any(p is None for p in pp):
        return errore("Qualcuna delle pratiche scelte non c'è più: ricarica la pagina e scegli di nuovo.", 404)
    az, eventi, fatte = j.get("azione"), [], 0
    if az == "sposta":
        fase = una("select * from pratiche_fasi where id=?", (_intero(j.get("fase_id")),))
        if not fase:
            return errore("Scegli la fase in cui spostare le pratiche.")
        if any(p["percorso_id"] != fase["percorso_id"] for p in pp):
            return errore("Le pratiche scelte non sono tutte nel percorso di questa fase: spostale un percorso per volta.")
        for p in pp:
            era = p["esito"] != "aperta" or p["fase_id"] != fase["id"]
            ev = _sposta(p, fase)
            fatte += 1 if era else 0
            eventi += [ev] if ev else []
    elif az == "assegna":
        uid = _intero(j.get("assegnata_a")) if j.get("assegnata_a") not in ("", None) else None
        u = uid and next((x for x in _team() if x["id"] == uid), None)
        if j.get("assegnata_a") not in ("", None) and not u:
            return errore("Le pratiche si possono assegnare solo a una persona del team ancora attiva: scegline una dall'elenco.")
        for p in pp:
            if p["assegnata_a"] != uid:
                db().execute("update pratiche set assegnata_a=?, aggiornata=? where id=?", (uid, _ora(), p["id"]))
                _storia(p["id"], "modifica", f"Modificata — assegnata a {u['nome']}" if u else "Modificata — non più assegnata")
                fatte += 1
    elif az == "chiudi":
        esito, motivo, err = _leggi_chiusura(j)
        if err:
            return errore(err)
        for p in pp:
            ev = _chiudi(p, esito, motivo)
            if ev:
                fatte += 1
                eventi.append(ev)
    else:
        return errore("Scegli che cosa fare con le pratiche: spostarle, assegnarle oppure chiuderle.")
    db().commit()
    _lancia(eventi)
    return jsonify(ok=True, fatte=fatte, saltate=len(pp) - fatte)


@bp.route("/api/pratiche/<int:pid>", methods=["DELETE"])
@solo_team
def api_elimina(pid):
    p = una("select * from pratiche where id=?", (pid,))
    if not p:
        return errore(NON_C_E, 404)
    dischi = [r["disco"] for r in righe("select disco from pratiche_allegati where pratica_id=?", (pid,))]
    db().execute("delete from pratiche where id=?", (pid,))
    db().commit()
    _cancella_file(dischi)
    registro("pratiche: eliminata una pratica", f"n. {pid}, con {len(dischi)} allegati")
    return jsonify(ok=True)


# ---------------------------------------------------------------- allegati: il tipo si legge dal contenuto, il nome su disco è generato

def _tipo_file(dati):
    if dati[:5] == b"%PDF-":
        return "pdf" if b"%%EOF" in dati[-2048:] else None
    if dati[:3] == b"\xff\xd8\xff" or dati[:8] == b"\x89PNG\r\n\x1a\n":
        try:
            from PIL import Image
            im = Image.open(io.BytesIO(dati))
            formato = im.format
            im.verify()
            return {"JPEG": "jpg", "PNG": "png"}.get(formato)
        except Exception:
            return None
    return None


def _cancella_file(dischi):
    for n in dischi:
        try:
            os.remove(os.path.join(CARTELLA, os.path.basename(n)))
        except OSError:
            pass


@bp.route("/api/pratiche/<int:pid>/allegati", methods=["POST"])
@solo_team
def api_allega(pid):
    if not una("select 1 from pratiche where id=?", (pid,)):
        return errore(NON_C_E, 404)
    f = request.files.get("file")
    if not f or not f.filename:
        return errore("Scegli un file da allegare: un PDF oppure una foto (JPG o PNG).")
    if una("select count(*) n from pratiche_allegati where pratica_id=?", (pid,))["n"] >= MAX_ALLEGATI:
        return errore(f"Questa pratica ha già {MAX_ALLEGATI} allegati: togline uno prima di aggiungerne altri.", 409)
    nome = re.sub(r"[^\w .()\-]", "_", os.path.basename((f.filename or "").replace("\\", "/")))[:80].strip(" .") or "allegato"
    dati = f.read(MAX_FILE + 1)
    if not dati:
        return errore(f"«{nome}» è vuoto: scegli di nuovo il file.")
    if len(dati) > MAX_FILE:
        return errore(f"«{nome}» supera i 10 MB. Se è una foto, rifalla a risoluzione più bassa; se è un PDF lungo, allega solo le pagine che servono.", 413)
    tipo = _tipo_file(dati)
    if not tipo:
        return errore(f"«{nome}» non è un PDF, un JPG o un PNG leggibile. Una foto va salvata come JPG o PNG, un documento come PDF.")
    nome = f"{(nome.rsplit('.', 1)[0] if '.' in nome else nome) or 'allegato'}.{tipo}"
    os.makedirs(CARTELLA, exist_ok=True)
    disco = f"{secrets.token_hex(16)}.{tipo}"
    with open(os.path.join(CARTELLA, disco), "wb") as fh:
        fh.write(dati)
    aid = db().execute("insert into pratiche_allegati(pratica_id, nome, disco, tipo, dimensione, caricato_da, creato) values(?,?,?,?,?,?,?)",
                       (pid, nome, disco, tipo, len(dati), g.utente["id"], _ora())).lastrowid
    _storia(pid, "allegato", f"Allegato aggiunto: {nome}")
    db().execute("update pratiche set aggiornata=? where id=?", (_ora(), pid))
    db().commit()
    return jsonify(ok=True, id=aid, **_scheda(pid))


@bp.route("/api/pratiche/allegati/<int:aid>")
@solo_team
def api_allegato(aid):
    a = una("select * from pratiche_allegati where id=?", (aid,))
    percorso = a and os.path.join(CARTELLA, os.path.basename(a["disco"]))
    if not a or not os.path.isfile(percorso):
        return errore("Questo allegato non c'è più.", 404)
    tipi = {"pdf": "application/pdf", "jpg": "image/jpeg", "png": "image/png"}
    return send_file(percorso, mimetype=tipi.get(a["tipo"], "application/octet-stream"), download_name=a["nome"],
                     as_attachment=request.args.get("scarica") == "1", max_age=0)


@bp.route("/api/pratiche/allegati/<int:aid>", methods=["DELETE"])
@solo_team
def api_allegato_elimina(aid):
    a = una("select * from pratiche_allegati where id=?", (aid,))
    if not a:
        return errore("Questo allegato non c'è più.", 404)
    db().execute("delete from pratiche_allegati where id=?", (aid,))
    _storia(a["pratica_id"], "allegato", f"Allegato tolto: {a['nome']}")
    db().commit()
    _cancella_file([a["disco"]])
    return jsonify(ok=True, **_scheda(a["pratica_id"]))


# ---------------------------------------------------------------- ricerca dei contatti, esportazione

@bp.route("/api/pratiche/contatti")
@solo_team
def api_contatti():
    q = testo(request.args, "q", 60)
    if len(q) < 2:
        return jsonify(contatti=[])
    k = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
    return jsonify(contatti=righe(
        "select id, nome, cognome, coalesce(uo,'') uo, coalesce(email,'') email from contatti where nome || ' ' || cognome like ? escape '\\' "
        "or cognome || ' ' || nome like ? escape '\\' or coalesce(email,'') like ? escape '\\' or coalesce(matricola,'') like ? escape '\\' "
        "order by cognome collate nocase, nome collate nocase limit 12", (k, k, k, k)))


def _cella(v):
    v = "" if v is None else str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


@bp.route("/api/pratiche/esporta.csv")
@solo_team
def api_esporta():
    """L'elenco con gli stessi filtri che si vedono a schermo. Senza le note: restano nella piattaforma."""
    rr = _elenco(request.args)
    b = io.StringIO()
    w = csv.writer(b, delimiter=";", lineterminator="\r\n")
    w.writerow(["Numero", "Titolo", "Percorso", "Fase", "Esito", "Motivo", "Contatto", "Assegnata a", "Valore in euro", "Scadenza",
                "Fonte", "Aperta il", "Chiusa il"])
    for r in rr:
        w.writerow([_cella(x) for x in (r["id"], r["titolo"], r["percorso"], r["fase"] or "", ESITI[r["esito"]], r["motivo"], r["contatto"],
                                        r["assegnata_nome"], _soldi(r["valore_cent"]), r["scadenza"] or "", r["fonte"],
                                        r["creata"].replace("T", " "), (r["chiusa_il"] or "").replace("T", " "))])
    registro("pratiche: esportato l'elenco", f"{len(rr)} righe, senza le note")
    return Response("﻿" + b.getvalue(), mimetype="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="pratiche-{_oggi()}.csv"'})


# ---------------------------------------------------------------- previsioni: solo conti sui dati veri, None dove non ce ne sono

def _mezzo_su(numeratore, divisore):
    """Divisione intera con arrotondamento all'unità più vicina (la metà va in su)."""
    return (2 * numeratore + divisore) // (2 * divisore)


def _previsioni():
    out = []
    for pe in righe("select id, nome, descrizione from pratiche_percorsi order by ordine, id"):
        fasi = _fasi(pe["id"])
        rr = righe("select fase_id, esito, valore_cent, creata, chiusa_il from pratiche where percorso_id=?", (pe["id"],))
        per_fase = {f["id"]: dict(id=f["id"], nome=f["nome"], colore=f["colore"], prob=f["prob"], conta=f["conta"], n=0, con_valore=0,
                                  valore_cent=0, peso=0) for f in fasi}
        escluse = vinte = perse = abbandonate = vinto_cent = 0
        durate = []
        for r in rr:
            if r["esito"] == "aperta":
                f = per_fase.get(r["fase_id"])
                if not f or not f["conta"]:
                    escluse += 1
                if f:
                    f["n"] += 1
                    if r["valore_cent"] is not None:
                        f["con_valore"] += 1
                        f["valore_cent"] += r["valore_cent"]
                        f["peso"] += r["valore_cent"] * f["prob"]
                continue
            vinte += r["esito"] == "vinta"
            perse += r["esito"] == "persa"
            abbandonate += r["esito"] == "abbandonata"
            if r["esito"] == "vinta":
                vinto_cent += r["valore_cent"] or 0
            if r["chiusa_il"]:
                durate.append((datetime.fromisoformat(r["chiusa_il"]) - datetime.fromisoformat(r["creata"])).total_seconds() / 86400)
        contano = [f for f in per_fase.values() if f["conta"]]
        for f in per_fase.values():
            f["pesato_cent"] = _mezzo_su(f["peso"], 100)
        aperte, con_valore = sum(f["n"] for f in contano), sum(f["con_valore"] for f in contano)
        out.append(dict(
            id=pe["id"], nome=pe["nome"], pratiche=len(rr), aperte=aperte, escluse=escluse, con_valore=con_valore,
            valore_cent=sum(f["valore_cent"] for f in contano) if con_valore else None,
            pesato_cent=_mezzo_su(sum(f["peso"] for f in contano), 100) if con_valore else None,
            chiuse=vinte + perse + abbandonate, vinte=vinte, perse=perse, abbandonate=abbandonate,
            vinto_cent=vinto_cent if vinte else None,
            durata_giorni=round(sum(durate) / len(durate), 1) if durate else None,
            tasso=round(100 * vinte / (vinte + perse), 1) if vinte + perse else None,
            fasi=[{k: v for k, v in f.items() if k != "peso"} for f in per_fase.values()]))
    return out


@bp.route("/api/pratiche/previsioni")
@solo_team
def api_previsioni():
    return jsonify(percorsi=_previsioni(), oggi=_oggi())


# ---------------------------------------------------------------- automazioni e cruscotto

def _scelte_percorsi():
    return [(str(p["id"]), p["nome"]) for p in righe("select id, nome from pratiche_percorsi order by ordine, id")]


@azione("apri_pratica", "Apri una pratica", [dict(nome="percorso", etichetta="Percorso", tipo="scelta", scelte=_scelte_percorsi),
                                             dict(nome="titolo", etichetta="Titolo della pratica (puoi scrivere {nome})", tipo="testo")])
def _az_apri(contatto_id, p, _dati):
    pe = una("select * from pratiche_percorsi where id=?", (_intero(p.get("percorso")),))
    fasi = pe and _fasi(pe["id"])
    if not fasi:
        return "percorso non trovato: scegline uno nell'automazione"
    c = contatto_id and una("select trim(nome || ' ' || cognome) n from contatti where id=?", (contatto_id,))
    titolo = testo(p, "titolo", 120).replace("{nome}", (c or {}).get("n") or "").strip() or "Pratica aperta da un'automazione"
    pid = _crea(pe["id"], fasi[0], dict(titolo=titolo[:120], contatto_id=contatto_id if c else None, fonte="Automazione"))
    db().commit()
    evento("pratica_creata", contatto_id if c else None, pratica_id=pid, percorso=pe["nome"], fase=fasi[0]["nome"])
    return f"pratica n. {pid} in «{pe['nome']}»"


@riquadro
def _riquadri():
    if not una("select 1 from pratiche_percorsi"):
        return []
    aperte = una("select count(*) n from pratiche where esito='aperta'")["n"]
    scadute = una("select count(*) n from pratiche where esito='aperta' and scadenza is not null and scadenza<?", (_oggi(),))["n"]
    return [dict(titolo="Pratiche aperte", valore=aperte, nota="vertenze, conciliazioni, tesseramenti in corso", vista="pratiche"),
            dict(titolo="Pratiche scadute", valore=scadute, nota="aperte, con la scadenza già passata", vista="pratiche",
                 tono="attenzione" if scadute else "")]
