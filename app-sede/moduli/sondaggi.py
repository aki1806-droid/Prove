"""Sondaggi: il team li prepara e li apre, i soci votano una volta sola.

Chi ha votato sta in sondaggi_votanti; le risposte stanno in sondaggi_schede e sondaggi_risposte.
In un sondaggio anonimo la scheda non porta né la persona né l'ora, e schede e risposte hanno numeri
estratti a caso: dall'ordine delle righe non si risale a chi ha votato per primo o per ultimo.
"""
import csv
import io
import json
import secrets
import sqlite3
from datetime import datetime, timedelta

from flask import Blueprint, Response, g, jsonify, request

from nucleo import accesso, db, errore, evento, innesco, oggi, ora, registro, righe, riquadro, schema, solo_team, testo, una

bp = Blueprint("sondaggi", __name__)

schema("""
create table if not exists sondaggi(id integer primary key, titolo text not null, descrizione text not null default '',
  chiusura text, anonimo int not null default 1, mostra_risultati int not null default 0, stato text not null default 'bozza',
  creato text not null, creato_da text, aperto_il text, chiuso_il text);
create table if not exists sondaggi_domande(id integer primary key, sondaggio_id int not null references sondaggi(id) on delete cascade,
  ordine int not null, testo text not null, tipo text not null, opzioni text not null default '[]', obbligatoria int not null default 1);
create index if not exists sondaggi_domande_s on sondaggi_domande(sondaggio_id, ordine);
create table if not exists sondaggi_votanti(sondaggio_id int not null references sondaggi(id) on delete cascade,
  utente_id int not null, quando text not null, primary key(sondaggio_id, utente_id));
create table if not exists sondaggi_schede(id integer primary key, sondaggio_id int not null references sondaggi(id) on delete cascade,
  utente_id int);
create index if not exists sondaggi_schede_s on sondaggi_schede(sondaggio_id);
create table if not exists sondaggi_risposte(id integer primary key, scheda_id int not null references sondaggi_schede(id) on delete cascade,
  domanda_id int not null, valore text not null);
create index if not exists sondaggi_risposte_d on sondaggi_risposte(domanda_id);
""")

innesco("sondaggio_votato", "Un socio ha votato un sondaggio", ["sondaggio_id"])

TIPI = {"singola": "Una sola risposta", "multipla": "Più risposte", "scala": "Voto da 1 a 5", "testo": "Risposta scritta"}


# ---------------------------------------------------------------- attrezzi

def _vero(v):
    return v in (True, 1, "1", "true", "on", "si")


def _scadenze():
    """Chiude da solo i sondaggi aperti la cui data di chiusura è passata (l'ultimo giorno si vota ancora)."""
    if db().execute("update sondaggi set stato='chiuso', chiuso_il=? where stato='aperto' and chiusura is not null and chiusura<>'' and chiusura<?",
                    (ora(), oggi())).rowcount:
        db().commit()


def _data(v):
    v = str(v or "").strip()[:10]
    if not v:
        return "", None
    try:
        datetime.strptime(v, "%Y-%m-%d")
    except ValueError:
        return None, "La data di chiusura non è valida: sceglila dal calendario."
    return v, None


def _leggi_domande(j):
    out = []
    grezze = j.get("domande")
    for d in (grezze if isinstance(grezze, list) else [])[:40]:
        if not isinstance(d, dict):
            continue
        t, tipo, opz = testo(d, "testo", 300), d.get("tipo"), []
        if not t:
            return None, "C'è una domanda senza testo: scrivila oppure toglila."
        if tipo not in TIPI:
            return None, f"Scegli il tipo di risposta per la domanda «{t}»."
        if tipo in ("singola", "multipla"):
            for o in (d.get("opzioni") if isinstance(d.get("opzioni"), list) else [])[:20]:
                o = testo({"o": o}, "o", 120)
                if o and o not in opz:
                    opz.append(o)
            if len(opz) < 2:
                return None, f"La domanda «{t}» ha bisogno di almeno due risposte possibili, una per riga."
        out.append(dict(testo=t, tipo=tipo, opzioni=opz, obbligatoria=1 if _vero(d.get("obbligatoria", True)) else 0))
    return out, None


def _domande(sid):
    dd = righe("select id, testo, tipo, opzioni, obbligatoria from sondaggi_domande where sondaggio_id=? order by ordine, id", (sid,))
    for d in dd:
        d["opzioni"], d["obbligatoria"] = json.loads(d["opzioni"] or "[]"), bool(d["obbligatoria"])
    return dd


def _soci():
    return una("select count(*) n from utenti where ruolo='socio' and attivo=1")["n"]


def _votato(sid):
    return bool(una("select 1 from sondaggi_votanti where sondaggio_id=? and utente_id=?", (sid, g.utente["id"])))


def _scheda(s, domande=False):
    """Un sondaggio come lo vede chi è entrato: il team con i numeri, il socio con ciò che lo riguarda."""
    v = dict(id=s["id"], titolo=s["titolo"], descrizione=s["descrizione"], chiusura=s["chiusura"] or "", anonimo=bool(s["anonimo"]),
             mostra_risultati=bool(s["mostra_risultati"]), stato=s["stato"],
             n_domande=una("select count(*) n from sondaggi_domande where sondaggio_id=?", (s["id"],))["n"])
    if g.team:
        v.update(creato=s["creato"], aperto_il=s["aperto_il"], chiuso_il=s["chiuso_il"], soci=_soci(),
                 voti=una("select count(*) n from sondaggi_votanti where sondaggio_id=?", (s["id"],))["n"])
    else:
        v["votato"] = _votato(s["id"])
        v["vede_risultati"] = v["votato"] and v["mostra_risultati"]
    if domande:
        v["domande"] = _domande(s["id"])
    return v


def _risultati(s, con_testi):
    """Numeri per domanda. I testi liberi escono solo per il team, in ordine casuale."""
    sid, out = s["id"], []
    for d in _domande(sid):
        rr = righe("select r.scheda_id, r.valore from sondaggi_risposte r join sondaggi_schede k on k.id=r.scheda_id "
                   "where k.sondaggio_id=? and r.domanda_id=? order by r.id", (sid, d["id"]))
        n = len({r["scheda_id"] for r in rr})
        x = dict(id=d["id"], testo=d["testo"], tipo=d["tipo"], risposte=n)
        if d["tipo"] in ("singola", "multipla", "scala"):
            etichette = d["opzioni"] if d["tipo"] != "scala" else ["1", "2", "3", "4", "5"]
            base = 0 if d["tipo"] != "scala" else 1
            conta = [0] * len(etichette)
            for r in rr:
                try:
                    conta[int(r["valore"]) - base] += 1
                except (ValueError, IndexError):
                    pass
            x["opzioni"] = [dict(testo=e, n=c, perc=round(100 * c / n) if n else 0) for e, c in zip(etichette, conta)]
            if d["tipo"] == "scala":
                x["media"] = round(sum((i + 1) * c for i, c in enumerate(conta)) / n, 1) if n else None
        elif con_testi:
            x["testi"] = [r["valore"] for r in rr]
        out.append(x)
    voti = una("select count(*) n from sondaggi_votanti where sondaggio_id=?", (sid,))["n"]
    return dict(voti=voti, soci=_soci(), domande=out)


# ---------------------------------------------------------------- elenco, creazione, modifica

@bp.route("/api/sondaggi", methods=["GET", "POST"])
@accesso
def api_sondaggi():
    _scadenze()
    if request.method == "POST":
        if not g.team:
            return errore("I sondaggi li prepara solo il team.", 403)
        j = request.get_json(silent=True) or {}
        titolo, descr = testo(j, "titolo", 140), testo(j, "descrizione", 1500)
        chiusura, err = _data(j.get("chiusura"))
        if err:
            return errore(err)
        if len(titolo) < 3:
            return errore("Dai un titolo al sondaggio (almeno tre lettere).")
        d, vecchio = db(), None
        if j.get("id"):
            vecchio = una("select * from sondaggi where id=?", (j["id"],))
            if not vecchio:
                return errore("Questo sondaggio non esiste più: torna all'elenco.", 404)
        bozza = not vecchio or vecchio["stato"] == "bozza"
        domande = None
        if bozza:
            domande, err = _leggi_domande(j)
            if err:
                return errore(err)
        if vecchio:
            d.execute("update sondaggi set titolo=?, descrizione=?, chiusura=?, mostra_risultati=? where id=?",
                      (titolo, descr, chiusura, 1 if _vero(j.get("mostra_risultati")) else 0, vecchio["id"]))
            sid = vecchio["id"]
            if bozza:  # anonimato e domande si decidono prima di aprire: dopo, chi ha già votato si è fidato di quelle regole
                d.execute("update sondaggi set anonimo=? where id=?", (1 if _vero(j.get("anonimo")) else 0, sid))
        else:
            sid = d.execute("insert into sondaggi(titolo, descrizione, chiusura, anonimo, mostra_risultati, creato, creato_da) values(?,?,?,?,?,?,?)",
                            (titolo, descr, chiusura, 1 if _vero(j.get("anonimo")) else 0, 1 if _vero(j.get("mostra_risultati")) else 0,
                             ora(), g.utente["nome"])).lastrowid
        if bozza:
            d.execute("delete from sondaggi_domande where sondaggio_id=?", (sid,))
            for i, x in enumerate(domande):
                d.execute("insert into sondaggi_domande(sondaggio_id, ordine, testo, tipo, opzioni, obbligatoria) values(?,?,?,?,?,?)",
                          (sid, i, x["testo"], x["tipo"], json.dumps(x["opzioni"], ensure_ascii=False), x["obbligatoria"]))
        d.commit()
        registro("sondaggi: salvato", titolo)
        return jsonify(sondaggio=_scheda(una("select * from sondaggi where id=?", (sid,)), domande=True))
    if g.team:
        tutti = righe("select * from sondaggi order by case stato when 'aperto' then 0 when 'bozza' then 1 else 2 end, id desc")
    else:
        tutti = righe("select s.* from sondaggi s where s.stato='aperto' or (s.stato='chiuso' and exists("
                      "select 1 from sondaggi_votanti v where v.sondaggio_id=s.id and v.utente_id=?)) "
                      "order by case s.stato when 'aperto' then 0 else 1 end, s.id desc", (g.utente["id"],))
    return jsonify(sondaggi=[_scheda(s) for s in tutti], oggi=oggi())


@bp.route("/api/sondaggi/conto")
@accesso
def api_conto():
    """Per i soci: quanti sondaggi aperti aspettano ancora il loro voto."""
    _scadenze()
    if g.team:
        return jsonify(da_votare=0)
    n = una("select count(*) n from sondaggi s where s.stato='aperto' and not exists("
            "select 1 from sondaggi_votanti v where v.sondaggio_id=s.id and v.utente_id=?)", (g.utente["id"],))["n"]
    return jsonify(da_votare=n)


def _trova(sid):
    """-> (sondaggio, None) oppure (None, risposta d'errore). Un socio non vede bozze né sondaggi chiusi che non ha votato."""
    _scadenze()
    s = una("select * from sondaggi where id=?", (sid,))
    if not s or (not g.team and (s["stato"] == "bozza" or (s["stato"] == "chiuso" and not _votato(sid)))):
        return None, errore("Questo sondaggio non è disponibile: forse è stato chiuso.", 404)
    return s, None


@bp.route("/api/sondaggi/<int:sid>", methods=["GET", "DELETE"])
@accesso
def api_sondaggio(sid):
    s, err = _trova(sid)
    if err:
        return err
    if request.method == "DELETE":
        if not g.team:
            return errore("I sondaggi li elimina solo il team.", 403)
        db().execute("delete from sondaggi where id=?", (sid,))  # domande, votanti, schede e risposte seguono (on delete cascade)
        db().commit()
        registro("sondaggi: eliminato", s["titolo"])
        return jsonify(ok=True)
    v = _scheda(s, domande=g.team or s["stato"] == "aperto")
    if not g.team and v["votato"]:
        v.pop("domande", None)
    return jsonify(sondaggio=v)


@bp.route("/api/sondaggi/<int:sid>/stato", methods=["POST"])
@solo_team
def api_stato(sid):
    s, err = _trova(sid)
    if err:
        return err
    nuovo = (request.get_json(silent=True) or {}).get("stato")
    if nuovo == "aperto" and s["stato"] in ("bozza", "chiuso"):
        if not _domande(sid):
            return errore("Aggiungi almeno una domanda prima di aprire il sondaggio.")
        if s["chiusura"] and s["chiusura"] < oggi():
            return errore("La data di chiusura è già passata: spostala in avanti o toglila, poi apri il sondaggio.")
        db().execute("update sondaggi set stato='aperto', aperto_il=coalesce(aperto_il, ?), chiuso_il=null where id=?", (ora(), sid))
    elif nuovo == "chiuso" and s["stato"] == "aperto":
        db().execute("update sondaggi set stato='chiuso', chiuso_il=? where id=?", (ora(), sid))
    else:
        return errore("Questo passaggio non si può fare: un sondaggio va da bozza ad aperto e da aperto a chiuso.")
    db().commit()
    registro("sondaggi: " + nuovo, s["titolo"])
    return jsonify(sondaggio=_scheda(una("select * from sondaggi where id=?", (sid,)), domande=True))


@bp.route("/api/sondaggi/<int:sid>/duplica", methods=["POST"])
@solo_team
def api_duplica(sid):
    s, err = _trova(sid)
    if err:
        return err
    d = db()
    nid = d.execute("insert into sondaggi(titolo, descrizione, anonimo, mostra_risultati, creato, creato_da) values(?,?,?,?,?,?)",
                    ((s["titolo"] + " (copia)")[:140], s["descrizione"], s["anonimo"], s["mostra_risultati"], ora(), g.utente["nome"])).lastrowid
    d.execute("insert into sondaggi_domande(sondaggio_id, ordine, testo, tipo, opzioni, obbligatoria) "
              "select ?, ordine, testo, tipo, opzioni, obbligatoria from sondaggi_domande where sondaggio_id=? order by ordine, id", (nid, sid))
    d.commit()
    return jsonify(sondaggio=_scheda(una("select * from sondaggi where id=?", (nid,)), domande=True))


# ---------------------------------------------------------------- voto

@bp.route("/api/sondaggi/<int:sid>/voto", methods=["POST"])
@accesso
def api_voto(sid):
    s, err = _trova(sid)
    if err:
        return err
    if g.utente["ruolo"] != "socio":
        return errore("Votano i soci: dal profilo del team puoi vedere l'anteprima e i risultati.", 403)
    if s["stato"] != "aperto":
        return errore("Questo sondaggio è chiuso: non si può più votare.")
    if _votato(sid):
        return errore("Hai già votato questo sondaggio: si vota una volta sola.", 409)
    date_ = (request.get_json(silent=True) or {}).get("risposte")
    date_ = date_ if isinstance(date_, dict) else {}
    valori = []
    for d in _domande(sid):
        v = date_.get(str(d["id"]))
        try:
            if d["tipo"] == "singola":
                vv = [] if v in (None, "") else [int(v)]
                if any(not 0 <= x < len(d["opzioni"]) for x in vv):
                    raise ValueError
            elif d["tipo"] == "multipla":
                vv = sorted({int(x) for x in (v if isinstance(v, list) else [])})
                if any(not 0 <= x < len(d["opzioni"]) for x in vv):
                    raise ValueError
            elif d["tipo"] == "scala":
                vv = [] if v in (None, "") else [int(v)]
                if any(not 1 <= x <= 5 for x in vv):
                    raise ValueError
            else:
                t = testo({"t": v if isinstance(v, str) else ""}, "t", 2000)
                vv = [t] if t else []
        except (TypeError, ValueError):
            return errore(f"La risposta a «{d['testo']}» non è valida: ricarica la pagina e riprova.")
        if d["obbligatoria"] and not vv:
            return errore(f"Manca la risposta a «{d['testo']}».")
        valori += [(d["id"], str(x)) for x in vv]
    if not valori:
        return errore("Rispondi ad almeno una domanda prima di inviare.")
    c = db()
    try:
        c.execute("insert into sondaggi_votanti values(?,?,?)", (sid, g.utente["id"], ora()))
    except sqlite3.IntegrityError:  # due invii nello stesso istante: vale il primo
        c.rollback()
        return errore("Hai già votato questo sondaggio: si vota una volta sola.", 409)
    scheda = secrets.randbits(62)
    c.execute("insert into sondaggi_schede(id, sondaggio_id, utente_id) values(?,?,?)", (scheda, sid, None if s["anonimo"] else g.utente["id"]))
    for did, val in valori:
        c.execute("insert into sondaggi_risposte(id, scheda_id, domanda_id, valore) values(?,?,?,?)", (secrets.randbits(62), scheda, did, val))
    c.commit()
    # l'evento dice solo che la persona ha votato, mai che cosa ha risposto
    evento("sondaggio_votato", g.utente["contatto_id"], sondaggio_id=sid, sondaggio=s["titolo"])
    return jsonify(ok=True, sondaggio=_scheda(una("select * from sondaggi where id=?", (sid,))))


# ---------------------------------------------------------------- risultati

@bp.route("/api/sondaggi/<int:sid>/risultati")
@accesso
def api_risultati(sid):
    s, err = _trova(sid)
    if err:
        return err
    if not g.team and not (_votato(sid) and s["mostra_risultati"]):
        return errore("I risultati di questo sondaggio li vede solo il team.", 403)
    r = _risultati(s, con_testi=g.team)
    if not g.team:
        r.pop("soci", None)
    return jsonify(risultati=r, sondaggio=_scheda(s))


def _cella(v):
    """Un foglio di calcolo non deve scambiare una risposta per una formula."""
    v = str(v)
    return "'" + v if v[:1] in "=+-@\t\r" else v


@bp.route("/api/sondaggi/<int:sid>/csv")
@solo_team
def api_csv(sid):
    s, err = _trova(sid)
    if err:
        return err
    dd = _domande(sid)
    fuori = io.StringIO()
    w = csv.writer(fuori, delimiter=";")
    w.writerow(([] if s["anonimo"] else ["Nome", "Votato il"]) + [_cella(d["testo"]) for d in dd])
    schede = righe("select k.id, u.nome, v.quando from sondaggi_schede k left join utenti u on u.id=k.utente_id "
                   "left join sondaggi_votanti v on v.sondaggio_id=k.sondaggio_id and v.utente_id=k.utente_id "
                   "where k.sondaggio_id=? order by k.id", (sid,))
    per_scheda = {}
    for r in righe("select r.scheda_id, r.domanda_id, r.valore from sondaggi_risposte r join sondaggi_schede k on k.id=r.scheda_id "
                   "where k.sondaggio_id=? order by r.valore", (sid,)):
        per_scheda.setdefault(r["scheda_id"], {}).setdefault(r["domanda_id"], []).append(r["valore"])
    for k in schede:
        riga = [] if s["anonimo"] else [_cella(k["nome"] or ""), (k["quando"] or "").replace("T", " ")]
        for d in dd:
            vv = per_scheda.get(k["id"], {}).get(d["id"], [])
            if d["tipo"] in ("singola", "multipla"):
                vv = [d["opzioni"][int(x)] for x in vv if x.isdigit() and int(x) < len(d["opzioni"])]
            riga.append(_cella(" | ".join(vv)))
        w.writerow(riga)
    registro("sondaggi: scaricati i risultati", s["titolo"])
    return Response("﻿" + fuori.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="sondaggio-{sid}.csv"'})


# ---------------------------------------------------------------- cruscotto

@riquadro
def _riquadri():
    _scadenze()
    aperti = una("select count(*) n from sondaggi where stato='aperto'")["n"]
    da = (datetime.now() - timedelta(days=30)).isoformat(timespec="seconds")
    voti = una("select count(*) n from sondaggi_votanti where quando>=?", (da,))["n"]
    return [dict(titolo="Sondaggi aperti", valore=aperti, nota="i soci possono votare" if aperti else "nessuno in corso", vista="sondaggi"),
            dict(titolo="Voti raccolti", valore=voti, nota="negli ultimi 30 giorni", vista="sondaggi")]
