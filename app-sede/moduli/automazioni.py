"""Automazioni: «quando succede questo, fai quello».

Le automazioni vivono nella tabella `automazioni` del nucleo ed è il nucleo a farle partire (evento()).
Qui ci sono l'elenco, il costruttore, le ricette pronte, la prova a mano e il registro delle esecuzioni.
Inneschi e azioni non sono scritti qui: si leggono da nucleo.INNESCHI e nucleo.AZIONI, dove li dichiarano i moduli.
"""
import json

from flask import Blueprint, g, jsonify, request

import nucleo
from nucleo import db, errore, ora, registro, righe, riquadro, schema, solo_team, testo, una

bp = Blueprint("automazioni", __name__)

schema("""
create table if not exists automazioni_log(id integer primary key, automazione_id int, nome text not null, quando text not null,
  modo text not null, contatto_id int, contatto text, chi text, esiti text not null, conteggio int not null default 0,
  saltate int not null default 0);
create index if not exists automazioni_log_aut on automazioni_log(automazione_id, id);
""")

MAX_AZIONI = 10


# ---------------------------------------------------------------- catalogo e controlli

def _scelte(p):
    """Valori ammessi di un parametro a scelta -> lista di (valore, etichetta)."""
    s = p.get("scelte")
    if callable(s):
        try:
            s = s()
        except Exception:
            s = []
    out = []
    for x in s or []:
        if isinstance(x, (list, tuple)) and x:
            out.append((str(x[0]), str(x[1] if len(x) > 1 else x[0])))
        elif isinstance(x, dict):
            v = x.get("valore", x.get("value", x.get("id", "")))
            out.append((str(v), str(x.get("etichetta", x.get("nome", v)))))
        else:
            out.append((str(x), str(x)))
    return out


def _controlla(j, completa=True):
    """Ripulisce un'automazione arrivata dal browser. -> (dict pulito, None) oppure (None, frase d'errore).
    Con completa=False si accettano parametri ancora vuoti (ricette e copie da finire): restano spente."""
    j = j if isinstance(j, dict) else {}
    nome = testo(j, "nome", 80)
    if len(nome) < 3:
        return None, "Dai un nome all'automazione (almeno 3 lettere), così la riconosci nell'elenco."
    inn = nucleo.INNESCHI.get(str(j.get("innesco") or ""))
    if not inn:
        return None, "Scegli che cosa fa partire l'automazione: l'innesco indicato non esiste."
    cond_in = j.get("condizione") if isinstance(j.get("condizione"), dict) else {}
    cond = {}
    for k, v in cond_in.items():
        v = str(v if v is not None else "").strip()[:120]
        if not v:
            continue
        if k not in inn["campi"]:
            return None, f"La condizione su «{k}» non vale per questo innesco: toglila o cambia innesco."
        cond[k] = v
    passi_in = j.get("azioni")
    if not isinstance(passi_in, list) or not passi_in:
        return None, "Aggiungi almeno un'azione: senza, l'automazione non farebbe niente."
    if len(passi_in) > MAX_AZIONI:
        return None, f"Troppe azioni: al massimo {MAX_AZIONI} per automazione."
    passi = []
    for n, p in enumerate(passi_in, 1):
        p = p if isinstance(p, dict) else {}
        az = nucleo.AZIONI.get(str(p.get("azione") or ""))
        if not az:
            return None, f"Azione {n}: «{str(p.get('azione') or '')[:40]}» non esiste. Scegline una dall'elenco."
        par_in = p.get("parametri") if isinstance(p.get("parametri"), dict) else {}
        par = {}
        for d in az["parametri"]:
            v = str(par_in.get(d["nome"]) if par_in.get(d["nome"]) is not None else "")
            v = v.strip()[:4000] if d.get("tipo") == "lungo" else " ".join(v.split())[:300]
            if not v:
                vuoto_ammesso = d.get("facoltativo") or (d.get("tipo") == "scelta" and "" in [x[0] for x in _scelte(d)])
                if completa and not vuoto_ammesso:
                    return None, f"Azione {n} ({az['etichetta']}): manca «{d.get('etichetta') or d['nome']}»."
                par[d["nome"]] = ""
                continue
            if d.get("tipo") == "scelta":
                ammessi = [x[0] for x in _scelte(d)]
                if ammessi and v not in ammessi:
                    return None, f"Azione {n} ({az['etichetta']}): il valore di «{d.get('etichetta') or d['nome']}» non è tra quelli possibili."
            par[d["nome"]] = v
        passi.append({"azione": az["nome"], "parametri": par})
    return dict(nome=nome, innesco=inn["nome"], condizione=cond, azioni=passi), None


def _json(t, vuoto):
    try:
        v = json.loads(t or "")
        return v if isinstance(v, type(vuoto)) else vuoto
    except (ValueError, TypeError):
        return vuoto


def _fuori(a):
    """Una riga della tabella -> quello che serve al browser, con l'eventuale motivo per cui non può girare."""
    cond, passi = _json(a["condizione"], {}), _json(a["azioni"], [])
    _, problema = _controlla(dict(nome=a["nome"], innesco=a["innesco"], condizione=cond, azioni=passi))
    quando, _, esito = (a["ultimo_esito"] or "").partition(" · ")
    return dict(id=a["id"], nome=a["nome"], innesco=a["innesco"], condizione=cond, azioni=passi, attiva=bool(a["attiva"]),
                creata=a["creata"], eseguite=a["eseguite"], ultimo_quando=quando if esito else "", ultimo_esito=esito or quando,
                problema=problema)


def _spezza_esito(t):
    """«Etichetta: esito | Etichetta: esito» scritto dal nucleo -> lista di passi."""
    out = []
    for pezzo in [x.strip() for x in t.split(" | ") if x.strip()]:
        et, sep, es = pezzo.partition(": ")
        out.append(dict(etichetta=et if sep else "", esito=es if sep else pezzo,
                        ok=not (es.startswith("errore") or "non più disponibile" in pezzo)))
    return out


def _raccogli():
    """Il nucleo tiene solo l'ultimo esito di ogni automazione: a ogni lettura lo copiamo nel nostro registro,
    così resta una storia anche delle esecuzioni automatiche (con il conto di quelle passate senza dettaglio)."""
    d, nuove = db(), 0
    for a in righe("select * from automazioni where eseguite>0"):
        u = una("select conteggio from automazioni_log where automazione_id=? and modo='automatica' order by id desc limit 1", (a["id"],))
        visti = u["conteggio"] if u else 0
        if a["eseguite"] <= visti:
            continue
        quando, _, esito = (a["ultimo_esito"] or "").partition(" · ")
        d.execute("insert into automazioni_log(automazione_id, nome, quando, modo, esiti, conteggio, saltate) values(?,?,?,?,?,?,?)",
                  (a["id"], a["nome"], quando if esito else ora(), "automatica",
                   json.dumps(_spezza_esito(esito or quando), ensure_ascii=False), a["eseguite"], a["eseguite"] - visti - 1))
        nuove += 1
    if nuove:
        d.execute("delete from automazioni_log where id not in (select id from automazioni_log order by id desc limit 300)")
        d.commit()


def _elenco():
    _raccogli()
    log = righe("select * from automazioni_log order by id desc limit 40")
    for x in log:
        x["esiti"] = _json(x["esiti"], [])
    return dict(automazioni=[_fuori(a) for a in righe("select * from automazioni order by attiva desc, id desc")],
                log=log, ricette=_ricette_possibili())


# ---------------------------------------------------------------- ricette pronte
#
# Una ricetta nomina inneschi e azioni di altri moduli senza dipenderne: per ogni passo c'è un elenco di nomi
# possibili e, se nessuno c'è, una parola da cercare nel catalogo. Se manca un passo necessario la ricetta non si mostra.

RICETTE = [
    dict(chiave="benvenuto_socio", titolo="Benvenuto al nuovo socio",
         descrizione="Quando un socio si registra: etichetta «Nuovo socio», post di benvenuto nella community e iscrizione alla lista della newsletter.",
         innesco=["socio_registrato"], condizione={},
         passi=[dict(azioni=["etichetta"], valori={"etichetta": "Nuovo socio"}),
                dict(azioni=["post_benvenuto", "community_post", "pubblica_post"], cerca="post", facoltativo=True,
                     valori={"titolo": "Benvenuto!", "testo": "Diamo il benvenuto a {nome}, che da oggi è con noi. Presentati quando vuoi: qui ci si dà una mano."}),
                dict(azioni=["sendfox_lista"], facoltativo=True, valori={})],
         minimo=2),
    dict(chiave="complimenti_corso", titolo="Complimenti a chi finisce un corso",
         descrizione="Quando qualcuno completa un corso: etichetta «Corso completato» e una mail di complimenti.",
         innesco=["corso_completato", "corsi_completato", "corso_finito"], condizione={},
         passi=[dict(azioni=["etichetta"], valori={"etichetta": "Corso completato"}),
                dict(azioni=["manda_mail"], valori={"oggetto": "Complimenti, {nome}: corso completato",
                     "testo": "Ciao {nome},\n\nhai completato il corso: complimenti davvero.\nSe vuoi continuare, nella piattaforma trovi gli altri percorsi.\n\nUn saluto dalla sede"})]),
    dict(chiave="telefonata_iscritto", titolo="Telefonata di benvenuto al nuovo iscritto",
         descrizione="Quando un contatto diventa iscritto: un'attività per il team, «telefonata di benvenuto».",
         innesco=["stato_cambiato"], condizione={"stato": "iscritto"},
         passi=[dict(azioni=["attivita", "contatti_attivita", "crea_attivita", "nuova_attivita", "promemoria", "compito"], cerca="attivit",
                     valori={"titolo": "Telefonata di benvenuto a {nome}", "giorni": "3", "testo": "Chiamare il nuovo iscritto per dargli il benvenuto e chiedere se ha bisogno di qualcosa.",
                             "nota": "Chiamare il nuovo iscritto per dargli il benvenuto."})]),
    dict(chiave="grazie_iscritto", titolo="Mail di benvenuto al nuovo iscritto",
         descrizione="Quando un contatto diventa iscritto: etichetta «Iscritto» e una mail di benvenuto.",
         innesco=["stato_cambiato"], condizione={"stato": "iscritto"},
         passi=[dict(azioni=["etichetta"], valori={"etichetta": "Iscritto"}),
                dict(azioni=["manda_mail"], valori={"oggetto": "Benvenuto, {nome}",
                     "testo": "Ciao {nome},\n\ngrazie per esserti iscritto: da oggi puoi contare su di noi.\nPer qualunque cosa, scrivici o passa in sede.\n\nUn saluto dalla sede"})]),
]
# Per un parametro che la ricetta non conosce per nome: un testo sensato in base al tipo.
SINONIMI = {"titolo": ["titolo", "oggetto", "cosa", "nome"], "testo": ["testo", "nota", "note", "messaggio", "descrizione", "corpo", "dettaglio"]}


def _trova_azione(passo):
    for n in passo["azioni"]:
        if n in nucleo.AZIONI:
            return nucleo.AZIONI[n]
    parola = passo.get("cerca")
    if parola:
        for a in nucleo.AZIONI.values():
            if parola in a["nome"].lower() or parola in a["etichetta"].lower():
                return a
    return None


def _componi(r):
    """-> automazione pronta da scrivere, oppure None se al catalogo manca qualcosa di necessario."""
    inn = next((n for n in r["innesco"] if n in nucleo.INNESCHI), None)
    if not inn or any(k not in nucleo.INNESCHI[inn]["campi"] for k in r["condizione"]):
        return None
    passi = []
    for p in r["passi"]:
        az = _trova_azione(p)
        if not az:
            if p.get("facoltativo"):
                continue
            return None
        par = {}
        for d in az["parametri"]:
            v = p["valori"].get(d["nome"])
            if v is None and d.get("tipo") != "scelta":
                gruppo = next((k for k, nn in SINONIMI.items() if d["nome"] in nn), "testo" if d.get("tipo") == "lungo" else None)
                v = p["valori"].get(gruppo) if gruppo else None
            par[d["nome"]] = v or ""
        passi.append({"azione": az["nome"], "parametri": par})
    if len(passi) < r.get("minimo", 1):
        return None
    return dict(nome=r["titolo"], innesco=inn, condizione=dict(r["condizione"]), azioni=passi)


def _ricette_possibili():
    out = []
    for r in RICETTE:
        a = _componi(r)
        if a:
            out.append(dict(chiave=r["chiave"], titolo=r["titolo"], descrizione=r["descrizione"],
                            quando=nucleo.INNESCHI[a["innesco"]]["etichetta"],
                            passi=[nucleo.AZIONI[p["azione"]]["etichetta"] for p in a["azioni"]]))
    return out


# ---------------------------------------------------------------- rotte

def _scrivi(a, attiva, aid=None):
    par = (a["nome"], a["innesco"], json.dumps(a["condizione"], ensure_ascii=False), json.dumps(a["azioni"], ensure_ascii=False))
    if aid:
        db().execute("update automazioni set nome=?, innesco=?, condizione=?, azioni=? where id=?", par + (aid,))
    else:
        aid = db().execute("insert into automazioni(nome, innesco, condizione, azioni, attiva, creata) values(?,?,?,?,?,?)",
                           par + (1 if attiva else 0, ora())).lastrowid
    db().commit()
    return aid


@bp.route("/api/automazioni", methods=["GET", "POST"])
@solo_team
def api_automazioni():
    if request.method == "POST":
        j = request.get_json(silent=True) or {}
        a, err = _controlla(j)
        if err:
            return errore(err)
        aid = _scrivi(a, j.get("attiva", True))
        registro("automazione creata", a["nome"])
        return jsonify(id=aid, **_elenco())
    return jsonify(_elenco())


@bp.route("/api/automazioni/<int:aid>", methods=["POST", "DELETE"])
@solo_team
def api_automazione(aid):
    v = una("select * from automazioni where id=?", (aid,))
    if not v:
        return errore("Questa automazione non c'è più: ricarica l'elenco.", 404)
    if request.method == "DELETE":
        db().execute("delete from automazioni where id=?", (aid,))
        db().commit()
        registro("automazione eliminata", v["nome"])
        return jsonify(_elenco())
    j = request.get_json(silent=True) or {}
    if set(j) <= {"attiva"} and "attiva" in j:  # solo l'interruttore
        if j["attiva"]:
            _, err = _controlla(dict(nome=v["nome"], innesco=v["innesco"], condizione=_json(v["condizione"], {}), azioni=_json(v["azioni"], [])))
            if err:
                return errore("Non si può accendere finché non è completa. " + err + " Aprila con «Modifica» e sistemala.")
        db().execute("update automazioni set attiva=? where id=?", (1 if j["attiva"] else 0, aid))
        db().commit()
        registro("automazione accesa" if j["attiva"] else "automazione spenta", v["nome"])
        return jsonify(_elenco())
    a, err = _controlla(j)
    if err:
        return errore(err)
    _scrivi(a, None, aid)
    if "attiva" in j:
        db().execute("update automazioni set attiva=? where id=?", (1 if j["attiva"] else 0, aid))
        db().commit()
    registro("automazione modificata", a["nome"])
    return jsonify(id=aid, **_elenco())


@bp.route("/api/automazioni/<int:aid>/duplica", methods=["POST"])
@solo_team
def api_duplica(aid):
    v = una("select * from automazioni where id=?", (aid,))
    if not v:
        return errore("Questa automazione non c'è più: ricarica l'elenco.", 404)
    nome = (v["nome"][:72] + " (copia)")
    nid = db().execute("insert into automazioni(nome, innesco, condizione, azioni, attiva, creata) values(?,?,?,?,0,?)",
                       (nome, v["innesco"], v["condizione"], v["azioni"], ora())).lastrowid
    db().commit()
    registro("automazione duplicata", nome)
    return jsonify(id=nid, **_elenco())


@bp.route("/api/automazioni/ricette/<chiave>", methods=["POST"])
@solo_team
def api_ricetta(chiave):
    r = next((x for x in RICETTE if x["chiave"] == chiave), None)
    a = r and _componi(r)
    if not a:
        return errore("Questa ricetta ora non si può usare: manca una delle sezioni che le servono.", 404)
    aid = _scrivi(a, False)  # nasce spenta: prima si guarda, poi si accende
    registro("automazione aggiunta da ricetta", a["nome"])
    return jsonify(id=aid, **_elenco())


@bp.route("/api/automazioni/contatti")
@solo_team
def api_cerca_contatti():
    """Ricerca veloce per la prova a mano."""
    q = " ".join((request.args.get("q") or "").split())[:60]
    if len(q) < 2:
        return jsonify(contatti=[])
    par, cond = [], []
    for parola in q.split()[:4]:
        cond.append("(nome like ? or cognome like ? or email like ?)")
        par += [f"%{parola}%"] * 3
    return jsonify(contatti=righe("select id, nome, cognome, email, stato from contatti where " + " and ".join(cond) +
                                  " order by cognome, nome limit 8", par))


@bp.route("/api/automazioni/<int:aid>/prova", methods=["POST"])
@solo_team
def api_prova(aid):
    """Esegue subito le azioni su un contatto scelto. Le azioni sono vere: fanno quello che dicono."""
    v = una("select * from automazioni where id=?", (aid,))
    if not v:
        return errore("Questa automazione non c'è più: ricarica l'elenco.", 404)
    j = request.get_json(silent=True) or {}
    c = una("select id, nome, cognome from contatti where id=?", (j.get("contatto_id"),)) if str(j.get("contatto_id") or "").isdigit() else None
    if not c:
        return errore("Scegli il contatto su cui fare la prova: cercalo per nome.")
    campi = nucleo.INNESCHI.get(v["innesco"], {}).get("campi", [])
    dati_in = j.get("dati") if isinstance(j.get("dati"), dict) else {}
    dati = {k: str(dati_in[k])[:120] for k in campi if str(dati_in.get(k) or "").strip()}
    cond = {k: x for k, x in _json(v["condizione"], {}).items() if x not in ("", None)}
    for k, x in cond.items():  # senza indicazioni la prova si mette nel caso in cui l'automazione scatterebbe
        dati.setdefault(k, x)
    scatterebbe = all(str(dati.get(k, "")) == str(x) for k, x in cond.items())
    esiti = []
    g._in_automazione = g.get("_in_automazione", 0) + 1
    try:
        for p in _json(v["azioni"], []):
            az = nucleo.AZIONI.get(p.get("azione"))
            if not az:
                esiti.append(dict(etichetta=str(p.get("azione")), esito="azione non più disponibile", ok=False))
                continue
            try:
                esiti.append(dict(etichetta=az["etichetta"], esito=str(az["f"](c["id"], p.get("parametri") or {}, dati) or "fatto")[:300], ok=True))
            except Exception as e:
                esiti.append(dict(etichetta=az["etichetta"], esito=f"errore – {e}"[:300], ok=False))
    finally:
        g._in_automazione -= 1
    chi = f"{c['nome']} {c['cognome']}".strip() or f"contatto {c['id']}"
    db().execute("insert into automazioni_log(automazione_id, nome, quando, modo, contatto_id, contatto, chi, esiti) values(?,?,?,?,?,?,?,?)",
                 (aid, v["nome"], ora(), "a mano", c["id"], chi, g.utente["nome"], json.dumps(esiti, ensure_ascii=False)))
    db().commit()
    registro("automazione provata a mano", f"{v['nome']} su {chi}")
    return jsonify(esiti=esiti, contatto=chi, scatterebbe=scatterebbe, **_elenco())


@riquadro
def _riquadri():
    r = una("select count(*) tutte, coalesce(sum(attiva),0) attive, coalesce(sum(eseguite),0) eseguite from automazioni")
    mano = una("select count(*) n from automazioni_log where modo='a mano'")["n"]
    return [dict(titolo="Automazioni attive", valore=r["attive"], vista="automazioni", tono="bene" if r["attive"] else "",
                 nota=f"su {r['tutte']} in elenco" if r["tutte"] else "nessuna ancora: parti da una ricetta"),
            dict(titolo="Esecuzioni delle automazioni", valore=r["eseguite"], vista="automazioni",
                 nota=f"più {mano} prove a mano" if mano else "partite da sole")]
