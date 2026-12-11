"""Assemblee e presenze: eventi della sede, adesioni dei soci, foglio presenze con QR, ore usate nell'anno."""
import csv
import io
import re
import secrets
import time
from datetime import datetime, timedelta

from flask import Blueprint, Response, g, jsonify, make_response, redirect, render_template_string, request, session

import nucleo
from nucleo import (accesso, azione, db, errore, evento, imp, innesco, metti_imp, ora, registro, righe, riquadro, schema,
                    solo_team, testo, una)

bp = Blueprint("assemblee", __name__)

# Finestra in cui il QR e il codice registrano la presenza: da PRIMA_MIN minuti prima dell'inizio
# fino a DOPO_ORE ore dopo la fine. Fuori da qui la presenza la può mettere solo il team, a mano.
PRIMA_MIN = 30
DOPO_ORE = 2
TETTO_PREDEFINITO = 12.0      # ore: è solo il valore di partenza, il team lo cambia dalla vista
SOGLIA_VICINO = 0.8           # da questa quota del tetto una persona compare tra gli avvisi
TIPI = {"assemblea": "Assemblea", "riunione": "Riunione", "formazione": "Incontro formativo"}
STATI = {"bozza": "Bozza", "pubblicata": "Pubblicata", "conclusa": "Conclusa", "annullata": "Annullata"}
MODI = {"qr": "QR", "codice": "Codice", "manuale": "A mano"}
ALFABETO = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"   # senza lettere e cifre che si confondono
BISCOTTO = "sede_presenza"

schema("""
create table if not exists assemblee_eventi(id integer primary key, tipo text not null default 'assemblea', titolo text not null,
  descrizione text not null default '', data text not null, ora_inizio text not null, ora_fine text not null,
  luogo text not null default '', link text not null default '', ore real not null default 0, uo text not null default '',
  stato text not null default 'bozza', codice text not null, token text not null, chiuso_il text,
  creato text not null, aggiornato text not null, autore text);
create unique index if not exists assemblee_eventi_token on assemblee_eventi(token);
create unique index if not exists assemblee_eventi_codice on assemblee_eventi(codice);
create table if not exists assemblee_adesioni(evento_id int not null references assemblee_eventi(id) on delete cascade,
  contatto_id int not null, risposta text not null, quando text not null, primary key(evento_id, contatto_id));
create table if not exists assemblee_presenze(evento_id int not null references assemblee_eventi(id) on delete cascade,
  contatto_id int not null, quando text not null, modo text not null default 'qr', da text, primary key(evento_id, contatto_id));
create index if not exists assemblee_presenze_contatto on assemblee_presenze(contatto_id);
create table if not exists assemblee_inviti(evento_id int not null references assemblee_eventi(id) on delete cascade,
  contatto_id int not null, quando text not null, primary key(evento_id, contatto_id));
""")

innesco("assemblea_adesione", "Un socio ha risposto all'invito a un'assemblea", ["evento_id", "risposta"])
innesco("presenza_registrata", "Presenza registrata a un'assemblea", ["evento_id"])


def _adesso():
    """Un punto solo da cui si legge l'ora: le prove lo sostituiscono per controllare la finestra."""
    return datetime.now()


def _oggi():
    return _adesso().date().isoformat()


def _quando(ev):
    """(inizio, fine) dell'evento come datetime."""
    return (datetime.fromisoformat(f"{ev['data']}T{ev['ora_inizio']}"), datetime.fromisoformat(f"{ev['data']}T{ev['ora_fine']}"))


def _finestra(ev):
    """(apre, chiude) della registrazione con QR o codice."""
    i, f = _quando(ev)
    return i - timedelta(minutes=PRIMA_MIN), f + timedelta(hours=DOPO_ORE)


def _tetto():
    try:
        v = float(str(imp("assemblee_tetto_ore")).replace(",", "."))
        return v if v > 0 else TETTO_PREDEFINITO
    except ValueError:
        return TETTO_PREDEFINITO


def _num(x):
    """Ore scritte all'italiana: 1,5 e non 1.5; 2 e non 2.0."""
    x = round(float(x or 0), 2)
    return str(int(x)) if x == int(x) else f"{x:.2f}".rstrip("0").replace(".", ",")


def _situazione(usate, tetto):
    if usate > tetto + 1e-9:
        return "oltre"
    if abs(usate - tetto) < 1e-9:
        return "raggiunto"
    return "vicino" if usate >= tetto * SOGLIA_VICINO else "ok"


def _ore_anno(anno, contatto_id=None):
    """Ore di assemblea usate nell'anno: contano le ore riconosciute delle assemblee (non delle riunioni
    o degli incontri formativi) pubblicate o concluse in cui la persona risulta presente."""
    sql = ("select p.contatto_id, count(*) presenze, coalesce(sum(e.ore), 0) ore from assemblee_presenze p "
           "join assemblee_eventi e on e.id=p.evento_id where e.tipo='assemblea' and e.stato in ('pubblicata','conclusa') "
           "and substr(e.data,1,4)=?")
    par = [str(anno)]
    if contatto_id:
        sql += " and p.contatto_id=?"
        par.append(contatto_id)
    return righe(sql + " group by p.contatto_id", par)


def _persone_ore(anno):
    tetto = _tetto()
    out = []
    for r in _ore_anno(anno):
        c = una("select nome, cognome, matricola, uo from contatti where id=?", (r["contatto_id"],)) or {}
        usate = round(r["ore"], 2)
        out.append(dict(contatto_id=r["contatto_id"], nome=c.get("nome", ""), cognome=c.get("cognome", "") or "(contatto eliminato)",
                        matricola=c.get("matricola") or "", uo=c.get("uo") or "", presenze=r["presenze"], ore=usate,
                        residue=round(tetto - usate, 2), situazione=_situazione(usate, tetto)))
    out.sort(key=lambda x: (-x["ore"], x["cognome"].lower(), x["nome"].lower()))
    return out


def _codice_nuovo():
    while True:
        c = "".join(secrets.choice(ALFABETO) for _ in range(6))
        if not una("select 1 from assemblee_eventi where codice=?", (c,)):
            return c


def _mio_uo():
    cid = g.utente.get("contatto_id")
    c = cid and una("select uo from contatti where id=?", (cid,))
    return ((c or {}).get("uo") or "").strip().lower()


def _per_me(ev):
    """Un socio vede un evento se è per tutti, per la sua unità operativa, o se è stato invitato di persona."""
    if not ev["uo"] or ev["uo"].strip().lower() == _mio_uo():
        return True
    return bool(una("select 1 from assemblee_inviti where evento_id=? and contatto_id=?", (ev["id"], g.utente.get("contatto_id") or 0)))


PUBBLICI = ("id", "tipo", "titolo", "descrizione", "data", "ora_inizio", "ora_fine", "luogo", "link", "ore", "uo", "stato")


def _pubblico(ev):
    return {k: ev[k] for k in PUBBLICI}


def _valida(j):
    """-> (campi, None) oppure (None, messaggio)."""
    c = dict(tipo=j.get("tipo") if j.get("tipo") in TIPI else "assemblea", titolo=testo(j, "titolo", 140),
             descrizione=str(j.get("descrizione") or "").strip()[:4000], data=testo(j, "data", 10), ora_inizio=testo(j, "ora_inizio", 5),
             ora_fine=testo(j, "ora_fine", 5), luogo=testo(j, "luogo", 160), link=testo(j, "link", 400), uo=testo(j, "uo", 80))
    if len(c["titolo"]) < 3:
        return None, "Scrivi un titolo di almeno 3 lettere."
    try:
        i, f = _quando(c)
        if len(c["data"]) != 10 or len(c["ora_inizio"]) != 5 or len(c["ora_fine"]) != 5:
            raise ValueError
    except ValueError:
        return None, "Indica la data, l'ora di inizio e l'ora di fine."
    if f <= i:
        return None, "L'ora di fine deve venire dopo l'ora di inizio."
    if c["link"] and not c["link"].lower().startswith(("https://", "http://")):
        return None, "Il link per collegarsi deve cominciare con https://"
    try:
        c["ore"] = round(float(str(j.get("ore") if j.get("ore") not in (None, "") else 0).replace(",", ".")), 2)
    except ValueError:
        return None, "Le ore riconosciute devono essere un numero, per esempio 2 oppure 1,5."
    if not 0 <= c["ore"] <= 24:
        return None, "Le ore riconosciute vanno da 0 a 24."
    return c, None


def _evento(eid):
    return una("select * from assemblee_eventi where id=?", (eid,))


def _conteggi(eid):
    a = {r["risposta"]: r["n"] for r in righe("select risposta, count(*) n from assemblee_adesioni where evento_id=? group by risposta", (eid,))}
    p = una("select count(*) n from assemblee_presenze where evento_id=?", (eid,))["n"]
    return dict(si=a.get("si", 0), no=a.get("no", 0), presenti=p)


# ---------------------------------------------------------------- registrare una presenza

def _registra(ev, contatto_id, modo):
    """-> (esito, frase). esito: 'ok' | 'gia' | 'presto' | 'tardi' | 'chiuso'."""
    if ev["stato"] != "pubblicata":
        frasi = {"conclusa": "Il foglio presenze di questo evento è già stato chiuso. Se eri presente, dillo alla sede.",
                 "annullata": "Questo evento è stato annullato.", "bozza": "Questo evento non è ancora stato pubblicato."}
        return "chiuso", frasi.get(ev["stato"], "Evento non disponibile.")
    if modo != "manuale":
        apre, chiude = _finestra(ev)
        adesso = _adesso()
        if adesso < apre:
            return "presto", f"È presto: la presenza si registra dalle {apre.strftime('%H:%M')} del {apre.strftime('%d/%m/%Y')}."
        if adesso > chiude:
            return "tardi", "Il tempo per registrare la presenza è finito. Se eri presente, dillo alla sede: può aggiungerti a mano."
    d = db()
    nuova = d.execute("insert or ignore into assemblee_presenze(evento_id, contatto_id, quando, modo, da) values(?,?,?,?,?)",
                      (ev["id"], contatto_id, ora(), modo, (g.get("utente") or {}).get("nome"))).rowcount
    d.commit()
    if not nuova:
        return "gia", "La tua presenza era già registrata: non serve fare altro." if modo != "manuale" else "Questa persona è già nel foglio."
    evento("presenza_registrata", contatto_id, evento_id=ev["id"], titolo=ev["titolo"], modo=modo)
    return "ok", "Presenza registrata."


PAGINA = """<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>Presenza — {{ app_nome }}</title><link rel="stylesheet" href="/static/app.css">
<style>body{display:grid;place-items:center;padding:20px}.scatola{width:min(440px,100%)}.scatola .marca{padding:0 0 18px}</style></head><body>
<main class="scatola" style="padding:0"><div class="marca"><i>{{ app_nome[0] }}</i><div><b>{{ app_nome }}</b><small class="mut">{{ sede }}</small></div></div>
<div class="card"><h1>{{ titolo }}</h1>
{% if ev %}<p class="sotto" style="margin-bottom:12px"><b>{{ ev.titolo }}</b><br>{{ giorno }} · {{ ev.ora_inizio }}–{{ ev.ora_fine }}{% if ev.luogo %} · {{ ev.luogo }}{% endif %}</p>{% endif %}
<div class="avviso {{ tono }}" role="status">{{ frase }}</div>
<a class="b p" href="/#assemblee">Vai alle assemblee</a></div></main></body></html>"""


def _pagina(titolo, frase, tono="", ev=None, codice=200):
    giorno = datetime.fromisoformat(ev["data"]).strftime("%d/%m/%Y") if ev else ""
    r = make_response(render_template_string(PAGINA, titolo=titolo, frase=frase, tono=tono, ev=ev, giorno=giorno,
                                             app_nome=imp("nome_app"), sede=imp("nome_sede")), codice)
    r.delete_cookie(BISCOTTO)
    return r


@bp.route("/presenza/<token>")
def presenza(token):
    """La pagina che si apre inquadrando il QR. Chi non è entrato va all'accesso e poi torna qui da solo."""
    u = session.get("uid") and una("select id, email, nome, ruolo, contatto_id from utenti where id=? and attivo=1", (session["uid"],))
    if not u:
        r = make_response(redirect("/accesso"))
        r.set_cookie(BISCOTTO, token[:80], max_age=1200, httponly=True, samesite="Lax",
                     secure=bool(nucleo.app.config.get("SESSION_COOKIE_SECURE")))
        return r
    g.utente, g.team = u, u["ruolo"] in nucleo.RUOLI_TEAM
    ev = una("select * from assemblee_eventi where token=?", (token,))
    if not ev:
        return _pagina("Codice non riconosciuto", "Questo QR non corrisponde a nessun evento. Inquadra di nuovo quello mostrato in sala.", "rosso", codice=404)
    if not u["contatto_id"]:
        return _pagina("Presenza non registrata", "Sei entrato con un profilo del team, che non è collegato a una scheda contatto: "
                       "le presenze si registrano per i soci. Per aggiungere qualcuno usa il foglio presenze.", "", ev)
    esito, frase = _registra(ev, u["contatto_id"], "qr")
    titoli = {"ok": "Presenza registrata", "gia": "Presenza già registrata", "presto": "È ancora presto", "tardi": "Tempo scaduto",
              "chiuso": "Presenza non registrata"}
    if esito == "ok":
        frase = f"Ciao {u['nome'].split(' ')[0]}, sei nel foglio presenze." + (
            f" Ore riconosciute: {_num(ev['ore'])}." if ev["ore"] and ev["tipo"] == "assemblea" else "")
    return _pagina(titoli[esito], frase, "verde" if esito in ("ok", "gia") else "rosso" if esito in ("tardi", "chiuso") else "", ev)


TENTATIVI_CODICE = {}


@bp.route("/api/assemblee/codice", methods=["POST"])
@accesso
def api_codice():
    """Presenza con il codice scritto a mano, per chi non riesce a inquadrare il QR."""
    cid = g.utente.get("contatto_id")
    if not cid:
        return errore("Il tuo profilo non è collegato a una scheda contatto: chiedi alla sede di aggiungerti al foglio.")
    chiave, adesso = g.utente["id"], time.time()
    TENTATIVI_CODICE[chiave] = [t for t in TENTATIVI_CODICE.get(chiave, []) if adesso - t < 600]
    if len(TENTATIVI_CODICE[chiave]) >= 8:
        return errore("Troppi codici sbagliati: riprova fra dieci minuti o chiedi alla sede.", 429)
    codice = "".join(ch for ch in testo(request.get_json(force=True), "codice", 20).upper() if ch.isalnum())
    ev = codice and una("select * from assemblee_eventi where codice=?", (codice,))
    if not ev:
        TENTATIVI_CODICE[chiave].append(adesso)
        return errore("Codice non riconosciuto: controlla le sei lettere mostrate in sala.", 404)
    esito, frase = _registra(ev, cid, "codice")
    if esito in ("ok", "gia"):
        return jsonify(ok=True, esito=esito, messaggio=frase, evento=_pubblico(ev))
    return errore(frase, 409)


# ---------------------------------------------------------------- elenco: una risposta diversa per team e soci

def _per_socio():
    cid, oggi = g.utente.get("contatto_id") or 0, _oggi()
    risposte = {r["evento_id"]: r["risposta"] for r in righe("select evento_id, risposta from assemblee_adesioni where contatto_id=?", (cid,))}
    presenze = {r["evento_id"]: r["quando"] for r in righe("select evento_id, quando from assemblee_presenze where contatto_id=?", (cid,))}
    inviti = {r["evento_id"] for r in righe("select evento_id from assemblee_inviti where contatto_id=?", (cid,))}
    prossimi, adesso = [], _adesso()
    for ev in righe("select * from assemblee_eventi where stato='pubblicata' and data>=? order by data, ora_inizio", (oggi,)):
        if not _per_me(ev):
            continue
        apre, chiude = _finestra(ev)
        if adesso > chiude:
            continue
        prossimi.append({**_pubblico(ev), "risposta": risposte.get(ev["id"]), "presente": ev["id"] in presenze,
                         "invitato": ev["id"] in inviti, "registrazione_aperta": apre <= adesso <= chiude})
    storico = righe("select e.id, e.tipo, e.titolo, e.data, e.ora_inizio, e.ora_fine, e.ore, e.luogo, p.quando from assemblee_presenze p "
                    "join assemblee_eventi e on e.id=p.evento_id where p.contatto_id=? and e.stato in ('pubblicata','conclusa') "
                    "order by e.data desc, e.ora_inizio desc limit 100", (cid,))
    anno, tetto = int(oggi[:4]), _tetto()
    r = _ore_anno(anno, cid)
    usate = round(r[0]["ore"], 2) if r else 0
    return dict(prossimi=prossimi, storico=storico, n=sum(1 for e in prossimi if not e["risposta"] and not e["presente"]),
                ore=dict(anno=anno, usate=usate, tetto=tetto, residue=round(tetto - usate, 2), situazione=_situazione(usate, tetto)),
                tipi=TIPI, collegato=bool(cid))


def _per_team():
    oggi = _oggi()
    eventi = righe("select * from assemblee_eventi order by data desc, ora_inizio desc limit 400")
    si = {r["evento_id"]: r for r in righe("select evento_id, sum(risposta='si') si, sum(risposta='no') no from assemblee_adesioni group by evento_id")}
    pr = {r["evento_id"]: r["n"] for r in righe("select evento_id, count(*) n from assemblee_presenze group by evento_id")}
    for e in eventi:
        e.pop("token", None)
        e.update(si=(si.get(e["id"]) or {}).get("si", 0), no=(si.get(e["id"]) or {}).get("no", 0), presenti=pr.get(e["id"], 0),
                 futuro=e["data"] >= oggi)
    anno = int(oggi[:4])
    persone = _persone_ore(anno)
    return dict(eventi=eventi, tetto=_tetto(), anno=anno, avvisi=[p for p in persone if p["situazione"] != "ok"],
                uo=[r["uo"] for r in righe("select distinct trim(uo) uo from contatti where trim(coalesce(uo,''))<>'' order by 1 limit 300")],
                tipi=TIPI, stati=STATI, finestra=dict(prima_min=PRIMA_MIN, dopo_ore=DOPO_ORE), soglia=int(SOGLIA_VICINO * 100))


@bp.route("/api/assemblee")
@accesso
def api_elenco():
    return jsonify(_per_team() if g.team else _per_socio())


@bp.route("/api/assemblee/avvio")
@accesso
def api_avvio():
    """Chiamata all'apertura dell'app: il numero per il menu e, se c'è, la presenza lasciata in sospeso prima dell'accesso."""
    n = 0 if g.team else _per_socio()["n"]
    return jsonify(n=n, presenza=request.cookies.get(BISCOTTO) or None)


# ---------------------------------------------------------------- team: eventi

@bp.route("/api/assemblee/eventi", methods=["POST"])
@solo_team
def api_salva():
    j = request.get_json(force=True)
    c, err = _valida(j)
    if err:
        return errore(err)
    d = db()
    if j.get("id"):
        ev = _evento(j["id"])
        if not ev:
            return errore("Evento non trovato: ricarica la pagina.", 404)
        d.execute("update assemblee_eventi set tipo=?, titolo=?, descrizione=?, data=?, ora_inizio=?, ora_fine=?, luogo=?, link=?, ore=?, uo=?, "
                  "aggiornato=? where id=?", (c["tipo"], c["titolo"], c["descrizione"], c["data"], c["ora_inizio"], c["ora_fine"], c["luogo"],
                                              c["link"], c["ore"], c["uo"], ora(), ev["id"]))
        eid = ev["id"]
    else:
        stato = "pubblicata" if j.get("pubblica") else "bozza"
        eid = d.execute("insert into assemblee_eventi(tipo, titolo, descrizione, data, ora_inizio, ora_fine, luogo, link, ore, uo, stato, codice, "
                        "token, creato, aggiornato, autore) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        (c["tipo"], c["titolo"], c["descrizione"], c["data"], c["ora_inizio"], c["ora_fine"], c["luogo"], c["link"], c["ore"],
                         c["uo"], stato, _codice_nuovo(), secrets.token_urlsafe(18), ora(), ora(), g.utente["nome"])).lastrowid
    d.commit()
    registro("assemblee: salvato evento", c["titolo"])
    return jsonify(ok=True, id=eid)


def _dettaglio(ev):
    apre, chiude = _finestra(ev)
    adesso = _adesso()
    nomi = "trim(c.nome || ' ' || c.cognome) chi, c.cognome, c.nome, c.uo, c.matricola"
    out = dict(ev)
    token = out.pop("token")
    out.update(_conteggi(ev["id"]))
    return dict(evento=out, indirizzo=f"{nucleo.indirizzo_base()}/presenza/{token}",
                finestra=dict(apre=apre.isoformat(timespec="minutes"), chiude=chiude.isoformat(timespec="minutes"),
                              aperta=ev["stato"] == "pubblicata" and apre <= adesso <= chiude, prima_min=PRIMA_MIN, dopo_ore=DOPO_ORE),
                adesioni=righe(f"select a.contatto_id, a.risposta, a.quando, {nomi} from assemblee_adesioni a left join contatti c on c.id=a.contatto_id "
                               "where a.evento_id=? order by c.cognome, c.nome", (ev["id"],)),
                presenze=righe(f"select p.contatto_id, p.quando, p.modo, p.da, {nomi} from assemblee_presenze p left join contatti c on c.id=p.contatto_id "
                               "where p.evento_id=? order by c.cognome, c.nome", (ev["id"],)))


@bp.route("/api/assemblee/eventi/<int:eid>", methods=["GET", "DELETE"])
@solo_team
def api_evento(eid):
    ev = _evento(eid)
    if not ev:
        return errore("Evento non trovato: forse è stato eliminato.", 404)
    if request.method == "DELETE":
        if _conteggi(eid)["presenti"]:
            return errore("Questo evento ha già delle presenze registrate: non si elimina. Se non si è tenuto, segnalo come annullato.")
        db().execute("delete from assemblee_eventi where id=?", (eid,))
        db().commit()
        registro("assemblee: eliminato evento", ev["titolo"])
        return jsonify(ok=True)
    return jsonify(_dettaglio(ev))


@bp.route("/api/assemblee/eventi/<int:eid>/stato", methods=["POST"])
@solo_team
def api_stato(eid):
    ev, stato = _evento(eid), (request.get_json(force=True) or {}).get("stato")
    if not ev:
        return errore("Evento non trovato: forse è stato eliminato.", 404)
    if stato not in STATI:
        return errore("Stato non valido.")
    if stato == "bozza" and _conteggi(eid)["presenti"]:
        return errore("Ci sono già delle presenze: l'evento non può tornare in bozza.")
    db().execute("update assemblee_eventi set stato=?, chiuso_il=?, aggiornato=? where id=?",
                 (stato, ora() if stato == "conclusa" else None, ora(), eid))
    db().commit()
    registro("assemblee: stato evento", f"{ev['titolo']}: {stato}")
    return jsonify(_dettaglio(_evento(eid)))


@bp.route("/api/assemblee/eventi/<int:eid>/duplica", methods=["POST"])
@solo_team
def api_duplica(eid):
    ev = _evento(eid)
    if not ev:
        return errore("Evento non trovato: forse è stato eliminato.", 404)
    nuovo = db().execute("insert into assemblee_eventi(tipo, titolo, descrizione, data, ora_inizio, ora_fine, luogo, link, ore, uo, stato, codice, "
                         "token, creato, aggiornato, autore) values(?,?,?,?,?,?,?,?,?,?,'bozza',?,?,?,?,?)",
                         (ev["tipo"], (ev["titolo"] + " (copia)")[:140], ev["descrizione"], ev["data"], ev["ora_inizio"], ev["ora_fine"],
                          ev["luogo"], ev["link"], ev["ore"], ev["uo"], _codice_nuovo(), secrets.token_urlsafe(18), ora(), ora(),
                          g.utente["nome"])).lastrowid
    db().commit()
    return jsonify(ok=True, id=nuovo)


def _qr_svg(contenuto):
    """QR come SVG, disegnato qui: nessun servizio esterno."""
    from reportlab.graphics.barcode.qrencoder import QRCode, QRErrorCorrectLevel
    q = QRCode(None, QRErrorCorrectLevel.M)
    q.addData(contenuto)
    q.make()
    n, bordo = q.getModuleCount(), 4
    tratti = "".join(f"M{c + bordo} {r + bordo}h1v1h-1z" for r in range(n) for c in range(n) if q.isDark(r, c))
    lato = n + bordo * 2
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lato} {lato}" shape-rendering="crispEdges" role="img" '
            f'aria-label="Codice QR per registrare la presenza"><rect width="{lato}" height="{lato}" fill="#fff"/>'
            f'<path d="{tratti}" fill="#000"/></svg>')


@bp.route("/api/assemblee/eventi/<int:eid>/qr.svg")
@solo_team
def api_qr(eid):
    ev = _evento(eid)
    if not ev:
        return errore("Evento non trovato.", 404)
    return Response(_qr_svg(f"{nucleo.indirizzo_base()}/presenza/{ev['token']}"), mimetype="image/svg+xml")


# ---------------------------------------------------------------- team: foglio presenze

@bp.route("/api/assemblee/contatti")
@solo_team
def api_contatti():
    """Ricerca veloce per aggiungere una presenza a mano."""
    q = testo(request.args, "q", 60).lower()
    if len(q) < 2:
        return jsonify(contatti=[])
    like = f"%{q}%"
    return jsonify(contatti=righe(
        "select id, nome, cognome, uo, matricola from contatti where lower(nome || ' ' || cognome) like ? or lower(cognome || ' ' || nome) like ? "
        "or lower(coalesce(email,'')) like ? or lower(coalesce(matricola,'')) like ? order by cognome, nome limit 12", (like, like, like, like)))


@bp.route("/api/assemblee/eventi/<int:eid>/presenze", methods=["POST"])
@solo_team
def api_presenza_mano(eid):
    ev, j = _evento(eid), request.get_json(force=True) or {}
    if not ev:
        return errore("Evento non trovato.", 404)
    if ev["stato"] != "pubblicata":
        return errore("Il foglio si modifica solo quando l'evento è pubblicato. Se è chiuso, riaprilo prima." if ev["stato"] == "conclusa"
                      else "Pubblica l'evento prima di segnare le presenze.")
    c = una("select id from contatti where id=?", (j.get("contatto_id"),))
    if not c:
        return errore("Contatto non trovato: cercalo di nuovo.", 404)
    esito, frase = _registra(ev, c["id"], "manuale")
    if esito == "gia":
        return errore(frase, 409)
    return jsonify(_dettaglio(ev))


@bp.route("/api/assemblee/eventi/<int:eid>/presenze/<int:cid>", methods=["DELETE"])
@solo_team
def api_presenza_togli(eid, cid):
    ev = _evento(eid)
    if not ev:
        return errore("Evento non trovato.", 404)
    if ev["stato"] != "pubblicata":
        return errore("Il foglio è chiuso: riaprilo per togliere una presenza.")
    tolte = db().execute("delete from assemblee_presenze where evento_id=? and contatto_id=?", (eid, cid)).rowcount
    db().commit()
    if tolte:
        registro("assemblee: tolta una presenza", f"{ev['titolo']} · contatto {cid}")
    return jsonify(_dettaglio(ev))


# ---------------------------------------------------------------- soci: adesione

@bp.route("/api/assemblee/eventi/<int:eid>/adesione", methods=["POST"])
@accesso
def api_adesione(eid):
    ev, cid = _evento(eid), g.utente.get("contatto_id")
    risposta = (request.get_json(force=True) or {}).get("risposta")
    if not cid:
        return errore("Il tuo profilo non è collegato a una scheda contatto, quindi non puoi rispondere agli inviti.")
    if not ev or ev["stato"] != "pubblicata" or (not g.team and not _per_me(ev)):
        return errore("Questo evento non è disponibile.", 404)
    if risposta not in ("si", "no"):
        return errore("Scegli «Partecipo» oppure «Non partecipo».")
    if _adesso() > _quando(ev)[1]:
        return errore("L'evento è già finito: non si può più rispondere.")
    prima = una("select risposta from assemblee_adesioni where evento_id=? and contatto_id=?", (eid, cid))
    if prima and prima["risposta"] == risposta:
        return jsonify(ok=True, risposta=risposta)
    db().execute("insert into assemblee_adesioni values(?,?,?,?) on conflict(evento_id, contatto_id) do update set "
                 "risposta=excluded.risposta, quando=excluded.quando", (eid, cid, risposta, ora()))
    db().commit()
    evento("assemblea_adesione", cid, evento_id=eid, titolo=ev["titolo"], risposta=risposta)
    return jsonify(ok=True, risposta=risposta)


# ---------------------------------------------------------------- ore e tetto

@bp.route("/api/assemblee/tetto", methods=["POST"])
@solo_team
def api_tetto():
    try:
        v = round(float(str((request.get_json(force=True) or {}).get("ore", "")).replace(",", ".")), 2)
    except ValueError:
        return errore("Scrivi un numero di ore, per esempio 12.")
    if not 0 < v <= 200:
        return errore("Il tetto deve essere un numero di ore maggiore di zero.")
    metti_imp("assemblee_tetto_ore", _num(v).replace(",", "."))
    registro("assemblee: cambiato il tetto delle ore", _num(v))
    return jsonify(ok=True, tetto=v)


def _anno_richiesto():
    a = testo(request.args, "anno", 4)
    return int(a) if a.isdigit() and 2000 <= int(a) <= 2100 else int(_oggi()[:4])


@bp.route("/api/assemblee/ore")
@solo_team
def api_ore():
    anno = _anno_richiesto()
    anni = sorted({int(r["a"]) for r in righe("select distinct substr(data,1,4) a from assemblee_eventi") if r["a"].isdigit()} | {int(_oggi()[:4])},
                  reverse=True)
    return jsonify(anno=anno, anni=anni, tetto=_tetto(), persone=_persone_ore(anno), soglia=int(SOGLIA_VICINO * 100))


def _csv(nome, intestazione, dati):
    def pulita(v):  # una cella che comincia con = + - @ verrebbe letta come formula dal foglio di calcolo
        v = "" if v is None else str(v)
        if not v or re.fullmatch(r"-?\d+(,\d+)?", v):   # i numeri scritti da noi restano numeri, anche negativi
            return v
        return "'" + v if v[0] in "=+-@\t\r" else v
    f = io.StringIO()
    w = csv.writer(f, delimiter=";", lineterminator="\r\n")
    w.writerow(intestazione)
    for r in dati:
        w.writerow([pulita(x) for x in r])
    return Response("﻿" + f.getvalue(), mimetype="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{nome}"'})


@bp.route("/api/assemblee/eventi/<int:eid>/presenze.csv")
@solo_team
def api_presenze_csv(eid):
    ev = _evento(eid)
    if not ev:
        return errore("Evento non trovato.", 404)
    dati = [(p["cognome"] or "", p["nome"] or "", p["matricola"] or "", p["uo"] or "", ev["titolo"], ev["data"],
             p["quando"].replace("T", " "), MODI.get(p["modo"], p["modo"])) for p in _dettaglio(ev)["presenze"]]
    return _csv(f"presenze-{ev['data']}-{ev['id']}.csv",
                ["Cognome", "Nome", "Matricola", "Unità operativa", "Evento", "Data evento", "Presenza registrata il", "Come"], dati)


@bp.route("/api/assemblee/ore.csv")
@solo_team
def api_ore_csv():
    anno, tetto = _anno_richiesto(), _tetto()
    frasi = {"ok": "nel tetto", "vicino": "vicino al tetto", "raggiunto": "tetto raggiunto", "oltre": "oltre il tetto"}
    dati = [(p["cognome"], p["nome"], p["matricola"], p["uo"], p["presenze"], _num(p["ore"]), _num(tetto), _num(p["residue"]),
             frasi[p["situazione"]]) for p in _persone_ore(anno)]
    return _csv(f"ore-assemblea-{anno}.csv", ["Cognome", "Nome", "Matricola", "Unità operativa", "Assemblee con presenza", "Ore usate",
                                               "Tetto impostato dal team", "Ore residue", "Situazione"], dati)


# ---------------------------------------------------------------- automazioni e cruscotto

def _prossimi_scelte():
    return [("", "La prossima in programma")] + [
        (str(e["id"]), f"{e['titolo']} · {datetime.fromisoformat(e['data']).strftime('%d/%m/%Y')}")
        for e in righe("select id, titolo, data from assemblee_eventi where stato='pubblicata' and data>=? order by data, ora_inizio limit 40", (_oggi(),))]


def _prossimo():
    return una("select * from assemblee_eventi where stato='pubblicata' and data>=? order by data, ora_inizio limit 1", (_oggi(),))


@azione("invita_assemblea", "Invita il contatto a un'assemblea",
        [dict(nome="evento", etichetta="Quale evento", tipo="scelta", scelte=_prossimi_scelte)])
def _az_invita(contatto_id, p, _dati):
    """L'invito personale fa comparire l'evento al socio anche se è rivolto a un'altra unità operativa."""
    if not contatto_id:
        return "nessun contatto da invitare"
    ev = _evento(p["evento"]) if str(p.get("evento") or "").isdigit() else _prossimo()
    if not ev or ev["stato"] != "pubblicata":
        return "nessun evento pubblicato in programma"
    nuovo = db().execute("insert or ignore into assemblee_inviti values(?,?,?)", (ev["id"], contatto_id, ora())).rowcount
    db().commit()
    return f"invitato a «{ev['titolo']}»" if nuovo else "era già invitato"


@riquadro
def _riquadri():
    ev, anno = _prossimo(), _oggi()[:4]
    presenze = una("select count(*) n from assemblee_presenze p join assemblee_eventi e on e.id=p.evento_id "
                   "where e.stato in ('pubblicata','conclusa') and substr(e.data,1,4)=?", (anno,))["n"]
    fuori = sum(1 for p in _persone_ore(anno) if p["situazione"] in ("raggiunto", "oltre"))
    if ev:
        c, mesi = _conteggi(ev["id"]), ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]
        giorno = f"{int(ev['data'][8:10])} {mesi[int(ev['data'][5:7]) - 1]}"
        primi = [dict(titolo="Prossima assemblea", valore=giorno, nota=f"{TIPI[ev['tipo']]} · {ev['titolo']} · ore {ev['ora_inizio']}", vista="assemblee"),
                 dict(titolo="Adesioni alla prossima", valore=c["si"], nota=f"{c['no']} non partecipano", vista="assemblee")]
    else:
        primi = [dict(titolo="Prossima assemblea", valore="—", nota="Nessun evento pubblicato in programma", vista="assemblee"),
                 dict(titolo="Adesioni alla prossima", valore="—", nota="", vista="assemblee")]
    return primi + [dict(titolo="Presenze nell'anno", valore=presenze, vista="assemblee",
                         nota=("1 persona" if fuori == 1 else f"{fuori} persone") + " al tetto delle ore o oltre" if fuori else f"Nel {anno}, in tutti gli eventi",
                         tono="attenzione" if fuori else "")]
