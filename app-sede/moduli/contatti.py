"""Contatti — il cuore del CRM: elenco, scheda, percorso, attività del team, importazione ed esportazione CSV.

Tutto è riservato al team: un socio non vede mai i dati di altre persone.
Le tabelle contatti, etichette e contatti_etichette sono del nucleo; qui ci sono note e attività.
"""
import csv
import io
import json
import re
from datetime import date, timedelta

from flask import Blueprint, Response, g, jsonify, request

import nucleo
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
        attivita=_attivita("a.contatto_id=?", [cid], limite=100), oggi=oggi(), **rif)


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


# ---------------------------------------------------------------- CSV: importazione

CAMPI_IMP = [("nome", "Nome"), ("cognome", "Cognome"), ("email", "Mail"), ("telefono", "Telefono"), ("matricola", "Matricola"),
             ("uo", "Unità operativa"), ("profilo", "Profilo"), ("stato", "Stato"), ("etichette", "Etichette")]
SINONIMI = {
    "nome": ["nome", "name", "nomebattesimo", "firstname"],
    "cognome": ["cognome", "surname", "lastname"],
    "email": ["email", "mail", "posta", "postaelettronica", "indirizzoemail", "indirizzomail", "emailaddress"],
    "telefono": ["telefono", "tel", "cellulare", "cell", "numero", "numeroditelefono", "phone", "mobile"],
    "matricola": ["matricola", "matr", "codice", "codicedipendente"],
    "uo": ["uo", "unitaoperativa", "unita", "reparto", "servizio", "struttura", "sede"],
    "profilo": ["profilo", "qualifica", "profiloprofessionale", "ruolo", "mansione"],
    "stato": ["stato", "status"],
    "etichette": ["etichette", "etichetta", "tag", "tags"],
}
STATI_IMP = {"contatto": "contatto", "interessato": "interessato", "interessata": "interessato", "iscritto": "iscritto",
             "iscritta": "iscritto", "ex": "ex", "exiscritto": "ex", "exiscritta": "ex"}
MAX_RIGHE, MAX_BYTE = 5000, 3 * 1024 * 1024


def _chiave(s):
    s = str(s or "").lower()
    for a, b in (("à", "a"), ("è", "e"), ("é", "e"), ("ì", "i"), ("ò", "o"), ("ù", "u")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]", "", s)


def _leggi_csv(grezzo):
    """-> (intestazioni, righe) oppure solleva ValueError con una frase per l'utente."""
    if len(grezzo) > MAX_BYTE:
        raise ValueError("Il file è troppo grande (massimo 3 MB): dividilo in più file.")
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
    m, usati = {}, set()
    for i, h in enumerate(intestazioni):
        k = _chiave(h)
        for campo, nomi in SINONIMI.items():
            if k in nomi and campo not in usati:
                m[i] = campo
                usati.add(campo)
                break
    return m


def _analizza(dati, mappa, aggiorna, per_tutti=""):
    """Decide riga per riga: crea, aggiorna, uguale (c'è già e non cambia nulla), salta."""
    per_mail, per_matr = {}, {}
    for c in righe("select * from contatti"):
        if c["email"]:
            per_mail[c["email"].lower()] = c
        elif c["matricola"]:
            per_matr.setdefault(c["matricola"].lower(), c)
    etich = {}
    for r in righe("select ce.contatto_id, lower(e.nome) n from contatti_etichette ce join etichette e on e.id=ce.etichetta_id"):
        etich.setdefault(r["contatto_id"], set()).add(r["n"])
    visti, out = {}, []
    for n, riga in enumerate(dati, start=2):
        v = {campo: (riga[i] if i < len(riga) else "") for i, campo in mappa.items()}
        d = {k: re.sub(r"\s+", " ", v.get(k, "")).strip()[:lung] for k, lung in CAMPI.items()}
        d["email"] = d["email"].lower()
        x = dict(riga=n, dati=d, azione="crea", motivo="", cambi=[], id=None)
        out.append(x)
        stato = _chiave(v.get("stato", ""))
        d["stato"] = STATI_IMP.get(stato, "")
        if stato and not d["stato"]:
            x["motivo"] = f"stato «{v.get('stato', '')[:20]}» non riconosciuto: lasciato com'è"
        d["etichette"] = []
        for e in re.split(r"[,|]", v.get("etichette", "")) + [per_tutti]:
            e = re.sub(r"\s+", " ", e).strip()[:40]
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
        c = per_mail.get(d["email"]) if d["email"] else per_matr.get(d["matricola"].lower()) if d["matricola"] else None
        if not c:
            if not chiave:
                x["motivo"] = x["motivo"] or "senza mail: se c'è già non posso riconoscerlo"
            continue
        x["id"] = c["id"]
        x["cambi"] = [k for k in list(CAMPI) + ["stato"] if k != "email" and d[k] and d[k] != (c[k] or "")]
        x["nuove_etichette"] = [e for e in d["etichette"] if e.lower() not in etich.get(c["id"], ())]
        if x["nuove_etichette"]:
            x["cambi"].append("etichette")
        if not x["cambi"]:
            x.update(azione="uguale", motivo="c'è già, niente da cambiare")
        elif aggiorna:
            x["azione"] = "aggiorna"
        else:
            x.update(azione="salta", motivo="c'è già (hai scelto di non aggiornare)")
    return out


@bp.route("/api/contatti/importa", methods=["POST"])
@solo_team
def importa():
    """Senza conferma=1 restituisce l'anteprima; con conferma=1 scrive. Il file viene riletto ogni volta, non resta sul server."""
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
    validi = [k for k, _ in CAMPI_IMP]
    if request.form.get("mappa"):
        try:
            grezza = json.loads(request.form["mappa"])
            mappa = {int(i): c for i, c in grezza.items() if c in validi and 0 <= int(i) < len(intestazioni)}
        except (ValueError, AttributeError, TypeError):
            return errore("L'abbinamento delle colonne non è leggibile: ricarica il file.")
        doppi = {c for c in mappa.values() if list(mappa.values()).count(c) > 1}
        if doppi:
            nomi = dict(CAMPI_IMP)
            return errore(f"Hai abbinato due colonne a «{nomi[sorted(doppi)[0]]}»: lasciane una sola.")
    else:
        mappa = _mappa_automatica(intestazioni)
    if not {"nome", "cognome", "email"} & set(mappa.values()):
        analisi = []
        avviso = "Non trovo le colonne del nome o della mail: abbinale qui sotto, poi l'anteprima si aggiorna."
    else:
        analisi = _analizza(dati, mappa, request.form.get("aggiorna", "1") == "1", testo(request.form, "etichetta", 40))
        avviso = ""
    conti = {k: sum(1 for x in analisi if x["azione"] == k) for k in ("crea", "aggiorna", "uguale", "salta")}

    if request.form.get("conferma") != "1":
        return jsonify(colonne=intestazioni, mappa={str(i): c for i, c in mappa.items()}, campi=CAMPI_IMP, conti=conti, righe_totali=len(dati),
                       avviso=avviso, esempi=[[r[i] if i < len(r) else "" for r in dati[:3]] for i in range(len(intestazioni))],
                       righe=[dict(riga=x["riga"], azione=x["azione"], motivo=x["motivo"], cambi=x["cambi"], nome=_nome(x["dati"]),
                                   email=x["dati"]["email"], uo=x["dati"]["uo"]) for x in analisi[:200]])

    if avviso:
        return errore(avviso)
    if not conti["crea"] and not conti["aggiorna"]:
        return errore("In questo file non c'è niente di nuovo da importare.")
    d = db()
    d.execute("pragma synchronous=normal")
    for x in analisi:
        v = x["dati"]
        if x["azione"] == "crea":
            x["id"] = nucleo.contatto_per_email(v["email"], v["nome"], v["cognome"], fonte="importazione", telefono=v["telefono"],
                                                matricola=v["matricola"], uo=v["uo"], profilo=v["profilo"], stato=v["stato"])
            for e in v["etichette"]:
                nucleo.metti_etichetta(x["id"], e)
        elif x["azione"] == "aggiorna":
            campi = [k for k in x["cambi"] if k != "etichette"]
            if campi:
                d.execute(f"update contatti set {', '.join(k + '=?' for k in campi)}, aggiornato=? where id=?", [v[k] for k in campi] + [ora(), x["id"]])
                d.commit()
            if "stato" in campi:
                evento("stato_cambiato", x["id"], stato=v["stato"])
            for e in x.get("nuove_etichette", []):
                nucleo.metti_etichetta(x["id"], e)
    registro("importati contatti", f"{f.filename[:80]}: {conti['crea']} nuovi, {conti['aggiorna']} aggiornati, {conti['salta']} saltati")
    return jsonify(ok=True, conti=conti)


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
