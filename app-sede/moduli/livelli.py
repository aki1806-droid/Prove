"""Livelli di accesso: chi vede cosa.

Il team vede sempre tutto. Ogni altra persona ha un livello, scelto dall'amministratore: il livello dice
quali sezioni (aree) compaiono nel menu, e ogni corso, spazio, documento o strumento può essere riservato
ad alcuni livelli. Qui si creano e si ordinano i livelli, si decide «chi vede cosa», si spostano le persone
e si guarda l'anteprima di quello che un livello vede davvero.

Le tabelle (livelli, livelli_risorse, utenti.livello_id) sono del nucleo: questo modulo le amministra.
Il team legge, solo l'amministratore cambia.
"""
import json
import secrets

from flask import Blueprint, g, jsonify, request

import nucleo
from nucleo import (azione, db, errore, evento, imp, innesco, registro, righe, riquadro, solo_admin, solo_team, testo, una)

bp = Blueprint("livelli", __name__)

COLORI = ("verde", "blu", "oro", "rosso", "")
NON_TEAM = "ruolo not in ('admin','team')"

innesco("livello_cambiato", "Una persona è stata spostata a un altro livello", ["livello"])


# ---------------------------------------------------------------- letture

def _j():
    j = request.get_json(force=True, silent=True)
    return j if isinstance(j, dict) else {}


def _intero(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return 0


def _predefinito_id():
    r = una("select id from livelli order by predefinito desc, ordine, id limit 1")
    return r["id"] if r else None


def _livelli():
    """Tutti i livelli, nell'ordine scelto, con il numero di persone. Chi non ha un livello conta nel predefinito."""
    pre = _predefinito_id()
    conti = {r["l"]: r["n"] for r in righe(
        f"select coalesce((select id from livelli where id=u.livello_id), ?) l, count(*) n from utenti u where {NON_TEAM} group by 1", (pre,))}
    base = nucleo.indirizzo_base()
    out = []
    for l in righe("select * from livelli order by ordine, id"):
        aree = [a for a in json.loads(l["aree"] or "[]") if a in nucleo.AREE]
        out.append(dict(id=l["id"], nome=l["nome"], descrizione=l["descrizione"], colore=l["colore"] if l["colore"] in COLORI else "",
                        aree=aree, esterno=bool(l["esterno"]), predefinito=l["id"] == pre, aperto=bool(l["aperto"]), ordine=l["ordine"],
                        persone=conti.get(l["id"], 0), invito=f"{base}/invito/{l['chiave']}" if l["chiave"] else "",
                        riservate=una("select count(*) n from livelli_risorse where livello_id=?", (l["id"],))["n"]))
    return out


def _tutto():
    return dict(livelli=_livelli(), aree=[dict(nome=k, etichetta=v) for k, v in nucleo.AREE.items()], colori=[c for c in COLORI if c],
                admin=g.utente["ruolo"] == "admin", iscrizioni_aperte=imp("iscrizioni_aperte") == "1")


def _livello(lid):
    return una("select * from livelli where id=?", (lid,))


def _sposta(utenti, livello):
    """Mette le persone nel livello e fa partire l'evento per ognuna che cambia davvero. -> quante sono cambiate."""
    pre, cambiate = _predefinito_id(), []
    for u in utenti:
        if (u["livello_id"] or pre) != livello["id"] or u["livello_id"] is None:
            db().execute("update utenti set livello_id=? where id=?", (livello["id"], u["id"]))
            if (u["livello_id"] or pre) != livello["id"]:
                cambiate.append(u)
    db().commit()
    for u in cambiate:
        evento("livello_cambiato", u["contatto_id"], livello=livello["nome"], livello_id=livello["id"])
    return len(cambiate)


def _fissa_predefinito(lid):
    """Chi non aveva un livello stava nel predefinito di prima: lo si scrive, così cambiare il predefinito non sposta nessuno."""
    db().execute(f"update utenti set livello_id=? where {NON_TEAM} and (livello_id is null or livello_id not in (select id from livelli))",
                 (_predefinito_id(),))
    db().execute("update livelli set predefinito=(id=?)", (lid,))
    db().commit()


# ---------------------------------------------------------------- livelli: elenco, crea, modifica

@bp.route("/api/livelli", methods=["GET", "POST"])
@solo_team
def api_livelli():
    if request.method == "GET":
        return jsonify(_tutto())
    if g.utente["ruolo"] != "admin":
        return errore("I livelli li cambia solo l'amministratore.", 403)
    j, d = _j(), db()
    vecchio = _livello(_intero(j.get("id"))) if j.get("id") else None
    if j.get("id") and not vecchio:
        return errore("Questo livello non esiste più: ricarica la pagina.", 404)
    nome = testo(j, "nome", 40) if "nome" in j or not vecchio else vecchio["nome"]
    if len(nome) < 2:
        return errore("Dai un nome al livello (almeno due lettere).")
    doppio = una("select id from livelli where lower(nome)=lower(?)", (nome,))
    if doppio and (not vecchio or doppio["id"] != vecchio["id"]):
        return errore("C'è già un livello con questo nome: scegline un altro.")
    descr = testo(j, "descrizione", 240) if "descrizione" in j or not vecchio else vecchio["descrizione"]
    colore = j.get("colore") if j.get("colore") in COLORI else (vecchio["colore"] if vecchio else "verde")
    if "aree" in j or not vecchio:
        scelte = j.get("aree") if isinstance(j.get("aree"), list) else []
        aree = json.dumps([a for a in nucleo.AREE if a in scelte])
    else:
        aree = vecchio["aree"]
    esterno = (1 if j["esterno"] in (True, 1, "1") else 0) if "esterno" in j else (vecchio["esterno"] if vecchio else 0)
    if vecchio:
        d.execute("update livelli set nome=?, descrizione=?, colore=?, aree=?, esterno=? where id=?", (nome, descr, colore, aree, esterno, vecchio["id"]))
        lid = vecchio["id"]
    else:
        lid = d.execute("insert into livelli(nome, descrizione, colore, aree, esterno, chiave, aperto, ordine) "
                        "values(?,?,?,?,?,?,1,(select coalesce(max(ordine),0)+1 from livelli))",
                        (nome, descr, colore, aree, esterno, secrets.token_urlsafe(9))).lastrowid
    d.commit()
    if j.get("predefinito") in (True, 1, "1"):
        _fissa_predefinito(lid)
    registro("livelli: livello salvato", nome)
    return jsonify(id=lid, **_tutto())


@bp.route("/api/livelli/<int:lid>/predefinito", methods=["POST"])
@solo_admin
def api_predefinito(lid):
    l = _livello(lid)
    if not l:
        return errore("Questo livello non esiste più: ricarica la pagina.", 404)
    _fissa_predefinito(lid)
    registro("livelli: nuovo livello predefinito", l["nome"])
    return jsonify(_tutto())


@bp.route("/api/livelli/<int:lid>/aperto", methods=["POST"])
@solo_admin
def api_aperto(lid):
    l = _livello(lid)
    if not l:
        return errore("Questo livello non esiste più: ricarica la pagina.", 404)
    aperto = 1 if _j().get("aperto") in (True, 1, "1") else 0
    db().execute("update livelli set aperto=? where id=?", (aperto, lid))
    db().commit()
    registro("livelli: registrazione " + ("aperta" if aperto else "chiusa"), l["nome"])
    return jsonify(_tutto())


@bp.route("/api/livelli/<int:lid>/chiave", methods=["POST"])
@solo_admin
def api_chiave(lid):
    """Nuovo link d'invito: quello vecchio smette di funzionare."""
    l = _livello(lid)
    if not l:
        return errore("Questo livello non esiste più: ricarica la pagina.", 404)
    db().execute("update livelli set chiave=? where id=?", (secrets.token_urlsafe(9), lid))
    db().commit()
    registro("livelli: link d'invito rigenerato", l["nome"])
    return jsonify(_tutto())


@bp.route("/api/livelli/ordine", methods=["POST"])
@solo_admin
def api_ordine():
    ids = [_intero(x) for x in (_j().get("ids") if isinstance(_j().get("ids"), list) else [])]
    veri = [r["id"] for r in righe("select id from livelli order by ordine, id")]
    ordine = [i for i in dict.fromkeys(ids) if i in veri] + [i for i in veri if i not in ids]
    for n, i in enumerate(ordine, 1):
        db().execute("update livelli set ordine=? where id=?", (n, i))
    db().commit()
    return jsonify(_tutto())


@bp.route("/api/livelli/matrice", methods=["POST"])
@solo_admin
def api_matrice():
    """Una casella di «Chi vede cosa»: dà o toglie un'area a un livello."""
    j = _j()
    l, area = _livello(_intero(j.get("livello_id"))), j.get("area")
    if not l or area not in nucleo.AREE:
        return errore("Livello o sezione non trovati: ricarica la pagina.", 404)
    aree = set(json.loads(l["aree"] or "[]"))
    (aree.add if j.get("attiva") in (True, 1, "1") else aree.discard)(area)
    db().execute("update livelli set aree=? where id=?", (json.dumps([a for a in nucleo.AREE if a in aree]), l["id"]))
    db().commit()
    registro("livelli: chi vede cosa", f"{l['nome']}: {area} {'sì' if area in aree else 'no'}")
    return jsonify(_tutto())


@bp.route("/api/livelli/<int:lid>", methods=["DELETE"])
@solo_admin
def api_elimina(lid):
    l = _livello(lid)
    if not l:
        return errore("Questo livello non esiste più: ricarica la pagina.", 404)
    pre = _predefinito_id()
    if lid == pre:
        return errore("Questo è il livello predefinito: prima scegline un altro come predefinito, poi potrai eliminarlo.")
    persone = righe(f"select id, contatto_id, livello_id from utenti where {NON_TEAM} and livello_id=?", (lid,))
    # una risorsa riservata solo a questo livello, senza di lui, diventerebbe visibile a tutti: non deve succedere in silenzio
    sole = righe("select tipo, risorsa_id from livelli_risorse r where livello_id=? and not exists("
                 "select 1 from livelli_risorse x where x.tipo=r.tipo and x.risorsa_id=r.risorsa_id and x.livello_id<>r.livello_id)", (lid,))
    dest = _livello(_intero(request.args.get("sposta"))) if request.args.get("sposta") else None
    if (persone or sole) and (not dest or dest["id"] == lid):
        pezzi = ([f"{len(persone)} {'persona' if len(persone) == 1 else 'persone'}"] if persone else []) + \
                ([f"{len(sole)} {'contenuto riservato' if len(sole) == 1 else 'contenuti riservati'} solo a lui"] if sole else [])
        return jsonify(errore=f"Questo livello ha {' e '.join(pezzi)}: scegli a quale livello passarli.", serve_destinazione=True,
                       persone=len(persone), riservate=len(sole)), 400
    if dest:
        for r in sole:
            db().execute("insert or ignore into livelli_risorse values(?,?,?)", (r["tipo"], r["risorsa_id"], dest["id"]))
        _sposta(persone, dest)
    db().execute("delete from livelli_risorse where livello_id=?", (lid,))
    db().execute("delete from livelli where id=?", (lid,))
    db().commit()
    registro("livelli: livello eliminato", l["nome"] + (f" → {dest['nome']}" if dest else ""))
    return jsonify(_tutto())


# ---------------------------------------------------------------- persone

@bp.route("/api/livelli/persone", methods=["GET", "POST"])
@solo_team
def api_persone():
    if request.method == "POST":
        if g.utente["ruolo"] != "admin":
            return errore("I livelli li cambia solo l'amministratore.", 403)
        j = _j()
        l = _livello(_intero(j.get("livello_id")))
        ids = sorted({_intero(x) for x in (j.get("ids") if isinstance(j.get("ids"), list) else [])} - {0})[:500]
        if not l:
            return errore("Scegli il livello in cui spostare le persone.")
        if not ids:
            return errore("Scegli almeno una persona.")
        utenti = righe(f"select id, contatto_id, livello_id from utenti where {NON_TEAM} and id in ({','.join('?' * len(ids))})", ids)
        if not utenti:
            return errore("Nessuna di queste persone si può spostare: il team non ha un livello.", 404)
        n = _sposta(utenti, l)
        registro("livelli: persone spostate", f"{n} → {l['nome']}")
        return jsonify(ok=True, spostate=n, livelli=_livelli())
    pre, q = _predefinito_id(), testo(request.args, "q", 60)
    dove, par = [NON_TEAM], [pre]
    for parola in q.split()[:4]:
        dove.append("(u.nome || ' ' || u.email) like ? escape '\\'")
        par.append("%" + parola.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%")
    filtro = _intero(request.args.get("livello"))
    sql = (f"select u.id, u.nome, u.email, u.attivo, u.creato, u.ultimo, coalesce((select id from livelli where id=u.livello_id), ?) livello_id "
           f"from utenti u where {' and '.join(dove)}")
    if filtro:
        sql = f"select * from ({sql}) where livello_id=?"
        par.append(filtro)
    persone = righe(sql + " order by nome collate nocase, id limit 301", par)
    return jsonify(persone=persone[:300], altre=len(persone) > 300,
                   totale=una(f"select count(*) n from utenti where {NON_TEAM}")["n"])


# ---------------------------------------------------------------- anteprima di un livello

def _tabella(nome):
    return bool(una("select 1 from sqlite_master where type='table' and name=?", (nome,)))


def _risorse(tipo, sql, lid):
    """Le risorse di un tipo che il livello vede: (visibili, quante riservate ad altri)."""
    out, nascoste = [], 0
    for r in righe(sql):
        riservata = nucleo.livelli_di(tipo, r["id"])
        if riservata and lid not in riservata:
            nascoste += 1
            continue
        out.append(dict(id=r["id"], titolo=r["titolo"], nota=r.get("nota") or "", riservato=bool(riservata)))
    return out, nascoste


@bp.route("/api/livelli/<int:lid>/anteprima")
@solo_team
def api_anteprima(lid):
    """Quello che una persona di questo livello vede: sezioni del menu e contenuti, calcolati dai dati veri."""
    l = _livello(lid)
    if not l:
        return errore("Questo livello non esiste più: ricarica la pagina.", 404)
    aree = [a for a in json.loads(l["aree"] or "[]") if a in nucleo.AREE]
    gruppi = []
    for area, tipo, titolo, tabella, sql in (
            ("corsi", "corso", "Corsi", "corsi",
             "select id, titolo, case when accesso='iscritti' then 'solo se il team lo iscrive' else '' end nota from corsi "
             "where stato='pubblicato' order by titolo collate nocase"),
            ("community", "spazio", "Spazi della community", "community_spazi",
             "select id, nome titolo, case when solo_team=1 then 'pubblica solo il team' else '' end nota from community_spazi order by ordine, id"),
            ("documenti", "documento", "Documenti", "documenti",
             "select id, titolo, categoria nota from documenti where visibile_soci=1 order by titolo collate nocase"),
            ("strumenti", "strumento", "Strumenti", "strumenti",
             "select id, titolo, categoria nota from strumenti where stato='pubblicato' order by ordine, id")):
        if area not in nucleo.AREE or not _tabella(tabella):
            continue
        if area not in aree:
            gruppi.append(dict(area=area, titolo=titolo, ha_area=False, risorse=[], nascoste=0))
            continue
        visibili, nascoste = _risorse(tipo, sql, lid)
        gruppi.append(dict(area=area, titolo=titolo, ha_area=True, risorse=visibili, nascoste=nascoste))
    return jsonify(livello=dict(id=l["id"], nome=l["nome"], colore=l["colore"], esterno=bool(l["esterno"]), descrizione=l["descrizione"]),
                   aree=aree, tutte=sorted(nucleo.AREE), etichette=nucleo.AREE, gruppi=gruppi)


# ---------------------------------------------------------------- automazioni e cruscotto

def _scelte_livelli():
    return [(str(l["id"]), l["nome"]) for l in righe("select id, nome from livelli order by ordine, id")]


@azione("cambia_livello", "Sposta la persona a un livello", [dict(nome="livello", etichetta="Livello", tipo="scelta", scelte=_scelte_livelli)])
def _az_livello(contatto_id, p, _dati):
    """Vale per il profilo collegato al contatto. Il team non ha un livello e non viene toccato."""
    l = _livello(_intero(p.get("livello")))
    if not l:
        return "livello non trovato: sceglilo di nuovo nell'automazione"
    if not contatto_id:
        return "nessun contatto"
    utenti = righe(f"select id, contatto_id, livello_id from utenti where {NON_TEAM} and contatto_id=?", (contatto_id,))
    if not utenti:
        return "il contatto non ha ancora un profilo sulla piattaforma"
    return f"spostato a «{l['nome']}»" if _sposta(utenti, l) else f"era già «{l['nome']}»"


@riquadro
def _riquadri():
    ll = sorted(_livelli(), key=lambda l: -l["persone"])
    totale = sum(l["persone"] for l in ll)
    nota = " · ".join(f"{l['nome']} {l['persone']}" for l in ll[:4]) + (" · …" if len(ll) > 4 else "")
    return [dict(titolo="Persone per livello", valore=totale, nota=nota or "nessun livello", vista="livelli")]
