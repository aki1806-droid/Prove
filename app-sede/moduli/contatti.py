"""Contatti — il cuore del CRM: elenco, scheda, percorso, attività del team, elenchi intelligenti (viste salvate con filtri),
azioni in blocco, importazione in quattro passi ed esportazione CSV.

Tutto è riservato al team: un socio non vede mai i dati di altre persone.
Le tabelle contatti, etichette e contatti_etichette sono del nucleo; qui ci sono note, attività, viste, registro delle
operazioni in blocco e cronologia delle importazioni. I campi personalizzati stanno nel modulo campi.
"""
import csv
import io
import json
import re
import time
from datetime import date, datetime, timedelta

from flask import Blueprint, Response, g, jsonify, request

import nucleo
from moduli import campi
from moduli.campi import sostituisci  # noqa: F401  (gli altri moduli la prendono da qui: contatti.sostituisci(testo, contatto_id))
from nucleo import (azione, db, errore, evento, innesco, oggi, ora, registro, righe, riquadro, schema, solo_team, testo, una)

bp = Blueprint("contatti", __name__)

schema("""
create table if not exists contatti_note(id integer primary key, contatto_id int not null references contatti(id) on delete cascade,
  autore_id int, autore text, testo text not null, creata text not null);
create index if not exists contatti_note_contatto on contatti_note(contatto_id);
create table if not exists contatti_attivita(id integer primary key, titolo text not null, scadenza text, assegnata_a int,
  contatto_id int references contatti(id) on delete set null, fatta int not null default 0, fatta_il text, fatta_da text,
  creata text not null, creata_da text);
create index if not exists contatti_attivita_aperte on contatti_attivita(fatta, scadenza);
create index if not exists contatti_attivita_contatto on contatti_attivita(contatto_id);
create table if not exists contatti_viste(id integer primary key, nome text not null, dati text not null, posizione int not null default 0,
  creata text not null, creata_da text, aggiornata text);
create table if not exists contatti_operazioni(id integer primary key, quando text not null, chi text, chi_id int, azione text not null,
  dettaglio text, quanti int not null default 0, fatti int not null default 0, saltati int not null default 0, esito text, automazioni int not null default 0);
create table if not exists contatti_importazioni(id integer primary key, quando text not null, chi text, chi_id int, file text,
  trovati int not null default 0, creati int not null default 0, aggiornati int not null default 0, uguali int not null default 0,
  scartati int not null default 0, motivi text, secondi real, automazioni int not null default 0);
""")

STATI = nucleo.STATI_CONTATTO
EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[a-z]{2,}")
DATA = re.compile(r"\d{4}-\d{2}-\d{2}")
CAMPI = {"nome": 60, "cognome": 60, "email": 120, "telefono": 30, "matricola": 30, "uo": 80, "profilo": 80}
ORDINI = {"cognome": "c.cognome collate nocase, c.nome collate nocase, c.id", "recenti": "c.creato desc, c.id desc"}

innesco("attivita_completata", "Un'attività del team è stata completata")


# ---------------------------------------------------------------- attrezzi

def _nome(c):
    return (f"{c.get('cognome') or ''} {c.get('nome') or ''}".strip() or c.get("email") or "Senza nome") if c else ""


def _filtri(a, con_stato=True):
    """Dai filtri dell'elenco (q, stato, etichetta, uo) alla clausola where. -> (sql, parametri)"""
    dove, par = [], []
    for parola in testo(a, "q", 80).split()[:6]:
        p = "%" + parola.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        dove.append("(" + " or ".join(f"c.{k} like ? escape '\\'" for k in CAMPI) + ")")
        par += [p] * len(CAMPI)
    if con_stato and testo(a, "stato", 20) in STATI:
        dove.append("c.stato=?")
        par.append(testo(a, "stato", 20))
    et = testo(a, "etichetta", 12)
    if et.isdigit():
        dove.append("c.id in (select contatto_id from contatti_etichette where etichetta_id=?)")
        par.append(int(et))
    uo = testo(a, "uo", 80)
    if uo:
        dove.append("c.uo=? collate nocase")
        par.append(uo)
    return (" where " + " and ".join(dove) if dove else ""), par


def _etichette_di(ids):
    """{contatto_id: [etichette]} per un gruppo di contatti."""
    out = {i: [] for i in ids}
    ids = list(ids)
    for i in range(0, len(ids), 400):
        pezzo = ids[i:i + 400]
        for r in righe("select ce.contatto_id, e.id, e.nome, e.colore from contatti_etichette ce join etichette e on e.id=ce.etichetta_id "
                       f"where ce.contatto_id in ({','.join('?' * len(pezzo))}) order by e.nome collate nocase", pezzo):
            out[r.pop("contatto_id")].append(r)
    return out


def _riferimenti():
    return dict(
        stati=list(STATI.items()),
        etichette=righe("select e.id, e.nome, e.colore, count(ce.contatto_id) n from etichette e "
                        "left join contatti_etichette ce on ce.etichetta_id=e.id group by e.id order by e.nome collate nocase"),
        uo=[r["uo"] for r in righe("select uo, count(*) n from contatti where coalesce(uo,'')<>'' group by uo collate nocase order by uo collate nocase")],
        team=_team())


def _team():
    return righe("select id, nome from utenti where ruolo in ('admin','team') and attivo=1 order by nome collate nocase")


def _leggi_campi(j):
    """Campi anagrafici ripuliti da un JSON. -> (dict, errore o None)"""
    c = {k: testo(j, k, n) for k, n in CAMPI.items()}
    c["email"] = c["email"].lower()
    c["note"] = str((j or {}).get("note") or "").strip()[:4000]
    c["stato"] = testo(j, "stato", 20) or "contatto"
    if not (c["nome"] or c["cognome"] or c["email"]):
        return c, "Scrivi almeno il nome, il cognome o la mail."
    if c["email"] and not EMAIL.fullmatch(c["email"]):
        return c, "La mail non sembra giusta: controlla che ci siano la chiocciola e il dominio."
    if c["stato"] not in STATI:
        return c, "Stato non valido."
    return c, None


def _json():
    j = request.get_json(silent=True)
    return j if isinstance(j, dict) else {}


def _contatto(cid):
    return una("select * from contatti where id=?", (cid,))


# ---------------------------------------------------------------- elenco

@bp.route("/api/contatti")
@solo_team
def elenco():
    a = request.args
    dove, par = _filtri(a)
    try:
        per = min(100, max(5, int(a.get("per", 25))))
        pagina = max(1, int(a.get("pagina", 1)))
    except ValueError:
        per, pagina = 25, 1
    totale = una(f"select count(*) n from contatti c{dove}", par)["n"]
    pagine = max(1, -(-totale // per))
    pagina = min(pagina, pagine)
    ordine = ORDINI.get(a.get("ordine"), ORDINI["cognome"])
    cc = righe(f"select c.id, c.nome, c.cognome, c.email, c.telefono, c.matricola, c.uo, c.profilo, c.stato, c.creato from contatti c{dove} "
               f"order by {ordine} limit ? offset ?", par + [per, (pagina - 1) * per])
    et = _etichette_di([c["id"] for c in cc])
    for c in cc:
        c["etichette"] = et[c["id"]]
    dove2, par2 = _filtri(a, con_stato=False)
    conti = {r["stato"]: r["n"] for r in righe(f"select c.stato, count(*) n from contatti c{dove2} group by c.stato", par2)}
    return jsonify(contatti=cc, totale=totale, pagina=pagina, pagine=pagine, per=per, conti=conti, tutti=sum(conti.values()),
                   in_archivio=una("select count(*) n from contatti")["n"], **_riferimenti())


@bp.route("/api/contatti", methods=["POST"])
@solo_team
def crea():
    j = _json()
    c, err = _leggi_campi(j)
    if err:
        return errore(err)
    if c["email"]:
        gia = una("select id from contatti where lower(email)=?", (c["email"],))
        if gia:
            return jsonify(errore="C'è già un contatto con questa mail.", esistente=gia["id"]), 409
    cur = db().execute("insert into contatti(nome, cognome, email, telefono, matricola, uo, profilo, stato, fonte, note, creato, aggiornato) "
                       "values(?,?,?,?,?,?,?,?,?,?,?,?)",
                       (c["nome"], c["cognome"], c["email"] or None, c["telefono"], c["matricola"], c["uo"], c["profilo"], c["stato"],
                        "manuale", c["note"], ora(), ora()))
    db().commit()
    cid = cur.lastrowid
    evento("contatto_creato", cid, fonte="manuale")
    for n in (j.get("etichette") or [])[:20] if isinstance(j.get("etichette"), list) else []:
        nucleo.metti_etichetta(cid, str(n))
    return jsonify(ok=True, id=cid)


# ---------------------------------------------------------------- scheda

def _scheda(cid):
    c = _contatto(cid)
    if not c:
        return None
    rif = _riferimenti()
    rif["etichette_tutte"] = rif.pop("etichette")
    return dict(
        contatto=c, etichette=_etichette_di([cid])[cid],
        note=righe("select id, autore_id, autore, testo, creata from contatti_note where contatto_id=? order by id desc", (cid,)),
        cronologia=nucleo.cronologia(cid, 60),
        utente=una("select id, nome, email, ruolo, attivo, creato, ultimo from utenti where contatto_id=?", (cid,)),
        attivita=_attivita("a.contatto_id=?", [cid], limite=100), oggi=oggi(), campi=campi.scheda(cid), **rif)


@bp.route("/api/contatti/<int:cid>")
@solo_team
def scheda(cid):
    s = _scheda(cid)
    return jsonify(s) if s else errore("Questo contatto non c'è più: forse è stato eliminato.", 404)


@bp.route("/api/contatti/<int:cid>", methods=["POST"])
@solo_team
def modifica(cid):
    prima = _contatto(cid)
    if not prima:
        return errore("Questo contatto non c'è più: forse è stato eliminato.", 404)
    j = _json()
    c, err = _leggi_campi({**prima, **j})
    if err:
        return errore(err)
    if c["email"]:
        gia = una("select id from contatti where lower(email)=? and id<>?", (c["email"], cid))
        if gia:
            return jsonify(errore="Un altro contatto ha già questa mail.", esistente=gia["id"]), 409
    db().execute("update contatti set nome=?, cognome=?, email=?, telefono=?, matricola=?, uo=?, profilo=?, stato=?, note=?, aggiornato=? where id=?",
                 (c["nome"], c["cognome"], c["email"] or None, c["telefono"], c["matricola"], c["uo"], c["profilo"], c["stato"], c["note"], ora(), cid))
    db().commit()
    if c["stato"] != prima["stato"]:
        evento("stato_cambiato", cid, stato=c["stato"])
    return jsonify(ok=True, id=cid)


@bp.route("/api/contatti/<int:cid>", methods=["DELETE"])
@solo_team
def elimina(cid):
    c = _contatto(cid)
    if not c:
        return errore("Questo contatto non c'è più.", 404)
    if una("select 1 from utenti where contatto_id=?", (cid,)):
        return errore("Questa persona ha un profilo sulla piattaforma, quindi il contatto non si può eliminare. "
                      "Se non deve più entrare, sospendi il suo profilo da «Profilo e impostazioni».", 409)
    d = db()
    d.execute("update contatti_attivita set contatto_id=null where contatto_id=?", (cid,))
    d.execute("delete from contatti_note where contatto_id=?", (cid,))
    d.execute("delete from contatti_etichette where contatto_id=?", (cid,))
    d.execute("delete from campi_valori where contatto_id=?", (cid,))
    d.execute("delete from eventi where contatto_id=?", (cid,))  # con il contatto va via anche la sua cronologia
    d.execute("delete from contatti where id=?", (cid,))
    d.commit()
    registro("eliminato contatto", _nome(c))
    return jsonify(ok=True)


@bp.route("/api/contatti/<int:cid>/stato", methods=["POST"])
@solo_team
def cambia_stato(cid):
    c, stato = _contatto(cid), testo(_json(), "stato", 20)
    if not c:
        return errore("Questo contatto non c'è più.", 404)
    if stato not in STATI:
        return errore("Stato non valido: scegli fra Contatto, Interessato, Iscritto ed Ex iscritto.")
    if stato != c["stato"]:
        db().execute("update contatti set stato=?, aggiornato=? where id=?", (stato, ora(), cid))
        db().commit()
        evento("stato_cambiato", cid, stato=stato)
    return jsonify(ok=True, stato=stato, cambiato=stato != c["stato"])


@bp.route("/api/contatti/<int:cid>/etichette", methods=["POST"])
@solo_team
def aggiungi_etichetta(cid):
    nome = testo(_json(), "nome", 40)
    if not _contatto(cid):
        return errore("Questo contatto non c'è più.", 404)
    if not nome:
        return errore("Scrivi il nome dell'etichetta.")
    nuova = nucleo.metti_etichetta(cid, nome)
    return jsonify(ok=True, nuova=nuova, etichette=_etichette_di([cid])[cid])


@bp.route("/api/contatti/<int:cid>/etichette/<int:eid>", methods=["DELETE"])
@solo_team
def togli_etichetta(cid, eid):
    db().execute("delete from contatti_etichette where contatto_id=? and etichetta_id=?", (cid, eid))
    db().commit()
    return jsonify(ok=True, etichette=_etichette_di([cid])[cid])


@bp.route("/api/contatti/<int:cid>/note", methods=["POST"])
@solo_team
def aggiungi_nota(cid):
    t = str(_json().get("testo") or "").strip()[:4000]
    if not _contatto(cid):
        return errore("Questo contatto non c'è più.", 404)
    if not t:
        return errore("La nota è vuota: scrivi qualcosa prima di salvare.")
    db().execute("insert into contatti_note(contatto_id, autore_id, autore, testo, creata) values(?,?,?,?,?)",
                 (cid, g.utente["id"], g.utente["nome"], t, ora()))
    db().execute("update contatti set aggiornato=? where id=?", (ora(), cid))
    db().commit()
    return jsonify(ok=True, note=righe("select id, autore_id, autore, testo, creata from contatti_note where contatto_id=? order by id desc", (cid,)))


@bp.route("/api/contatti/note/<int:nid>", methods=["DELETE"])
@solo_team
def elimina_nota(nid):
    n = una("select * from contatti_note where id=?", (nid,))
    if not n:
        return errore("Questa nota non c'è più.", 404)
    if n["autore_id"] != g.utente["id"] and g.utente["ruolo"] != "admin":
        return errore("Una nota la può eliminare solo chi l'ha scritta o un amministratore.", 403)
    db().execute("delete from contatti_note where id=?", (nid,))
    db().commit()
    return jsonify(ok=True)


@bp.route("/api/contatti/etichetta-a-molti", methods=["POST"])
@solo_team
def etichetta_a_molti():
    """Aggiunge un'etichetta ai contatti scelti (ids) oppure a tutti quelli che passano i filtri."""
    j = _json()
    nome = testo(j, "nome", 40)
    if not nome:
        return errore("Scrivi il nome dell'etichetta da aggiungere.")
    if isinstance(j.get("ids"), list):
        ids = [int(i) for i in j["ids"][:5000] if str(i).isdigit()]
        ids = [r["id"] for i in range(0, len(ids), 400)
               for r in righe(f"select id from contatti where id in ({','.join('?' * len(ids[i:i + 400]))})", ids[i:i + 400])]
    elif isinstance(j.get("filtri"), dict):
        dove, par = _filtri(j["filtri"])
        ids = [r["id"] for r in righe(f"select c.id from contatti c{dove} limit 5000", par)]
    else:
        return errore("Scegli prima a quali contatti aggiungere l'etichetta.")
    if not ids:
        return errore("Nessun contatto scelto: seleziona almeno una riga.")
    db().execute("pragma synchronous=normal")
    aggiunte = sum(1 for i in ids if nucleo.metti_etichetta(i, nome))
    return jsonify(ok=True, aggiunte=aggiunte, gia=len(ids) - aggiunte)


# ---------------------------------------------------------------- percorso

@bp.route("/api/contatti/percorso")
@solo_team
def percorso():
    dove, par = _filtri(request.args, con_stato=False)
    colonne = []
    for stato, nome in STATI.items():
        d2 = dove + (" and " if dove else " where ") + "c.stato=?"
        cc = righe(f"select c.id, c.nome, c.cognome, c.email, c.uo, c.stato, c.aggiornato from contatti c{d2} "
                   "order by c.aggiornato desc, c.id desc limit 40", par + [stato])
        et = _etichette_di([c["id"] for c in cc])
        for c in cc:
            c["etichette"] = et[c["id"]]
        colonne.append(dict(stato=stato, nome=nome, n=una(f"select count(*) n from contatti c{d2}", par + [stato])["n"], contatti=cc))
    return jsonify(colonne=colonne, stati=list(STATI.items()))


# ---------------------------------------------------------------- attività

def _attivita(dove="1=1", par=(), limite=300):
    return righe("select a.id, a.titolo, a.scadenza, a.assegnata_a, a.contatto_id, a.fatta, a.fatta_il, a.fatta_da, a.creata, a.creata_da, "
                 "u.nome assegnata_nome, c.nome c_nome, c.cognome c_cognome, c.email c_email from contatti_attivita a "
                 "left join utenti u on u.id=a.assegnata_a left join contatti c on c.id=a.contatto_id "
                 f"where {dove} order by a.fatta, (coalesce(a.scadenza,'')=''), a.scadenza, a.id desc limit ?", list(par) + [limite])


def _conto_mie():
    return una("select count(*) n from contatti_attivita where fatta=0 and assegnata_a=? and coalesce(scadenza,'')<>'' and scadenza<=?",
               (g.utente["id"], oggi()))["n"]


def _leggi_attivita(j, prima=None):
    """-> (dict con i soli campi presenti, errore o None)"""
    v = {}
    if "titolo" in j or not prima:
        v["titolo"] = testo(j, "titolo", 200)
        if not v["titolo"]:
            return v, "Scrivi che cosa c'è da fare."
    if "scadenza" in j:
        s = testo(j, "scadenza", 10)
        if s:
            try:
                if not DATA.fullmatch(s):
                    raise ValueError
                date.fromisoformat(s)
            except ValueError:
                return v, "La scadenza non è una data valida."
        v["scadenza"] = s or None
    if "assegnata_a" in j:
        a = j.get("assegnata_a")
        if a in ("", None, 0, "0"):
            v["assegnata_a"] = None
        elif str(a).isdigit() and una("select 1 from utenti where id=? and ruolo in ('admin','team') and attivo=1", (int(a),)):
            v["assegnata_a"] = int(a)
        else:
            return v, "Un'attività si può assegnare solo a una persona del team."
    if "contatto_id" in j:
        c = j.get("contatto_id")
        if c in ("", None, 0, "0"):
            v["contatto_id"] = None
        elif str(c).isdigit() and _contatto(int(c)):
            v["contatto_id"] = int(c)
        else:
            return v, "Il contatto collegato non esiste più."
    return v, None


@bp.route("/api/contatti/attivita")
@solo_team
def attivita():
    filtro, io_ = request.args.get("filtro", "mie"), g.utente["id"]
    dove, par = [], []
    if filtro == "scadute":
        dove.append("a.fatta=0 and coalesce(a.scadenza,'')<>'' and a.scadenza<?")
        par.append(oggi())
    else:
        if filtro != "tutte":
            dove.append("a.assegnata_a=?")
            par.append(io_)
        if request.args.get("fatte") != "1":
            dove.append("a.fatta=0")
    conti = una("select coalesce(sum(assegnata_a=?),0) mie, count(*) tutte, coalesce(sum(coalesce(scadenza,'')<>'' and scadenza<?),0) scadute "
                "from contatti_attivita where fatta=0", (io_, oggi()))
    return jsonify(attivita=_attivita(" and ".join(dove) or "1=1", par), conti=conti, conto=_conto_mie(), team=_team(), oggi=oggi(), io=io_)


@bp.route("/api/contatti/attivita/conto")
@solo_team
def attivita_conto():
    return jsonify(conto=_conto_mie())


@bp.route("/api/contatti/attivita", methods=["POST"])
@solo_team
def attivita_crea():
    j = _json()
    v, err = _leggi_attivita(j)
    if err:
        return errore(err)
    cur = db().execute("insert into contatti_attivita(titolo, scadenza, assegnata_a, contatto_id, creata, creata_da) values(?,?,?,?,?,?)",
                       (v["titolo"], v.get("scadenza"), v.get("assegnata_a", g.utente["id"]) if "assegnata_a" in j else g.utente["id"],
                        v.get("contatto_id"), ora(), g.utente["nome"]))
    db().commit()
    return jsonify(ok=True, id=cur.lastrowid, conto=_conto_mie())


@bp.route("/api/contatti/attivita/<int:aid>", methods=["POST"])
@solo_team
def attivita_modifica(aid):
    a = una("select * from contatti_attivita where id=?", (aid,))
    if not a:
        return errore("Questa attività non c'è più.", 404)
    j = _json()
    v, err = _leggi_attivita(j, a)
    if err:
        return errore(err)
    completata = False
    if "fatta" in j:
        v["fatta"] = 1 if j["fatta"] else 0
        if v["fatta"] != a["fatta"]:
            v["fatta_il"], v["fatta_da"] = (ora(), g.utente["nome"]) if v["fatta"] else (None, None)
            completata = bool(v["fatta"])
    if v:
        db().execute(f"update contatti_attivita set {', '.join(k + '=?' for k in v)} where id=?", list(v.values()) + [aid])
        db().commit()
    if completata:
        evento("attivita_completata", v.get("contatto_id", a["contatto_id"]), titolo=v.get("titolo", a["titolo"]), attivita_id=aid)
    return jsonify(ok=True, conto=_conto_mie())


@bp.route("/api/contatti/attivita/<int:aid>", methods=["DELETE"])
@solo_team
def attivita_elimina(aid):
    db().execute("delete from contatti_attivita where id=?", (aid,))
    db().commit()
    return jsonify(ok=True, conto=_conto_mie())


# ---------------------------------------------------------------- CSV: esportazione

COLONNE_CSV = ["cognome", "nome", "email", "telefono", "matricola", "uo", "profilo", "stato", "etichette", "fonte", "creato"]


def _cella(v):
    """Niente formule nelle celle: Excel le eseguirebbe. I numeri di telefono con il + restano come sono."""
    v = str(v or "")
    if v[:1] in ("=", "@", "\t", "\r") or (v[:1] in ("+", "-") and not re.fullmatch(r"[+-]?[\d\s./()-]+", v)):
        return "'" + v
    return v


def _csv(righe_, nome_file):
    b = io.StringIO()
    w = csv.writer(b, delimiter=";", lineterminator="\r\n")
    for r in righe_:
        w.writerow([_cella(x) for x in r])
    return Response("﻿" + b.getvalue(), mimetype="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{nome_file}"'})


@bp.route("/api/contatti/esporta")
@solo_team
def esporta():
    dove, par = _filtri(request.args)
    cc = righe(f"select c.* from contatti c{dove} order by {ORDINI['cognome']}", par)
    et = _etichette_di([c["id"] for c in cc])
    out = [COLONNE_CSV]
    for c in cc:
        c["etichette"] = ", ".join(e["nome"] for e in et[c["id"]])
        c["creato"] = (c["creato"] or "")[:10]
        out.append([c.get(k) for k in COLONNE_CSV])
    registro("esportati contatti", f"{len(cc)} righe")
    return _csv(out, f"contatti-{oggi()}.csv")


@bp.route("/api/contatti/modello.csv")
@solo_team
def modello():
    return _csv([["nome", "cognome", "email", "telefono", "matricola", "uo", "profilo", "stato", "etichette"],
                 ["Maria", "Rossi", "maria.rossi@esempio.it", "049 000000", "12345", "Medicina", "Infermiera", "iscritto", "RSU, Formazione"],
                 ["Luca", "Bianchi", "luca.bianchi@esempio.it", "", "", "Pronto soccorso", "OSS", "contatto", ""]], "modello-contatti.csv")


# ---------------------------------------------------------------- campi personalizzati sulla scheda

@bp.route("/api/contatti/<int:cid>/campi", methods=["POST"])
@solo_team
def salva_campi(cid):
    """{valori: {id o chiave del campo: valore}}: scrive i campi personalizzati di un contatto."""
    if not _contatto(cid):
        return errore("Questo contatto non c'è più.", 404)
    valori, err = campi.leggi_valori(_json().get("valori"))
    if err:
        return errore(err)
    campi.metti_valori(cid, valori, conferma=False)
    db().execute("update contatti set aggiornato=? where id=?", (ora(), cid))
    db().commit()
    return jsonify(ok=True, campi=campi.scheda(cid))


# ---------------------------------------------------------------- catalogo dei campi: la lista chiusa da cui nasce l'SQL
#
# Dall'utente arrivano solo l'id di un campo («uo», «cf_12»), il nome di un confronto e un valore.
# L'id si cerca in questo catalogo, il confronto in OPERATORI, il valore finisce sempre in un parametro (?).
# Nessun nome di colonna e nessun pezzo di SQL arriva mai da fuori.

STANDARD = [
    ("nome", "Nome", "testo", "c.nome"), ("cognome", "Cognome", "testo", "c.cognome"), ("email", "Mail", "testo", "c.email"),
    ("telefono", "Telefono", "testo", "c.telefono"), ("matricola", "Matricola", "testo", "c.matricola"),
    ("uo", "Unità operativa", "testo", "c.uo"), ("profilo", "Profilo", "testo", "c.profilo"), ("stato", "Stato", "scelta", "c.stato"),
    ("fonte", "Fonte", "testo", "c.fonte"), ("etichette", "Etichette", "etichette", ""),
    ("creato", "Data di creazione", "data", "substr(c.creato,1,10)"), ("aggiornato", "Ultima modifica", "data", "substr(c.aggiornato,1,10)"),
    ("ultima_attivita", "Ultima attività", "data", "(select substr(max(e.quando),1,10) from eventi e where e.contatto_id=c.id)"),
    ("note", "Promemoria", "testo", "c.note"),
]
ESPR_CF = "(select v.valore from campi_valori v where v.contatto_id=c.id and v.campo_id=?)"
OPERATORI = {
    "testo": ["contiene", "non_contiene", "e", "non_e", "inizia", "vuoto", "non_vuoto"],
    "numero": ["e", "non_e", "maggiore", "minore", "vuoto", "non_vuoto"],
    "data": ["e", "prima", "dopo", "ultimi", "oltre", "vuoto", "non_vuoto"],
    "sino": ["e", "vuoto", "non_vuoto"],
    "scelta": ["e", "non_e", "vuoto", "non_vuoto"],
    "multipla": ["contiene", "non_contiene", "vuoto", "non_vuoto"],
    "etichette": ["contiene", "non_contiene", "vuoto", "non_vuoto"],
}
RAGGRUPPABILI = ("stato", "fonte", "uo", "profilo", "etichette")
PREDEFINITA = dict(filtro={"gruppi": []}, colonne=["persona", "email", "telefono", "uo", "stato", "etichette"], ordine="persona", verso="su", gruppo="")
MAX_VISTE, MAX_COLONNE, MAX_GRUPPI_FILTRO, MAX_CONDIZIONI, MAX_SEZIONI = 30, 20, 10, 15, 60
SOGLIA_AUTOMAZIONI = 500   # oltre questo numero di contatti le automazioni non partono, se non lo si chiede


def _catalogo():
    if "_ct_catalogo" in g:
        return g._ct_catalogo
    cat = {}
    for k, nome, tipo, espr in STANDARD:
        cat[k] = dict(id=k, nome=nome, tipo=tipo, tipo_campo=tipo, espr=espr, par=[], gruppo="Dati del contatto", opzioni=[],
                      colonna=k != "note", ordinabile=k != "etichette", raggruppabile=k in RAGGRUPPABILI, campo=None)
    cat["stato"]["opzioni"] = [list(x) for x in STATI.items()]
    cat["etichette"]["opzioni"] = [[str(e["id"]), e["nome"]] for e in righe("select id, nome from etichette order by nome collate nocase")]
    for c in campi.definizioni():
        opzioni = [["1", "Sì"], ["0", "No"]] if c["tipo"] == "sino" else [[o, o] for o in c["opzioni"]]
        cat[f"cf_{c['id']}"] = dict(id=f"cf_{c['id']}", nome=c["nome"], tipo={"lungo": "testo", "web": "testo"}.get(c["tipo"], c["tipo"]),
                                    tipo_campo=c["tipo"], espr=ESPR_CF, par=[c["id"]], gruppo=c["cartella"], opzioni=opzioni,
                                    colonna=True, ordinabile=c["tipo"] != "multipla", raggruppabile=c["tipo"] in ("scelta", "sino"), campo=c)
    g._ct_catalogo = cat
    return cat


def _catalogo_fuori(cat):
    return [dict(id=f["id"], nome=f["nome"], tipo=f["tipo"], tipo_campo=f["tipo_campo"], gruppo=f["gruppo"], op=OPERATORI[f["tipo"]],
                 opzioni=f["opzioni"], colonna=f["colonna"], ordinabile=f["ordinabile"], raggruppabile=f["raggruppabile"]) for f in cat.values()]


def _jolly(v):
    return v.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _condizione(cond, cat):
    """Una condizione {campo, op, valore} -> (sql, parametri). Se qualcosa non torna solleva ValueError:
    una condizione sbagliata non deve mai allargare l'elenco (pensiamo all'eliminazione in blocco)."""
    if not isinstance(cond, dict):
        raise ValueError("Una condizione del filtro non è leggibile: toglila e rimettila.")
    f = cat.get(str(cond.get("campo") or ""))
    if not f:
        raise ValueError("Il filtro usa un campo che non esiste più: togli quella condizione.")
    op, nome = str(cond.get("op") or ""), f["nome"]
    if op not in OPERATORI[f["tipo"]]:
        raise ValueError(f"Per «{nome}» questo confronto non si può usare: scegline un altro.")
    v = "" if cond.get("valore") is None else str(cond.get("valore")).strip()[:200]
    e, p, t = f["espr"], list(f["par"]), f["tipo"]
    if t == "etichette":
        tutte = "exists(select 1 from contatti_etichette ce where ce.contatto_id=c.id)"
        if op in ("vuoto", "non_vuoto"):
            return ("not " if op == "vuoto" else "") + tutte, []
        if not v.isdigit():
            raise ValueError("Nel filtro scegli quale etichetta cercare.")
        return ("not " if op == "non_contiene" else "") + "exists(select 1 from contatti_etichette ce where ce.contatto_id=c.id and ce.etichetta_id=?)", [int(v)]
    pieno = f"coalesce({e},'')"
    if op == "vuoto":
        return f"{pieno}=''", p
    if op == "non_vuoto":
        return f"{pieno}<>''", p
    if v == "":
        raise ValueError(f"Nel filtro manca il valore per «{nome}».")
    if t == "testo":
        if op in ("e", "non_e"):
            return f"{pieno}{'=' if op == 'e' else '<>'}? collate nocase", p + [v]
        return f"{pieno} {'not ' if op == 'non_contiene' else ''}like ? escape '\\'", p + [(_jolly(v) if op == "inizia" else "%" + _jolly(v)) + "%"]
    if t == "numero":
        try:
            n = float(v.replace(" ", "").replace(",", "."))
        except ValueError:
            raise ValueError(f"Per «{nome}» il filtro vuole un numero.")
        if op == "non_e":
            return f"({pieno}='' or cast({e} as real)<>?)", p + p + [n]
        return f"({pieno}<>'' and cast({e} as real){ {'e': '=', 'maggiore': '>', 'minore': '<'}[op] }?)", p + p + [n]
    if t == "data":
        if op in ("ultimi", "oltre"):
            if not v.isdigit() or int(v) > 36500:
                raise ValueError(f"Per «{nome}» scrivi il numero di giorni.")
            limite = (date.today() - timedelta(days=int(v))).isoformat()
            return (f"{pieno}>=?", p + [limite]) if op == "ultimi" else (f"({pieno}<>'' and {e}<?)", p + p + [limite])
        try:
            if not DATA.fullmatch(v):
                raise ValueError
            date.fromisoformat(v)
        except ValueError:
            raise ValueError(f"Per «{nome}» il filtro vuole una data.")
        if op == "prima":
            return f"({pieno}<>'' and {e}<?)", p + p + [v]
        return f"{pieno}{'=' if op == 'e' else '>'}?", p + [v]
    if t == "sino":
        if v not in ("1", "0"):
            raise ValueError(f"Per «{nome}» scegli sì oppure no.")
        return f"{pieno}=?", p + [v]
    if t == "multipla":
        return f"instr(char(10)||{pieno}||char(10), char(10)||?||char(10)){'>0' if op == 'contiene' else '=0'}", p + [v]
    return f"{pieno}{'=' if op == 'e' else '<>'}?", p + [v]   # scelta


def _filtro_pulito(filtro, cat):
    """Controlla il filtro e lo rimette in forma: {gruppi: [[{campo, op, valore}, …], …]}. Solleva ValueError se non va."""
    gruppi = filtro.get("gruppi") if isinstance(filtro, dict) else None
    if gruppi in (None, []):
        return {"gruppi": []}
    if not isinstance(gruppi, list) or len(gruppi) > MAX_GRUPPI_FILTRO:
        raise ValueError(f"Il filtro ha troppi gruppi: al massimo {MAX_GRUPPI_FILTRO}.")
    out = []
    for gr in gruppi:
        if not isinstance(gr, list) or len(gr) > MAX_CONDIZIONI:
            raise ValueError(f"Un gruppo del filtro ha troppe condizioni: al massimo {MAX_CONDIZIONI}.")
        pulito = []
        for cond in gr:
            _condizione(cond, cat)
            pulito.append(dict(campo=str(cond["campo"]), op=str(cond["op"]), valore="" if cond.get("valore") is None else str(cond.get("valore")).strip()[:200]))
        if pulito:
            out.append(pulito)
    return {"gruppi": out}


def _dove_filtro(filtro, cat):
    """Condizioni in E dentro un gruppo, gruppi in O tra loro. -> (sql senza «where», parametri)"""
    pezzi, par = [], []
    for gr in _filtro_pulito(filtro, cat)["gruppi"]:
        ss = []
        for cond in gr:
            s, p = _condizione(cond, cat)
            ss.append("(" + s + ")")
            par += p
        pezzi.append("(" + " and ".join(ss) + ")")
    return ("(" + " or ".join(pezzi) + ")" if pezzi else ""), par


def _dove_tutto(j, cat):
    """Ricerca libera (q) e filtro della vista insieme. -> (' where …' oppure '', parametri)"""
    dove, par = _filtri({"q": j.get("q") if isinstance(j.get("q"), str) else ""})
    s, p = _dove_filtro(j.get("filtro"), cat)
    if s:
        dove, par = dove + (" and " if dove else " where ") + s, par + p
    return dove, par


def _colonne(v, cat):
    out = []
    for k in v if isinstance(v, list) else []:
        k = str(k)
        if (k == "persona" or (k in cat and cat[k]["colonna"])) and k not in out:
            out.append(k)
    if "persona" not in out:
        out.insert(0, "persona")
    return out[:MAX_COLONNE] if len(out) > 1 else list(PREDEFINITA["colonne"])


def _ordine(campo_, verso, cat):
    giu = " desc" if verso == "giu" else ""
    f = cat.get(str(campo_ or ""))
    if not f or not f["ordinabile"]:
        return f"c.cognome collate nocase{giu}, c.nome collate nocase{giu}, c.id{giu}", []
    e = f["espr"]
    s = f"cast({e} as real)" if f["tipo"] == "numero" else f"coalesce({e},'') collate nocase"
    return f"(coalesce({e},'')=''), {s}{giu}, c.id{giu}", f["par"] + f["par"]   # chi non ha il dato va in fondo


def _a_pezzi(ids, n=400):
    ids = list(ids)
    return [ids[i:i + n] for i in range(0, len(ids), n)]


def _completa(cc, colonne, cat):
    """Aggiunge a ogni contatto le etichette e i valori (già leggibili) dei campi personalizzati scelti come colonne."""
    ids, cf = [c["id"] for c in cc], [cat[k] for k in colonne if k.startswith("cf_") and k in cat]
    et, vv = _etichette_di(ids), {}
    if cf:
        for pezzo in _a_pezzi(ids):
            for r in righe(f"select contatto_id, campo_id, valore from campi_valori where contatto_id in ({','.join('?' * len(pezzo))}) "
                           f"and campo_id in ({','.join('?' * len(cf))})", pezzo + [f["par"][0] for f in cf]):
                vv[(r["contatto_id"], r["campo_id"])] = r["valore"]
    for c in cc:
        c["etichette"] = et[c["id"]]
        c["campi"] = {f["id"]: campi.mostra(f["campo"], vv.get((c["id"], f["par"][0]), "")) for f in cf}
    return cc


SELEZIONE = ("select c.id, c.nome, c.cognome, c.email, c.telefono, c.matricola, c.uo, c.profilo, c.stato, c.fonte, c.creato, c.aggiornato, "
             "(select substr(max(e.quando),1,10) from eventi e where e.contatto_id=c.id) ultima_attivita from contatti c")


def _righe_vista(dove, par, ordine_sql, par_o, colonne, cat, limite, salto):
    return _completa(righe(f"{SELEZIONE}{dove} order by {ordine_sql} limit ? offset ?", par + par_o + [limite, salto]), colonne, cat)


def _gruppi(dove, par, f):
    """Le sezioni di «Raggruppa per». -> [(valore, etichetta, quanti)]"""
    if f["tipo"] == "etichette":
        out = [(str(r["id"]), r["nome"], r["n"]) for r in righe(
            "select e.id, e.nome, count(*) n from contatti c join contatti_etichette ce on ce.contatto_id=c.id "
            f"join etichette e on e.id=ce.etichetta_id{dove} group by e.id order by e.nome collate nocase", par)]
        senza = una(f"select count(*) n from contatti c{dove}{' and ' if dove else ' where '}"
                    "not exists(select 1 from contatti_etichette ce where ce.contatto_id=c.id)", par)["n"]
        return out + ([("", "Senza etichette", senza)] if senza else [])
    rr = righe(f"select k, count(*) n from (select coalesce({f['espr']},'') k from contatti c{dove}) group by k collate nocase "
               "order by n desc, k collate nocase", f["par"] + par)
    nomi = dict((a, b) for a, b in f["opzioni"])
    out = [(r["k"], nomi.get(r["k"], r["k"]) if r["k"] else f"Senza {f['nome'].lower()}", r["n"]) for r in rr]
    if nomi:
        posto = {k: i for i, k in enumerate(nomi)}
        out.sort(key=lambda x: (x[0] == "", posto.get(x[0], len(posto))))
    else:
        out.sort(key=lambda x: x[0] == "")
    return out


def _dove_gruppo(f, valore):
    valore = str(valore if valore is not None else "")[:200]
    if f["tipo"] == "etichette":
        if valore == "":
            return "not exists(select 1 from contatti_etichette ce where ce.contatto_id=c.id)", []
        if not valore.isdigit():
            raise ValueError("Questa sezione non si riconosce più: ricarica l'elenco.")
        return "exists(select 1 from contatti_etichette ce where ce.contatto_id=c.id and ce.etichetta_id=?)", [int(valore)]
    return f"coalesce({f['espr']},'')=? collate nocase", f["par"] + [valore]


def _intero(v, predefinito, minimo, massimo):
    try:
        return min(massimo, max(minimo, int(v)))
    except (TypeError, ValueError):
        return predefinito


@bp.route("/api/contatti/cerca", methods=["POST"])
@solo_team
def cerca():
    """L'elenco di una vista: {q, filtro, colonne, ordine, verso, gruppo, gruppo_valore, pagina, per}.
    Con «gruppo» e senza «gruppo_valore» restituisce le sezioni con i primi contatti di ognuna."""
    j, cat = _json(), _catalogo()
    try:
        dove, par = _dove_tutto(j, cat)
        colonne = _colonne(j.get("colonne"), cat)
        ordine_sql, par_o = _ordine(j.get("ordine"), j.get("verso"), cat)
        per, pagina = _intero(j.get("per"), 25, 5, 100), _intero(j.get("pagina"), 1, 1, 10 ** 6)
        fg = cat.get(str(j.get("gruppo") or ""))
        fg = fg if fg and fg["raggruppabile"] else None
        totale = una(f"select count(*) n from contatti c{dove}", par)["n"]
        in_archivio = una("select count(*) n from contatti")["n"]
        if fg and "gruppo_valore" not in j:
            tutte, sezioni = _gruppi(dove, par, fg), []
            for valore, etichetta, n in tutte[:MAX_SEZIONI]:
                s, p = _dove_gruppo(fg, valore)
                sezioni.append(dict(valore=valore, etichetta=etichetta, n=n, contatti=_righe_vista(
                    dove + (" and " if dove else " where ") + s, par + p, ordine_sql, par_o, colonne, cat, 10, 0)))
            return jsonify(gruppi=sezioni, altri_gruppi=max(0, len(tutte) - MAX_SEZIONI), totale=totale, in_archivio=in_archivio, colonne=colonne)
        if fg:
            s, p = _dove_gruppo(fg, j.get("gruppo_valore"))
            dove, par = dove + (" and " if dove else " where ") + s, par + p
            totale = una(f"select count(*) n from contatti c{dove}", par)["n"]
    except ValueError as e:
        return errore(str(e))
    pagine = max(1, -(-totale // per))
    pagina = min(pagina, pagine)
    return jsonify(contatti=_righe_vista(dove, par, ordine_sql, par_o, colonne, cat, per, (pagina - 1) * per),
                   totale=totale, pagina=pagina, pagine=pagine, per=per, in_archivio=in_archivio, colonne=colonne)


# ---------------------------------------------------------------- elenchi intelligenti (viste salvate)

def _leggi_vista(j, cat):
    """-> dict(filtro, colonne, ordine, verso, gruppo) controllato. Solleva ValueError."""
    ordine = str(j.get("ordine") or "persona")
    gruppo = str(j.get("gruppo") or "")
    if gruppo and not (gruppo in cat and cat[gruppo]["raggruppabile"]):
        raise ValueError("Non si può raggruppare per questo campo.")
    return dict(filtro=_filtro_pulito(j.get("filtro"), cat), colonne=_colonne(j.get("colonne"), cat),
                ordine=ordine if ordine == "persona" or (ordine in cat and cat[ordine]["ordinabile"]) else "persona",
                verso="giu" if j.get("verso") == "giu" else "su", gruppo=gruppo)


def _vista_fuori(r, cat):
    """Una vista salvata, ripulita da campi che nel frattempo sono stati eliminati (rotta=True se ne aveva)."""
    d = json.loads(r["dati"] or "{}")
    gruppi, rotta = [], False
    for gr in (d.get("filtro") or {}).get("gruppi") or []:
        buone = [c for c in gr if c.get("campo") in cat and c.get("op") in OPERATORI[cat[c["campo"]]["tipo"]]]
        rotta = rotta or len(buone) != len(gr)
        if buone:
            gruppi.append(buone)
    colonne = [k for k in d.get("colonne") or [] if k == "persona" or k in cat]
    gruppo, ordine = d.get("gruppo") or "", d.get("ordine") or "persona"
    return dict(id=r["id"], nome=r["nome"], filtro={"gruppi": gruppi}, colonne=_colonne(colonne, cat),
                ordine=ordine if ordine == "persona" or ordine in cat else "persona", verso=d.get("verso") or "su",
                gruppo=gruppo if gruppo in cat and cat[gruppo]["raggruppabile"] else "", rotta=rotta, creata_da=r["creata_da"])


def _viste(cat):
    return [_vista_fuori(r, cat) for r in righe("select * from contatti_viste order by posizione, id")]


@bp.route("/api/contatti/viste")
@solo_team
def viste():
    cat = _catalogo()
    return jsonify(viste=_viste(cat), campi=_catalogo_fuori(cat), predefinita=PREDEFINITA, stati=list(STATI.items()),
                   etichette=righe("select id, nome, colore from etichette order by nome collate nocase"),
                   soglia_automazioni=SOGLIA_AUTOMAZIONI, in_archivio=una("select count(*) n from contatti")["n"])


@bp.route("/api/contatti/viste", methods=["POST"])
@solo_team
def vista_crea():
    j, cat = _json(), _catalogo()
    nome = testo(j, "nome", 40)
    if not nome:
        return errore("Dai un nome alla vista, per esempio «Iscritti di Medicina».")
    if una("select 1 from contatti_viste where nome=? collate nocase", (nome,)):
        return errore("C'è già una vista con questo nome: scegline un altro.", 409)
    if una("select count(*) n from contatti_viste")["n"] >= MAX_VISTE:
        return errore(f"Ci sono già {MAX_VISTE} viste: elimina quelle che non servono più.")
    try:
        v = _leggi_vista(j, cat)
    except ValueError as e:
        return errore(str(e))
    cur = db().execute("insert into contatti_viste(nome, dati, posizione, creata, creata_da, aggiornata) values(?,?,"
                       "(select coalesce(max(posizione),0)+1 from contatti_viste),?,?,?)",
                       (nome, json.dumps(v, ensure_ascii=False), ora(), g.utente["nome"], ora()))
    db().commit()
    return jsonify(ok=True, id=cur.lastrowid, viste=_viste(cat))


@bp.route("/api/contatti/viste/<int:vid>", methods=["POST"])
@solo_team
def vista_modifica(vid):
    """Cambia il nome (se c'è «nome») e/o il contenuto (se c'è «filtro» o «colonne»)."""
    r, j, cat = una("select * from contatti_viste where id=?", (vid,)), _json(), _catalogo()
    if not r:
        return errore("Questa vista non c'è più: forse un collega l'ha eliminata.", 404)
    nome, dati = r["nome"], r["dati"]
    if "nome" in j:
        nome = testo(j, "nome", 40)
        if not nome:
            return errore("Dai un nome alla vista.")
        if una("select 1 from contatti_viste where nome=? collate nocase and id<>?", (nome, vid)):
            return errore("C'è già una vista con questo nome: scegline un altro.", 409)
    if "filtro" in j or "colonne" in j:
        try:
            dati = json.dumps(_leggi_vista(j, cat), ensure_ascii=False)
        except ValueError as e:
            return errore(str(e))
    db().execute("update contatti_viste set nome=?, dati=?, aggiornata=? where id=?", (nome, dati, ora(), vid))
    db().commit()
    return jsonify(ok=True, id=vid, viste=_viste(cat))


@bp.route("/api/contatti/viste/<int:vid>", methods=["DELETE"])
@solo_team
def vista_elimina(vid):
    if not una("select 1 from contatti_viste where id=?", (vid,)):
        return errore("Questa vista non c'è più.", 404)
    db().execute("delete from contatti_viste where id=?", (vid,))
    db().commit()
    return jsonify(ok=True, viste=_viste(_catalogo()))


@bp.route("/api/contatti/viste/ordine", methods=["POST"])
@solo_team
def viste_ordine():
    ids = _json().get("ids")
    if not isinstance(ids, list):
        return errore("L'ordine delle viste non è leggibile: ricarica la pagina.")
    for n, i in enumerate(ids[:MAX_VISTE * 2]):
        if isinstance(i, int):
            db().execute("update contatti_viste set posizione=? where id=?", (n + 1, i))
    db().commit()
    return jsonify(ok=True, viste=_viste(_catalogo()))


# ---------------------------------------------------------------- azioni in blocco

AZIONI_BLOCCO = {"etichetta_aggiungi": "Etichetta aggiunta", "etichetta_togli": "Etichetta tolta", "stato": "Stato cambiato",
                 "campo": "Campo impostato", "elimina": "Contatti eliminati", "esporta": "Esportazione CSV"}
CAMPI_BLOCCO = {"uo": "Unità operativa", "profilo": "Profilo"}   # i dati di base che ha senso scrivere uguali per tanti
MAX_BLOCCO = 200000


class _Rifiuto(Exception):
    def __init__(self, msg, codice=400, **altro):
        super().__init__(msg)
        self.msg, self.codice, self.altro = msg, codice, altro


def _selezione(j, cat):
    """I contatti su cui lavorare: {ids: […]} (le righe spuntate) oppure {tutti: true, q, filtro} (tutti i risultati). -> id esistenti"""
    if j.get("tutti") is True:
        dove, par = _dove_tutto(j, cat)
        return [r["id"] for r in righe(f"select c.id from contatti c{dove} order by c.id", par)]
    if isinstance(j.get("ids"), list):
        ids = sorted({int(i) for i in j["ids"][:MAX_BLOCCO] if not isinstance(i, bool) and str(i).isdigit()})
        return [r["id"] for pezzo in _a_pezzi(ids) for r in righe(f"select id from contatti where id in ({','.join('?' * len(pezzo))})", pezzo)]
    raise ValueError("Scegli prima i contatti: spunta le righe oppure «Scegli tutti i risultati».")


def _con_automazioni(richiesta, quanti):
    """Le automazioni partono una per contatto: sopra la soglia solo se chi lancia l'operazione lo chiede."""
    if richiesta in (True, False):
        return richiesta
    if richiesta in ("1", "0"):
        return richiesta == "1"
    return quanti <= SOGLIA_AUTOMAZIONI


def _etichetta(nome):
    """Trova l'etichetta (senza badare a maiuscole) o la crea. -> (id, nome). Non fa commit."""
    e = una("select id, nome from etichette where nome=? collate nocase order by nome<>? limit 1", (nome, nome))
    if e:
        return e["id"], e["nome"]
    return db().execute("insert into etichette(nome) values(?)", (nome,)).lastrowid, nome


def _scrivi_eventi(lista):
    """Solo la cronologia, tutta insieme e senza commit: lista di (nome, contatto_id, dati)."""
    adesso, uid = ora(), g.utente["id"]
    db().executemany("insert into eventi(quando, nome, contatto_id, utente_id, dati) values(?,?,?,?,?)",
                     [(adesso, n, c, uid, json.dumps(dd, ensure_ascii=False)) for n, c, dd in lista])


def _operazione(azione, dettaglio, quanti, fatti, saltati, esito, automazioni=False):
    db().execute("insert into contatti_operazioni(quando, chi, chi_id, azione, dettaglio, quanti, fatti, saltati, esito, automazioni) values(?,?,?,?,?,?,?,?,?,?)",
                 (ora(), g.utente["nome"], g.utente["id"], azione, str(dettaglio)[:300], quanti, fatti, saltati, esito, 1 if automazioni else 0))
    db().commit()


def _in(ids):
    return ",".join("?" * len(ids))


def _bl_etichetta_aggiungi(ids, j, cat):
    nome = testo(j, "nome", 40)
    if not nome:
        raise _Rifiuto("Scrivi il nome dell'etichetta da aggiungere.")
    eid, nome = _etichetta(nome)
    gia = {r["contatto_id"] for pezzo in _a_pezzi(ids)
           for r in righe(f"select contatto_id from contatti_etichette where etichetta_id=? and contatto_id in ({_in(pezzo)})", [eid] + pezzo)}
    nuovi = [i for i in ids if i not in gia]
    db().executemany("insert or ignore into contatti_etichette values(?,?)", [(i, eid) for i in nuovi])
    return len(nuovi), len(gia), f"«{nome}»", [("etichetta_aggiunta", i, {"etichetta": nome}) for i in nuovi]


def _bl_etichetta_togli(ids, j, cat):
    e = None
    if str(j.get("etichetta_id") or "").isdigit():
        e = una("select id, nome from etichette where id=?", (int(j["etichetta_id"]),))
    elif testo(j, "nome", 40):
        e = una("select id, nome from etichette where nome=? collate nocase", (testo(j, "nome", 40),))
    if not e:
        raise _Rifiuto("Scegli quale etichetta togliere.")
    tolte = sum(db().execute(f"delete from contatti_etichette where etichetta_id=? and contatto_id in ({_in(pezzo)})", [e["id"]] + pezzo).rowcount
                for pezzo in _a_pezzi(ids))
    return tolte, len(ids) - tolte, f"«{e['nome']}»", []


def _bl_stato(ids, j, cat):
    stato = testo(j, "stato", 20)
    if stato not in STATI:
        raise _Rifiuto("Stato non valido: scegli fra Contatto, Interessato, Iscritto ed Ex iscritto.")
    cambiare = [r["id"] for pezzo in _a_pezzi(ids) for r in righe(f"select id from contatti where stato<>? and id in ({_in(pezzo)})", [stato] + pezzo)]
    adesso = ora()
    for pezzo in _a_pezzi(cambiare):
        db().execute(f"update contatti set stato=?, aggiornato=? where id in ({_in(pezzo)})", [stato, adesso] + pezzo)
    return len(cambiare), len(ids) - len(cambiare), f"→ {STATI[stato]}", [("stato_cambiato", i, {"stato": stato}) for i in cambiare]


def _bl_campo(ids, j, cat):
    k, d, adesso = str(j.get("campo") or ""), db(), ora()
    if k in CAMPI_BLOCCO:
        v = testo(j, "valore", CAMPI[k])
        for pezzo in _a_pezzi(ids):
            d.execute(f"update contatti set {'uo' if k == 'uo' else 'profilo'}=?, aggiornato=? where id in ({_in(pezzo)})", [v, adesso] + pezzo)
        return len(ids), 0, f"{CAMPI_BLOCCO[k]}: " + (f"«{v}»" if v else "svuotato"), []
    f = cat.get(k)
    if not f or not f["campo"]:
        raise _Rifiuto("Scegli quale campo impostare.")
    v, err = campi.pulisci(f["campo"], j.get("valore"))
    if err:
        raise _Rifiuto(err + ".")
    cid = f["campo"]["id"]
    for pezzo in _a_pezzi(ids):
        if v == "":
            d.execute(f"delete from campi_valori where campo_id=? and contatto_id in ({_in(pezzo)})", [cid] + pezzo)
        else:
            d.executemany("insert into campi_valori(contatto_id, campo_id, valore) values(?,?,?) "
                          "on conflict(contatto_id, campo_id) do update set valore=excluded.valore", [(i, cid, v) for i in pezzo])
        d.execute(f"update contatti set aggiornato=? where id in ({_in(pezzo)})", [adesso] + pezzo)
    return len(ids), 0, f"{f['nome']}: " + (f"«{campi.mostra(f['campo'], v)[:80]}»" if v else "svuotato"), []


def _bl_elimina(ids, j, cat):
    if j.get("quanti") != len(ids):
        raise _Rifiuto(f"Per sicurezza serve la conferma del numero esatto: i contatti da eliminare sono {len(ids)}. Controlla e conferma di nuovo.", 409, quanti=len(ids))
    d = db()
    tenuti = {r["contatto_id"] for pezzo in _a_pezzi(ids)
              for r in righe(f"select contatto_id from utenti where contatto_id in ({_in(pezzo)})", pezzo)}
    via = [i for i in ids if i not in tenuti]
    for pezzo in _a_pezzi(via):
        s = _in(pezzo)
        d.execute(f"update contatti_attivita set contatto_id=null where contatto_id in ({s})", pezzo)
        for tabella in ("contatti_note", "contatti_etichette", "eventi", "campi_valori"):   # nomi fissi, scritti qui
            d.execute(f"delete from {tabella} where contatto_id in ({s})", pezzo)
        d.execute(f"delete from contatti where id in ({s})", pezzo)
    return len(via), len(tenuti), ("" if not tenuti else f"{len(tenuti)} non eliminati perché hanno un profilo sulla piattaforma"), []


_BLOCCO = {"etichetta_aggiungi": _bl_etichetta_aggiungi, "etichetta_togli": _bl_etichetta_togli, "stato": _bl_stato,
           "campo": _bl_campo, "elimina": _bl_elimina}


@bp.route("/api/contatti/blocco", methods=["POST"])
@solo_team
def blocco():
    """Un'azione su tanti contatti: {azione, ids | tutti+q+filtro, …}. Tutto in una transazione; poi una riga nel registro delle operazioni."""
    j, cat = _json(), _catalogo()
    az = testo(j, "azione", 30)
    if az not in _BLOCCO:
        return errore("Azione non riconosciuta: ricarica la pagina.")
    if az == "elimina" and g.utente["ruolo"] != "admin":
        return errore("Eliminare tanti contatti insieme lo può fare solo un amministratore.", 403)
    try:
        ids = _selezione(j, cat)
    except ValueError as e:
        return errore(str(e))
    if not ids:
        return errore("Nessun contatto scelto: spunta almeno una riga.")
    auto = _con_automazioni(j.get("automazioni"), len(ids)) and az in ("etichetta_aggiungi", "stato")
    d = db()
    d.execute("pragma synchronous=normal")
    try:
        fatti, saltati, dettaglio, eventi = _BLOCCO[az](ids, j, cat)
        if eventi and not auto:
            _scrivi_eventi(eventi)
        d.commit()
    except _Rifiuto as e:
        d.rollback()
        return jsonify(errore=e.msg, **e.altro), e.codice
    except Exception:
        d.rollback()
        _operazione(az, "", len(ids), 0, 0, "non riuscita: non è stato cambiato niente")
        return errore("L'operazione non è riuscita e non è stato cambiato niente. Riprova tra poco.", 500)
    if auto:
        for nome_ev, cid, dati in eventi:
            evento(nome_ev, cid, **dati)
    _operazione(az, dettaglio, len(ids), fatti, saltati, "riuscita", auto)
    if az == "elimina":
        registro("eliminati contatti in blocco", f"{fatti} contatti")
    return jsonify(ok=True, quanti=len(ids), fatti=fatti, saltati=saltati, dettaglio=dettaglio, automazioni=auto)


INTESTAZIONI_CSV = {"ultima_attivita": "ultima attività", "aggiornato": "ultima modifica"}


@bp.route("/api/contatti/blocco/esporta", methods=["POST"])
@solo_team
def blocco_esporta():
    """CSV dei contatti scelti (o di tutti i risultati) con le colonne della vista, nello stesso ordine."""
    j, cat = _json(), _catalogo()
    try:
        colonne = _colonne(j.get("colonne"), cat)
        if j.get("tutti") is True:
            dove, par = _dove_tutto(j, cat)
            ordine_sql, par_o = _ordine(j.get("ordine"), j.get("verso"), cat)
            ids = [r["id"] for r in righe(f"select c.id from contatti c{dove} order by {ordine_sql}", par + par_o)]
        else:
            ids = _selezione(j, cat)
    except ValueError as e:
        return errore(str(e))
    if not ids:
        return errore("Nessun contatto da esportare.")
    per_id = {}
    for pezzo in _a_pezzi(ids):
        for c in _completa(righe(f"{SELEZIONE} where c.id in ({_in(pezzo)})", pezzo), colonne, cat):
            per_id[c["id"]] = c
    cc = [per_id[i] for i in ids if i in per_id]
    if j.get("tutti") is not True:
        cc.sort(key=lambda c: ((c["cognome"] or "").lower(), (c["nome"] or "").lower(), c["id"]))
    testa = []
    for k in colonne:
        testa += ["cognome", "nome"] if k == "persona" else [INTESTAZIONI_CSV.get(k, k) if k in dict((s[0], 1) for s in STANDARD) else cat[k]["nome"]]
    out = [testa]
    for c in cc:
        r = []
        for k in colonne:
            if k == "persona":
                r += [c["cognome"], c["nome"]]
            elif k == "etichette":
                r.append(", ".join(e["nome"] for e in c["etichette"]))
            elif k in ("creato", "aggiornato"):
                r.append((c[k] or "")[:10])
            elif k.startswith("cf_"):
                r.append(c["campi"].get(k, ""))
            else:
                r.append(c.get(k))
        out.append(r)
    registro("esportati contatti", f"{len(cc)} righe")
    _operazione("esporta", f"{len(colonne)} colonne", len(cc), len(cc), 0, "riuscita")
    return _csv(out, f"contatti-{oggi()}.csv")


@bp.route("/api/contatti/operazioni")
@solo_team
def operazioni():
    """Il registro delle operazioni in blocco e la cronologia delle importazioni."""
    oo = righe("select id, quando, chi, azione, dettaglio, quanti, fatti, saltati, esito, automazioni from contatti_operazioni order by id desc limit 200")
    for o in oo:
        o["nome"] = AZIONI_BLOCCO.get(o["azione"], o["azione"])
    ii = righe("select id, quando, chi, file, trovati, creati, aggiornati, uguali, scartati, motivi, secondi, automazioni from contatti_importazioni order by id desc limit 100")
    for i in ii:
        i["motivi"] = json.loads(i["motivi"] or "[]")
    return jsonify(operazioni=oo, importazioni=ii)


# ---------------------------------------------------------------- CSV: importazione
#
# Quattro passi, sempre con la stessa rotta: il file viene riletto a ogni passo e non resta sul server.
#   1. carica  2. abbina le colonne (mappa)  3. anteprima con i conteggi  4. conferma=1: scrive.
# La scrittura è una sola transazione. La cronologia di ogni contatto viene scritta come prima (contatto creato,
# etichette, cambio di stato); le automazioni partono una per contatto solo fino a SOGLIA_AUTOMAZIONI righe,
# oppure se lo si chiede con automazioni=1: così 10.000 righe entrano in pochi secondi.

CAMPI_IMP = [("nome", "Nome"), ("cognome", "Cognome"), ("email", "Mail"), ("telefono", "Telefono"), ("matricola", "Matricola"),
             ("uo", "Unità operativa"), ("profilo", "Profilo"), ("stato", "Stato"), ("etichette", "Etichette"),
             ("fonte", "Fonte (solo per i nuovi)"), ("creato", "Data di creazione (solo per i nuovi)")]
SINONIMI = {
    "nome": ["nome", "name", "nomebattesimo", "firstname", "givenname"],
    "cognome": ["cognome", "surname", "lastname", "familyname"],
    "email": ["email", "mail", "posta", "postaelettronica", "indirizzoemail", "indirizzomail", "emailaddress"],
    "telefono": ["telefono", "tel", "cellulare", "cell", "numero", "numeroditelefono", "phone", "mobile", "phonenumber", "mobilephone"],
    "matricola": ["matricola", "matr", "codice", "codicedipendente"],
    "uo": ["uo", "unitaoperativa", "unita", "reparto", "servizio", "struttura", "sede"],
    "profilo": ["profilo", "qualifica", "profiloprofessionale", "ruolo", "mansione"],
    "stato": ["stato", "status"],
    "etichette": ["etichette", "etichetta", "tag", "tags"],
    "fonte": ["fonte", "source", "provenienza", "origine"],
    "creato": ["creato", "created", "createdat", "datecreated", "createdon", "datacreazione", "datadicreazione", "creatoil"],
}
PIU_VOLTE = ("etichette", "nuovo")   # gli unici abbinamenti che più colonne possono condividere
STATI_IMP = {"contatto": "contatto", "interessato": "interessato", "interessata": "interessato", "iscritto": "iscritto",
             "iscritta": "iscritto", "ex": "ex", "exiscritto": "ex", "exiscritta": "ex"}
MAX_RIGHE, MAX_BYTE = 50000, 20 * 1024 * 1024


def _chiave(s):
    s = str(s or "").lower()
    for a, b in (("à", "a"), ("è", "e"), ("é", "e"), ("ì", "i"), ("ò", "o"), ("ù", "u")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]", "", s)


def _leggi_csv(grezzo):
    """-> (intestazioni, righe) oppure solleva ValueError con una frase per l'utente."""
    if len(grezzo) > MAX_BYTE:
        raise ValueError(f"Il file è troppo grande (massimo {MAX_BYTE // 1024 // 1024} MB): dividilo in più file.")
    if b"\x00" in grezzo[:2000] or grezzo[:2] == b"PK":
        raise ValueError("Questo non è un file CSV. Da Excel scegli «Salva con nome» e poi «CSV (delimitato dal separatore di elenco)».")
    try:
        t = grezzo.decode("utf-8-sig")
    except UnicodeDecodeError:
        t = grezzo.decode("cp1252", errors="replace")
    t = t.replace("\r\n", "\n").replace("\r", "\n").lstrip("\n")
    sep = None
    if t[:4].lower() == "sep=" and len(t) > 5:
        sep, t = t[4], t.split("\n", 1)[1] if "\n" in t else ""
    prima = t.split("\n", 1)[0]
    sep = sep or max(";,\t|", key=prima.count)
    rr = [[c.strip() for c in r] for r in csv.reader(io.StringIO(t), delimiter=sep)]
    rr = [r for r in rr if any(r)]
    if len(rr) < 2:
        raise ValueError("Nel file serve una prima riga con i nomi delle colonne e almeno una riga di dati.")
    if len(rr) - 1 > MAX_RIGHE:
        raise ValueError(f"Il file ha più di {MAX_RIGHE} righe: dividilo in più file.")
    return rr[0], rr[1:]


def _mappa_automatica(intestazioni):
    """Propone l'abbinamento dai nomi delle colonne: prima il nome esatto di un dato di base, poi un campo personalizzato
    con quel nome, poi i sinonimi (anche inglesi: First Name, Last Name, Phone, Tags, Created…)."""
    personali = {}
    for c in campi.definizioni():
        personali.setdefault(_chiave(c["nome"]), c)
        personali.setdefault(_chiave(c["chiave"]), c)
    m, usati = {}, set()
    for i, h in enumerate(intestazioni):
        k = _chiave(h)
        if not k:
            continue
        scelta = k if k in SINONIMI else f"cf_{personali[k]['id']}" if k in personali else \
            next((campo for campo, nomi in SINONIMI.items() if k in nomi), None)
        if scelta and scelta not in usati:
            m[i] = scelta
            usati.add(scelta)
    return m


def _data_ora(s):
    """Una data scritta in un file (2024-03-05, 2024-03-05 10:30, 05/03/2024 10:30) -> ISO, oppure None."""
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})(?:[T ](\d{1,2}):(\d{2})(?::(\d{2}))?.*)?", s)
    if m:
        a, me, gi = m.group(1), m.group(2), m.group(3)
    else:
        m = re.fullmatch(r"(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{4})(?:[ ,T]+(\d{1,2})[:.](\d{2})(?:[:.](\d{2}))?.*)?", s)
        if not m:
            return None
        a, me, gi = m.group(3), m.group(2), m.group(1)
    try:
        d = datetime(int(a), int(me), int(gi), int(m.group(4) or 0), int(m.group(5) or 0), int(m.group(6) or 0))
    except ValueError:
        return None
    return min(d, datetime.now()).isoformat(timespec="seconds")


def _analizza(dati, mappa, aggiorna, per_tutti="", intestazioni=()):
    """Decide riga per riga: crea, aggiorna, uguale (c'è già e non cambia nulla), salta. -> (righe analizzate, avvisi)
    mappa: {indice di colonna: dato di base | 'etichette' | 'cf_<id>' | 'nuovo'}."""
    personali = {f"cf_{c['id']}": c for c in campi.definizioni()}
    semplici, col_et, col_cf = {}, [], []
    for i, t in mappa.items():
        if t == "etichette":
            col_et.append(i)
        elif t == "nuovo":
            col_cf.append((i, f"nuovo_{i}", dict(id=None, nome=(intestazioni[i] if i < len(intestazioni) else "") or f"Colonna {i + 1}", tipo="testo", opzioni=[])))
        elif t in personali:
            col_cf.append((i, t, personali[t]))
        else:
            semplici[t] = i
    per_mail, per_matr = {}, {}
    for c in righe("select * from contatti"):
        if c["email"]:
            per_mail[c["email"].lower()] = c
        elif c["matricola"]:
            per_matr.setdefault(c["matricola"].lower(), c)
    etich = {}
    for r in righe("select ce.contatto_id, lower(e.nome) n from contatti_etichette ce join etichette e on e.id=ce.etichetta_id"):
        etich.setdefault(r["contatto_id"], set()).add(r["n"])
    attuali, ids_cf = {}, [c["id"] for _, _, c in col_cf if c["id"]]
    if ids_cf:
        for r in righe(f"select contatto_id, campo_id, valore from campi_valori where campo_id in ({','.join('?' * len(ids_cf))})", ids_cf):
            attuali[(r["contatto_id"], r["campo_id"])] = r["valore"]
    spazi = re.compile(r"\s+")
    visti, out, avvisi = {}, [], {}
    for n, riga in enumerate(dati, start=2):
        lung_riga = len(riga)
        v = {campo: (riga[i] if i < lung_riga else "") for campo, i in semplici.items()}
        d = {k: spazi.sub(" ", v.get(k, "")).strip()[:lung] for k, lung in CAMPI.items()}
        d["email"] = d["email"].lower()
        x = dict(riga=n, dati=d, azione="crea", motivo="", cambi=[], id=None, valori={})
        out.append(x)
        stato = _chiave(v.get("stato", ""))
        d["stato"] = STATI_IMP.get(stato, "")
        if stato and not d["stato"]:
            x["motivo"] = f"stato «{v.get('stato', '')[:20]}» non riconosciuto: lasciato com'è"
        d["etichette"] = []
        for cella in [riga[i] if i < lung_riga else "" for i in col_et] + [per_tutti]:
            for e in re.split(r"[,|;]", cella) if cella else ():
                e = spazi.sub(" ", e).strip()[:40]
                if e and e.lower() not in [y.lower() for y in d["etichette"]]:
                    d["etichette"].append(e)
        if not (d["nome"] or d["cognome"] or d["email"]):
            x.update(azione="salta", motivo="manca il nome e manca la mail")
            continue
        if d["email"] and not EMAIL.fullmatch(d["email"]):
            x.update(azione="salta", motivo="la mail non è scritta bene")
            continue
        chiave = ("m", d["email"]) if d["email"] else ("n", d["matricola"].lower()) if d["matricola"] else None
        if chiave and chiave in visti:
            x.update(azione="salta", motivo=f"doppione della riga {visti[chiave]}")
            continue
        if chiave:
            visti[chiave] = n
        for i, k, campo_ in col_cf:
            cella = riga[i] if i < lung_riga else ""
            if not cella:
                continue
            val, err = campi.pulisci(campo_, cella, largo=True)
            if err:
                a = avvisi.setdefault(campo_["nome"], dict(campo=campo_["nome"], n=0, esempio=err))
                a["n"] += 1
            elif val:
                x["valori"][k] = val
        c = per_mail.get(d["email"]) if d["email"] else per_matr.get(d["matricola"].lower()) if d["matricola"] else None
        if not c:
            d["fonte"] = spazi.sub(" ", v.get("fonte", "")).strip()[:40]
            d["creato"] = ""
            if v.get("creato"):
                d["creato"] = _data_ora(v["creato"].strip()) or ""
                if not d["creato"]:
                    a = avvisi.setdefault("Data di creazione", dict(campo="Data di creazione", n=0, esempio=f"«{v['creato'][:30]}» non è una data che riconosco: uso la data di oggi"))
                    a["n"] += 1
            if not chiave:
                x["motivo"] = x["motivo"] or "senza mail: se c'è già non posso riconoscerlo"
            continue
        x["id"] = c["id"]
        x["cambi"] = [k for k in list(CAMPI) + ["stato"] if k != "email" and d[k] and d[k] != (c[k] or "")]
        x["nuove_etichette"] = [e for e in d["etichette"] if e.lower() not in etich.get(c["id"], ())]
        if x["nuove_etichette"]:
            x["cambi"].append("etichette")
        x["valori"] = {k: val for k, val in x["valori"].items() if not k.startswith("cf_") or attuali.get((c["id"], int(k[3:])), "") != val}
        x["cambi"] += list(x["valori"])
        if not x["cambi"]:
            x.update(azione="uguale", motivo="c'è già, niente da cambiare")
        elif aggiorna:
            x["azione"] = "aggiorna"
        else:
            x.update(azione="salta", motivo="c'è già (hai scelto di non aggiornare)")
    return out, sorted(avvisi.values(), key=lambda a: -a["n"])


def _opzioni_mappa():
    """Le voci del menu «abbina a…», a gruppi: dati di base, poi i campi personalizzati per cartella."""
    gruppi = [dict(nome="Dati del contatto", voci=[list(x) for x in CAMPI_IMP])]
    for c in campi.definizioni():
        if len(gruppi) == 1 or gruppi[-1]["nome"] != c["cartella"]:
            gruppi.append(dict(nome=c["cartella"], voci=[]))
        gruppi[-1]["voci"].append([f"cf_{c['id']}", f"{c['nome']} ({campi.TIPI[c['tipo']].lower()})"])
    return gruppi


@bp.route("/api/contatti/importa", methods=["POST"])
@solo_team
def importa():
    """Senza conferma=1 restituisce l'anteprima; con conferma=1 scrive. Il file viene riletto ogni volta, non resta sul server."""
    inizio = time.perf_counter()
    f = request.files.get("file")
    if not f or not f.filename:
        return errore("Scegli un file CSV da caricare.")
    if not f.filename.lower().endswith((".csv", ".txt")):
        return errore("Serve un file .csv. Da Excel: «Salva con nome» e poi «CSV (delimitato dal separatore di elenco)».")
    try:
        intestazioni, dati = _leggi_csv(f.read(MAX_BYTE + 1))
    except ValueError as e:
        return errore(str(e))
    except csv.Error:
        return errore("Il file non si legge come CSV: controlla che sia stato salvato nel formato giusto.")
    conferma = request.form.get("conferma") == "1"
    validi = [k for k, _ in CAMPI_IMP] + [f"cf_{c['id']}" for c in campi.definizioni()] + ["nuovo"]
    if request.form.get("mappa"):
        try:
            grezza = json.loads(request.form["mappa"])
            mappa = {int(i): c for i, c in grezza.items() if c in validi and 0 <= int(i) < len(intestazioni)}
        except (ValueError, AttributeError, TypeError):
            return errore("L'abbinamento delle colonne non è leggibile: ricarica il file.")
        doppi = {c for c in mappa.values() if c not in PIU_VOLTE and list(mappa.values()).count(c) > 1}
        if doppi:
            nomi = {k: v for gr in _opzioni_mappa() for k, v in gr["voci"]}
            return errore(f"Hai abbinato due colonne a «{nomi[sorted(doppi)[0]]}»: lasciane una sola.")
    else:
        mappa = _mappa_automatica(intestazioni)
    nuovi_campi = [(intestazioni[i] or "").strip()[:60] for i, c in sorted(mappa.items()) if c == "nuovo"]
    if nuovi_campi and g.utente["ruolo"] != "admin":
        return errore("I campi nuovi li può creare solo un amministratore: abbina la colonna a un campo che c'è già, oppure ignorala.", 403)
    if any(not n for n in nuovi_campi):
        return errore("Una colonna senza nome non può diventare un campo nuovo: abbinala a un campo che c'è già, oppure ignorala.")
    d = db()
    d.execute("pragma synchronous=normal")
    if conferma and nuovi_campi:   # i campi nuovi nascono nella stessa transazione dei dati: se l'importazione salta, non restano
        for i, c in list(mappa.items()):
            if c == "nuovo":
                mappa[i] = f"cf_{campi.crea_campo(intestazioni[i], 'testo', 'Importati')['id']}"
    aggiorna, per_tutti = request.form.get("aggiorna", "1") == "1", testo(request.form, "etichetta", 40)
    if not {"nome", "cognome", "email"} & set(mappa.values()):
        analisi, avvisi = [], []
        avviso = "Non trovo le colonne del nome o della mail: abbinale qui sotto, poi l'anteprima si aggiorna."
    else:
        analisi, avvisi = _analizza(dati, mappa, aggiorna, per_tutti, intestazioni)
        avviso = ""
    conti = {k: 0 for k in ("crea", "aggiorna", "uguale", "salta")}
    motivi = {}
    for x in analisi:
        conti[x["azione"]] += 1
        if x["azione"] == "salta":
            m = "doppione di un'altra riga del file" if x["motivo"].startswith("doppione") else x["motivo"]
            motivi[m] = motivi.get(m, 0) + 1
    motivi = sorted(([m, n] for m, n in motivi.items()), key=lambda x: -x[1])
    da_scrivere = conti["crea"] + conti["aggiorna"]
    auto = _con_automazioni(request.form.get("automazioni"), da_scrivere)

    if not conferma:
        nomi_cambi = {k: v for gr in _opzioni_mappa() for k, v in gr["voci"]}
        nomi_cambi.update({f"nuovo_{i}": intestazioni[i] for i, c in mappa.items() if c == "nuovo"})
        return jsonify(colonne=intestazioni, mappa={str(i): c for i, c in mappa.items()}, campi=CAMPI_IMP, gruppi_campi=_opzioni_mappa(),
                       conti=conti, righe_totali=len(dati), avviso=avviso, motivi=motivi, avvisi=avvisi, nuovi_campi=nuovi_campi,
                       nomi_cambi=nomi_cambi, automazioni=auto, soglia_automazioni=SOGLIA_AUTOMAZIONI, puo_creare_campi=g.utente["ruolo"] == "admin",
                       esempi=[[r[i] if i < len(r) else "" for r in dati[:3]] for i in range(len(intestazioni))],
                       righe=[dict(riga=x["riga"], azione=x["azione"], motivo=x["motivo"], cambi=x["cambi"], nome=_nome(x["dati"]),
                                   email=x["dati"]["email"], uo=x["dati"]["uo"]) for x in analisi[:200]],
                       scartate=[dict(riga=x["riga"], nome=_nome(x["dati"]) if (x["dati"]["nome"] or x["dati"]["cognome"] or x["dati"]["email"]) else "",
                                      email=x["dati"]["email"], motivo=x["motivo"]) for x in analisi if x["azione"] == "salta"][:200])

    if avviso:
        d.rollback()
        return errore(avviso)
    if not da_scrivere:
        d.rollback()
        return errore("In questo file non c'è niente di nuovo da importare.")
    adesso, eventi, legami, valori = ora(), [], [], []
    try:
        per_nome = {r["nome"].lower(): (r["id"], r["nome"]) for r in righe("select id, nome from etichette order by id desc")}

        def etichetta(nome):
            if nome.lower() not in per_nome:
                per_nome[nome.lower()] = (d.execute("insert into etichette(nome) values(?)", (nome,)).lastrowid, nome)
            return per_nome[nome.lower()]

        for x in analisi:
            v = x["dati"]
            if x["azione"] == "crea":
                fonte = v.get("fonte") or "importazione"
                cid = x["id"] = d.execute(
                    "insert into contatti(nome, cognome, email, telefono, matricola, uo, profilo, stato, fonte, creato, aggiornato) values(?,?,?,?,?,?,?,?,?,?,?)",
                    (v["nome"], v["cognome"], v["email"] or None, v["telefono"] or None, v["matricola"] or None, v["uo"] or None, v["profilo"] or None,
                     v["stato"] or "contatto", fonte, v.get("creato") or adesso, adesso)).lastrowid
                eventi.append(("contatto_creato", cid, {"fonte": fonte}))
                nuove = v["etichette"]
            elif x["azione"] == "aggiorna":
                cid, base = x["id"], [k for k in x["cambi"] if k in CAMPI or k == "stato"]
                if base:   # i nomi delle colonne vengono da CAMPI, mai dal file
                    d.execute(f"update contatti set {', '.join(k + '=?' for k in base)}, aggiornato=? where id=?", [v[k] for k in base] + [adesso, cid])
                elif x["valori"]:
                    d.execute("update contatti set aggiornato=? where id=?", (adesso, cid))
                if "stato" in base:
                    eventi.append(("stato_cambiato", cid, {"stato": v["stato"]}))
                nuove = x.get("nuove_etichette", [])
            else:
                continue
            for e in nuove:
                eid, nome_e = etichetta(e)
                legami.append((cid, eid))
                eventi.append(("etichetta_aggiunta", cid, {"etichetta": nome_e}))
            valori += [(cid, int(k[3:]), val) for k, val in x["valori"].items()]
        d.executemany("insert or ignore into contatti_etichette values(?,?)", legami)
        d.executemany("insert into campi_valori(contatto_id, campo_id, valore) values(?,?,?) "
                      "on conflict(contatto_id, campo_id) do update set valore=excluded.valore", valori)
        if not auto:
            _scrivi_eventi(eventi)
        secondi = round(time.perf_counter() - inizio, 2)
        imp_id = d.execute("insert into contatti_importazioni(quando, chi, chi_id, file, trovati, creati, aggiornati, uguali, scartati, motivi, secondi, automazioni) "
                           "values(?,?,?,?,?,?,?,?,?,?,?,?)",
                           (adesso, g.utente["nome"], g.utente["id"], f.filename[:120], len(dati), conti["crea"], conti["aggiorna"], conti["uguale"], conti["salta"],
                            json.dumps(motivi + [[f"{a['campo']}: valore non accettato", a["n"]] for a in avvisi], ensure_ascii=False), secondi, 1 if auto else 0)).lastrowid
        d.commit()
    except Exception:
        d.rollback()
        g.pop("_campi", None)
        return errore("L'importazione non è riuscita e non è stato scritto niente. Controlla il file e riprova.", 500)
    if auto:   # come faceva la vecchia importazione: un evento per volta, con le automazioni collegate
        for nome_ev, cid, dati_ev in eventi:
            evento(nome_ev, cid, **dati_ev)
    registro("importati contatti", f"{f.filename[:80]}: {conti['crea']} nuovi, {conti['aggiorna']} aggiornati, {conti['salta']} saltati")
    return jsonify(ok=True, conti=conti, secondi=round(time.perf_counter() - inizio, 2), automazioni=auto, importazione=imp_id,
                   nuovi_campi=nuovi_campi, motivi=motivi, avvisi=avvisi)


# ---------------------------------------------------------------- automazioni e cruscotto

def _scelte_team():
    return [("", "Tutto il team (nessuno in particolare)")] + [(str(u["id"]), u["nome"]) for u in _team()]


@azione("attivita", "Crea un'attività per il team", [
    dict(nome="titolo", etichetta="Che cosa c'è da fare (con {nome} metti il nome del contatto)", tipo="testo"),
    dict(nome="giorni", etichetta="Giorni alla scadenza", tipo="testo"),
    dict(nome="assegnata_a", etichetta="Assegnata a", tipo="scelta", scelte=_scelte_team)])
def _az_attivita(contatto_id, p, _dati):
    c = _contatto(contatto_id) if contatto_id else None
    titolo = re.sub(r"\s+", " ", str(p.get("titolo") or "").strip() or "Ricontattare {nome}")
    titolo = titolo.replace("{nome}", _nome(c) if c else "il contatto")[:200]
    try:
        giorni = min(365, max(0, int(str(p.get("giorni") or "").strip() or 3)))
    except ValueError:
        giorni = 3
    a = str(p.get("assegnata_a") or "")
    a = int(a) if a.isdigit() and una("select 1 from utenti where id=? and ruolo in ('admin','team') and attivo=1", (int(a),)) else None
    scadenza = (date.today() + timedelta(days=giorni)).isoformat()
    db().execute("insert into contatti_attivita(titolo, scadenza, assegnata_a, contatto_id, creata, creata_da) values(?,?,?,?,?,?)",
                 (titolo, scadenza, a, c["id"] if c else None, ora(), "automazione"))
    db().commit()
    return f"creata, scade il {scadenza[8:10]}/{scadenza[5:7]}"


@riquadro
def _riquadri():
    da = (date.today() - timedelta(days=30)).isoformat()
    n = una("select count(*) tutti, coalesce(sum(stato='iscritto'),0) iscritti, coalesce(sum(creato>=?),0) nuovi from contatti", (da,))
    scadute = una("select count(*) n from contatti_attivita where fatta=0 and coalesce(scadenza,'')<>'' and scadenza<?", (oggi(),))["n"]
    return [
        dict(titolo="Contatti", valore=n["tutti"], nota="persone in archivio", vista="contatti"),
        dict(titolo="Iscritti", valore=n["iscritti"], nota=f"{round(100 * n['iscritti'] / n['tutti'])}% dei contatti" if n["tutti"] else "", vista="percorso", tono="bene" if n["iscritti"] else ""),
        dict(titolo="Nuovi contatti", valore=n["nuovi"], nota="negli ultimi 30 giorni", vista="contatti"),
        dict(titolo="Attività scadute", valore=scadute, nota="da fare subito" if scadute else "tutto in pari", vista="attivita", tono="attenzione" if scadute else ""),
    ]
