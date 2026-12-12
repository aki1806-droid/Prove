"""Portale: far entrare in piattaforma persone che sono già contatti, senza che si registrino da sole.

Il team sceglie i contatti (uno, alcuni, tutti quelli con un'etichetta) e un livello di accesso: per ognuno nasce
un profilo «socio» collegato al contatto, con una password casuale che nessuno conosce, e parte una mail con un
link personale. Chi apre il link entra senza password.

Regole di questo file:
- il link personale è un codice casuale di 43 caratteri; nel database resta solo la sua impronta (SHA-256), mai il codice;
  vale poche ore (impostazione, al massimo 7 giorni) e una volta sola;
- con il link entra solo un profilo «socio» attivo: mai un profilo del team o un amministratore, né quando il link
  viene creato né quando viene usato;
- la pagina pubblica /entra risponde sempre allo stesso modo, che l'indirizzo esista o no, e la mail parte in sottofondo
  (niente differenze di tempo); c'è un limite di richieste per indirizzo e per collegamento;
- nel registro e negli esiti non finisce mai un link;
- gli inviti rispettano le disiscrizioni (sono mail che la persona non ha chiesto); il link chiesto dalla persona
  stessa in /entra parte comunque, perché è lei a volerlo.
"""
import hashlib
import hmac
import re
import secrets
import sqlite3
import sys
import threading
import time
from datetime import datetime, timedelta

from flask import Blueprint, g, has_request_context, jsonify, redirect, render_template_string, request, session
from werkzeug.security import generate_password_hash

import nucleo
from nucleo import (app, azione, db, errore, evento, imp, innesco, metti_imp, ora, registro, righe, riquadro, schema, solo_admin,
                    solo_team, testo, una)

bp = Blueprint("portale", __name__)

schema("""
create table if not exists portale_utenti(utente_id integer primary key, invitato text not null, invitato_da text,
  primo_ingresso text, mail_stato text not null default '', mail_quando text, inviti int not null default 0);
create table if not exists portale_link(id integer primary key, utente_id int not null, hash text unique not null,
  creato text not null, scade text not null, usato text, motivo text not null default 'invito');
create index if not exists portale_link_utente on portale_link(utente_id);
create table if not exists portale_accessi(utente_id int not null, giorno text not null, prima text not null, ultima text not null,
  volte int not null default 1, primary key(utente_id, giorno));
create table if not exists portale_lavori(id integer primary key, creato text not null, aggiornato text not null, chi text,
  cosa text not null, totale int not null, fatti int not null default 0, mandate int not null default 0,
  saltate int not null default 0, errori int not null default 0, stato text not null default 'in corso', nota text not null default '');
create table if not exists portale_gettoni(nonce text primary key, scade int not null);
""")

innesco("portale_invitato", "Una persona è stata invitata al portale", ["livello"])
innesco("portale_entrato", "Una persona invitata è entrata per la prima volta", ["livello"])

EMAIL = re.compile(r"[^@\s<>,;\"']+@[^@\s<>,;\"']+\.[A-Za-z]{2,}")
TOKEN = re.compile(r"[A-Za-z0-9_-]{43}")
SINCRONO = False            # le prove lo mettono a True: gli invii girano subito, senza thread
PER_PAGINA = 50
MAX_INVITO = 5000           # contatti in una sola richiesta
ORE_MAX = 7 * 24
LIM_INDIRIZZO = (3, 3600)   # richieste di un nuovo link per lo stesso indirizzo
LIM_IP = (10, 3600)         # richieste di un nuovo link dallo stesso collegamento
LIM_LINK = (20, 600)        # link sbagliati dallo stesso collegamento
GETTONE_SECONDI = 2 * 3600
RICHIESTE, SBAGLI, VISTI = {}, {}, {}

OGGETTO = "{sede}: il tuo accesso a {app}"
TESTO = """Ciao {nome},

ti abbiamo preparato un profilo su {app}, la piattaforma di {sede}.

Per entrare non serve una password: apri questo link personale.

{link}

Il link vale {durata} e si può usare una sola volta. Se è scaduto, chiedine uno nuovo qui: {nuovo_link}

Se non ti aspettavi questa mail, puoi ignorarla.

{sede}"""
OGGETTO_RICHIESTA = "{app}: il tuo link per entrare"
TESTO_RICHIESTA = """Ciao {nome},

hai chiesto un link per entrare in {app}. Eccolo:

{link}

Vale {durata} e si può usare una sola volta.

Se non l'hai chiesto tu, ignora questa mail: senza aprire il link nessuno può entrare.

{sede}"""


# ---------------------------------------------------------------- impostazioni

def _ore():
    v = imp("portale_ore")
    return min(max(int(v), 1), ORE_MAX) if v.isdigit() else 24


def _durata(ore=None):
    ore = ore or _ore()
    if ore % 24 == 0:
        return "1 giorno" if ore == 24 else f"{ore // 24} giorni"
    return "1 ora" if ore == 1 else f"{ore} ore"


def _modello():
    return dict(oggetto=imp("portale_oggetto") or OGGETTO, testo=imp("portale_testo") or TESTO)


def _impostazioni():
    return dict(**_modello(), ore=_ore(), conferma=imp("portale_conferma") == "1", traccia=imp("portale_traccia") != "0",
                ore_max=ORE_MAX, segnaposto=["{nome}", "{cognome}", "{link}", "{durata}", "{nuovo_link}", "{sede}", "{app}"])


def _base():
    """Indirizzo pubblico della piattaforma; fuori da una richiesta vale solo quello scritto nelle impostazioni."""
    return (imp("indirizzo") or (request.url_root if has_request_context() else "")).rstrip("/")


def _componi(modello, u, link, base):
    nome = (u.get("c_nome") or "").strip() or (u.get("nome") or "").split(" ")[0]
    valori = {"{nome}": nome, "{cognome}": (u.get("c_cognome") or "").strip(), "{link}": link, "{durata}": _durata(),
              "{nuovo_link}": base + "/entra", "{sede}": imp("nome_sede"), "{app}": imp("nome_app")}
    out = []
    for t in (modello["oggetto"], modello["testo"]):
        for k, v in valori.items():
            t = t.replace(k, v)
        out.append(t)
    return " ".join(out[0].split())[:200], out[1]


# ---------------------------------------------------------------- posta

def _posta_pronta():
    try:
        from moduli import integrazioni
        return bool(integrazioni._stato("posta")["pronta"])
    except Exception:
        return False


def _disiscritto(email):
    try:
        from moduli.campagne import disiscritto
        return bool(disiscritto(email))
    except Exception:
        return False


def _spedisci(a, oggetto, corpo):
    """-> (riuscita, frase). La frase non contiene mai il testo della mail (dentro c'è il link)."""
    try:
        from moduli import integrazioni
    except ImportError:
        return False, "non mandata: manca il modulo «Integrazioni»"
    try:
        integrazioni.manda_posta(a, oggetto, corpo)
        return True, "mandata"
    except integrazioni.Errore as e:
        return False, "non mandata: " + " ".join(str(e).split())[:200]
    except Exception as e:
        return False, "non mandata: errore imprevisto (" + type(e).__name__ + ")"


# ---------------------------------------------------------------- link personali

def _impronta(token):
    return hashlib.sha256(token.encode()).hexdigest()


def _nuovo_link(utente_id, motivo, tieni_gli_altri=False):
    """Crea un link per un profilo «socio» attivo. -> codice in chiaro (non viene salvato) oppure None."""
    u = una("select id from utenti where id=? and ruolo='socio' and attivo=1", (utente_id,))
    if not u:
        return None
    d, token, adesso = db(), secrets.token_urlsafe(32), datetime.now()
    if tieni_gli_altri:  # richieste dalla pagina pubblica: non annullano il link che la persona ha già, ma ne restano al massimo tre
        d.execute("delete from portale_link where utente_id=? and usato is null and id not in "
                  "(select id from portale_link where utente_id=? and usato is null order by id desc limit 2)", (utente_id, utente_id))
    else:
        d.execute("delete from portale_link where utente_id=? and usato is null", (utente_id,))
    d.execute("delete from portale_link where scade < ?", ((adesso - timedelta(days=30)).isoformat(timespec="seconds"),))
    d.execute("insert into portale_link(utente_id, hash, creato, scade, motivo) values(?,?,?,?,?)",
              (utente_id, _impronta(token), adesso.isoformat(timespec="seconds"),
               (adesso + timedelta(hours=_ore())).isoformat(timespec="seconds"), motivo))
    d.commit()
    return token


def _utente(uid):
    return una("select u.id, u.email, u.nome, u.ruolo, u.attivo, u.contatto_id, u.livello_id, u.ultimo, c.nome c_nome, c.cognome c_cognome "
               "from utenti u left join contatti c on c.id=u.contatto_id where u.id=?", (uid,))


def _segna_mail(uid, stato, conta=False):
    d = db()
    d.execute("update portale_utenti set mail_stato=?, mail_quando=?, inviti=inviti+? where utente_id=?", (stato[:240], ora(), 1 if conta else 0, uid))
    d.commit()


def _manda_link(uid, base, motivo):
    """Crea un link nuovo e lo manda. -> (esito, frase) con esito 'mandata' | 'saltata' | 'errore'."""
    u = _utente(uid)
    if not u or u["ruolo"] != "socio" or not u["attivo"]:
        return "saltata", "profilo non attivo"
    richiesta = motivo == "richiesta"
    if not EMAIL.fullmatch(u["email"] or ""):
        esito = ("saltata", "non mandata: la mail del profilo non è valida")
    elif not _posta_pronta():
        esito = ("saltata", "non mandata: la posta non è collegata")
    elif not base:
        esito = ("saltata", "non mandata: manca l'indirizzo pubblico nelle impostazioni")
    elif not richiesta and _disiscritto(u["email"]):
        esito = ("saltata", "non mandata: la persona si è disiscritta dalle mail")
    else:
        token = _nuovo_link(uid, motivo, tieni_gli_altri=richiesta)
        if not token:
            return "saltata", "profilo non attivo"
        modello = dict(oggetto=OGGETTO_RICHIESTA, testo=TESTO_RICHIESTA) if richiesta else _modello()
        oggetto, corpo = _componi(modello, u, f"{base}/entra/{token}", base)
        riuscita, frase = _spedisci(u["email"], oggetto, corpo)
        if not riuscita:  # nessuno ha ricevuto quel link: non serve tenerlo
            db().execute("delete from portale_link where hash=?", (_impronta(token),))
            db().commit()
        esito = ("mandata" if riuscita else "errore", ("mandata" if not richiesta else "link chiesto dalla persona: mandato") if riuscita else frase)
    _segna_mail(uid, esito[1], conta=esito[0] == "mandata" and not richiesta)
    return esito


def _in_fondo(f, *a):
    if SINCRONO:
        return f(*a)

    def lavoro():
        with app.app_context():
            try:
                f(*a)
            except Exception:
                pass
    threading.Thread(target=lavoro, daemon=True).start()


def _lavoro_invii(lid, uids, base, motivo):
    d = db()
    try:
        for uid in uids:
            esito = _manda_link(uid, base, motivo)[0]
            colonna = {"mandata": "mandate", "saltata": "saltate"}.get(esito, "errori")
            d.execute(f"update portale_lavori set fatti=fatti+1, {colonna}={colonna}+1, aggiornato=? where id=?", (ora(), lid))
            d.commit()
        d.execute("update portale_lavori set stato='finito', aggiornato=? where id=?", (ora(), lid))
    except Exception as e:
        d.execute("update portale_lavori set stato='interrotto', nota=?, aggiornato=? where id=?", (type(e).__name__, ora(), lid))
    d.commit()
    r = una("select * from portale_lavori where id=?", (lid,))
    registro("portale: invio dei link " + r["stato"], f"{r['cosa']}: {r['mandate']} mandate, {r['saltate']} non mandate, {r['errori']} errori", chi=r["chi"])


def _lavoro_aperto():
    """L'invio in corso, se c'è. Uno fermo da più di mezz'ora (processo riavviato) viene chiuso come interrotto."""
    r = una("select * from portale_lavori where stato='in corso' order by id desc limit 1")
    if r and r["aggiornato"] < (datetime.now() - timedelta(minutes=30)).isoformat(timespec="seconds"):
        db().execute("update portale_lavori set stato='interrotto', nota='fermato da un riavvio' where id=?", (r["id"],))
        db().commit()
        return None
    return r


def _avvia_invii(uids, cosa, motivo, chi):
    d = db()
    cur = d.execute("insert into portale_lavori(creato, aggiornato, chi, cosa, totale) values(?,?,?,?,?)", (ora(), ora(), chi, cosa, len(uids)))
    d.commit()
    _in_fondo(_lavoro_invii, cur.lastrowid, list(uids), _base(), motivo)
    return cur.lastrowid


# ---------------------------------------------------------------- creare i profili

def _livello(lid):
    try:
        return una("select id, nome from livelli where id=?", (int(lid),))
    except (TypeError, ValueError):
        return None


def _a_pezzi(ids, n=400):
    for i in range(0, len(ids), n):
        yield ids[i:i + n]


def _esamina(ids):
    """Divide i contatti in: da invitare, già con un profilo, scartati (con il motivo). Non scrive niente."""
    contatti = []
    for pezzo in _a_pezzi(ids):
        contatti += righe(f"select id, nome, cognome, email from contatti where id in ({','.join('?' * len(pezzo))})", pezzo)
    con_profilo = {r["contatto_id"] for r in righe("select contatto_id from utenti where contatto_id is not null")}
    mail_usate = {r["email"].lower() for r in righe("select email from utenti")}
    nuovi, gia, scartati, viste = [], [], [], set()
    for c in sorted(contatti, key=lambda x: x["id"]):
        chi = f"{c['nome']} {c['cognome']}".strip() or f"contatto {c['id']}"
        email = (c["email"] or "").strip().lower()
        if c["id"] in con_profilo or (email and email in mail_usate):
            gia.append(dict(id=c["id"], nome=chi))
        elif not email:
            scartati.append(dict(id=c["id"], nome=chi, motivo="senza mail"))
        elif not EMAIL.fullmatch(email) or len(email) > 120:
            scartati.append(dict(id=c["id"], nome=chi, motivo="mail scritta male"))
        elif email in viste:
            scartati.append(dict(id=c["id"], nome=chi, motivo="stessa mail di un altro contatto"))
        else:
            viste.add(email)
            nuovi.append(dict(id=c["id"], nome=chi, email=email))
    return nuovi, gia, scartati


def _crea_profili(nuovi, liv, chi):
    """Un profilo «socio» per contatto, con una password casuale che non viene comunicata a nessuno. -> [(utente_id, contatto_id)]"""
    d, creati, adesso = db(), [], ora()
    for c in nuovi:
        # la password è una stringa casuale di 43 caratteri: non ha bisogno di essere «allungata», e così 500 inviti non bloccano la pagina
        h = generate_password_hash(secrets.token_urlsafe(32), method="pbkdf2:sha256:1000")
        try:
            cur = d.execute("insert into utenti(email, nome, hash, ruolo, contatto_id, creato, livello_id) values(?,?,?,'socio',?,?,?)",
                            (c["email"], c["nome"][:80] or c["email"].split("@")[0], h, c["id"], adesso, liv["id"]))
        except sqlite3.IntegrityError:
            continue
        d.execute("insert or replace into portale_utenti(utente_id, invitato, invitato_da) values(?,?,?)", (cur.lastrowid, adesso, chi))
        creati.append((cur.lastrowid, c["id"]))
    d.commit()
    for _uid, cid in creati:
        evento("portale_invitato", cid, livello=liv["nome"])
    return creati


def _ids_richiesti(j):
    """-> (lista di id dei contatti, descrizione) oppure (None, frase d'errore)."""
    if j.get("etichetta_id"):
        e = una("select id, nome from etichette where id=?", (j["etichetta_id"],)) if str(j["etichetta_id"]).isdigit() else None
        if not e:
            return None, "Questa etichetta non c'è più: ricarica la pagina e scegline un'altra."
        return [r["contatto_id"] for r in righe("select contatto_id from contatti_etichette where etichetta_id=?", (e["id"],))], f"etichetta «{e['nome']}»"
    ids = sorted({int(x) for x in (j.get("contatti") or []) if str(x).isdigit()}) if isinstance(j.get("contatti"), list) else []
    if not ids:
        return None, "Scegli almeno un contatto, oppure un'etichetta."
    return ids, "1 contatto" if len(ids) == 1 else f"{len(ids)} contatti scelti"


# ---------------------------------------------------------------- per il team

def _numeri():
    r = una("""select count(*) tutti, coalesce(sum(u.attivo),0) attivi,
        coalesce(sum(u.attivo=1 and u.ultimo is not null),0) entrati,
        coalesce(sum(u.attivo=1 and u.ultimo is null),0) mai,
        coalesce(sum(u.attivo=1 and u.ultimo is null and p.utente_id is not null),0) invitati,
        coalesce(sum(u.attivo=1 and u.ultimo is null and p.utente_id is not null and not exists
          (select 1 from portale_link k where k.utente_id=u.id and k.usato is null and k.scade > ?)),0) senza_link,
        coalesce(sum(u.attivo=0),0) disattivati
      from utenti u left join portale_utenti p on p.utente_id=u.id where u.ruolo='socio'""", (ora(),))
    return r


def _per_livello():
    pred = una("select id from livelli order by predefinito desc, ordine, id limit 1")
    return righe("""select l.id, l.nome, l.colore, count(u.id) attivi, coalesce(sum(u.ultimo is not null),0) entrati,
        coalesce(sum(u.ultimo is null),0) mai, coalesce(sum(u.ultimo is null and p.utente_id is not null),0) invitati
      from livelli l left join utenti u on coalesce(u.livello_id, ?)=l.id and u.ruolo='socio' and u.attivo=1
      left join portale_utenti p on p.utente_id=u.id group by l.id order by l.ordine, l.id""", ((pred or {}).get("id"),))


@bp.route("/api/portale")
@solo_team
def api_portale():
    return jsonify(numeri=_numeri(), livelli=_per_livello(), posta=_posta_pronta(), impostazioni=_impostazioni(), lavoro=_lavoro_aperto(),
                   ultimo_lavoro=una("select * from portale_lavori where stato<>'in corso' order by id desc limit 1"),
                   entra=_base() + "/entra", durata=_durata(),
                   etichette=righe("select e.id, e.nome, count(ce.contatto_id) quanti from etichette e "
                                   "left join contatti_etichette ce on ce.etichetta_id=e.id group by e.id having quanti>0 order by e.nome"))


def _simile(q):
    return "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


FILTRI = {"tutti": "1=1", "entrati": "u.attivo=1 and u.ultimo is not null", "mai": "u.attivo=1 and u.ultimo is null",
          "invitati": "u.attivo=1 and u.ultimo is null and p.utente_id is not null",
          "senza_link": "u.attivo=1 and u.ultimo is null and p.utente_id is not null and not exists "
                        "(select 1 from portale_link k where k.utente_id=u.id and k.usato is null and k.scade > :ora)",
          "disattivati": "u.attivo=0"}


@bp.route("/api/portale/utenti")
@solo_team
def api_utenti():
    a = request.args
    filtro, q = a.get("filtro") if a.get("filtro") in FILTRI else "tutti", testo(a, "q", 80)
    pagina = max(int(a.get("pagina")) if (a.get("pagina") or "").isdigit() else 1, 1)
    pred = una("select id from livelli order by predefinito desc, ordine, id limit 1")
    dove, par = ["u.ruolo='socio'", FILTRI[filtro]], dict(ora=ora(), pred=(pred or {}).get("id"), n=PER_PAGINA, salta=(pagina - 1) * PER_PAGINA)
    if q:
        dove.append("(u.nome like :q escape '\\' or u.email like :q escape '\\')")
        par["q"] = _simile(q)
    if (a.get("livello") or "").isdigit():
        dove.append("coalesce(u.livello_id, :pred)=:liv")
        par["liv"] = int(a["livello"])
    dove = " and ".join(dove)
    comune = f"from utenti u left join portale_utenti p on p.utente_id=u.id left join livelli l on l.id=coalesce(u.livello_id, :pred) where {dove}"
    totale = una("select count(*) n " + comune, par)["n"]
    elenco = righe("""select u.id, u.email, u.nome, u.attivo, u.creato, u.contatto_id, l.id livello_id, l.nome livello, l.colore,
        p.invitato, p.invitato_da, p.primo_ingresso, p.mail_stato, p.mail_quando, p.inviti,
        max(coalesce(u.ultimo,''), coalesce((select max(a.ultima) from portale_accessi a where a.utente_id=u.id),'')) ultimo,
        (select max(k.scade) from portale_link k where k.utente_id=u.id and k.usato is null and k.scade > :ora) link_fino
      """ + comune + " order by (u.ultimo is null) desc, coalesce(p.invitato, u.creato) desc, u.id desc limit :n offset :salta", par)
    return jsonify(utenti=elenco, totale=totale, pagina=pagina, pagine=max((totale + PER_PAGINA - 1) // PER_PAGINA, 1), per_pagina=PER_PAGINA)


@bp.route("/api/portale/contatti")
@solo_team
def api_contatti():
    """Contatti da scegliere per l'invito: per ognuno dice se ha una mail e se ha già un profilo."""
    q = testo(request.args, "q", 80)
    dove, par = "1=1", []
    if q:
        dove, s = "(c.nome || ' ' || c.cognome like ? escape '\\' or c.cognome || ' ' || c.nome like ? escape '\\' or c.email like ? escape '\\')", _simile(q)
        par = [s, s, s]
    if (request.args.get("id") or "").isdigit():
        dove, par = "c.id=?", [int(request.args["id"])]
    return jsonify(contatti=righe(f"""select c.id, trim(c.nome || ' ' || c.cognome) nome, c.email,
        exists(select 1 from utenti u where u.contatto_id=c.id or (c.email is not null and c.email<>'' and lower(u.email)=lower(c.email))) ha_profilo
      from contatti c where {dove} order by ha_profilo, (c.email is null or c.email=''), c.cognome, c.nome limit 40""", par))


@bp.route("/api/portale/anteprima", methods=["POST"])
@solo_team
def api_anteprima():
    """Che cosa succederebbe con questo invito (senza fare niente) e come si leggerà la mail."""
    j = request.get_json(force=True, silent=True) or {}
    out = {}
    if j.get("etichetta_id") or j.get("contatti"):
        ids, cosa = _ids_richiesti(j)
        if ids is None:
            return errore(cosa)
        if len(ids) > MAX_INVITO:
            return errore(f"Sono {len(ids)} contatti: se ne possono invitare al massimo {MAX_INVITO} per volta. Dividili con due etichette.")
        nuovi, gia, scartati = _esamina(ids)
        disiscritti = sum(1 for c in nuovi if _disiscritto(c["email"])) if len(nuovi) <= 2000 else None
        out.update(cosa=cosa, nuovi=len(nuovi), gia=len(gia), scartati=scartati[:200], scartati_totale=len(scartati), disiscritti=disiscritti)
    if "testo" in j or "oggetto" in j:
        modello = dict(oggetto=testo(j, "oggetto", 200) or OGGETTO, testo=str(j.get("testo") or TESTO)[:6000])
        base = _base()
        oggetto, corpo = _componi(modello, dict(c_nome="Maria", c_cognome="Rossi", nome="Maria Rossi"), base + "/entra/" + "x" * 12 + "…", base)
        out.update(oggetto=oggetto, corpo=corpo, manca_link="{link}" not in modello["testo"])
    return jsonify(out)


@bp.route("/api/portale/invita", methods=["POST"])
@solo_team
def api_invita():
    j = request.get_json(force=True, silent=True) or {}
    liv = _livello(j.get("livello_id"))
    if not liv:
        return errore("Scegli il livello di accesso da dare a queste persone.")
    ids, cosa = _ids_richiesti(j)
    if ids is None:
        return errore(cosa)
    if len(ids) > MAX_INVITO:
        return errore(f"Sono {len(ids)} contatti: se ne possono invitare al massimo {MAX_INVITO} per volta. Dividili con due etichette.")
    manda = j.get("manda", True) is not False
    if manda and _lavoro_aperto():
        return errore("C'è già un invio di link in corso: aspetta che finisca, poi riprova.", 409)
    nuovi, gia, scartati = _esamina(ids)
    creati = _crea_profili(nuovi, liv, g.utente["nome"])
    posta = _posta_pronta()
    out = dict(ok=True, creati=len(creati), gia=len(gia), scartati=scartati[:200], scartati_totale=len(scartati), posta=posta, livello=liv["nome"])
    registro("portale: invitati", f"{cosa}, livello «{liv['nome']}»: {len(creati)} profili creati, {len(gia)} c'erano già, {len(scartati)} scartati")
    uids = [u for u, _c in creati]
    if not uids:
        return jsonify(out)
    if not manda or not posta:
        motivo = "non mandata: la posta non è collegata" if manda else "non mandata: invito creato senza mail"
        for pezzo in _a_pezzi(uids):
            db().execute(f"update portale_utenti set mail_stato=?, mail_quando=? where utente_id in ({','.join('?' * len(pezzo))})", [motivo, ora()] + pezzo)
        db().commit()
        if len(uids) == 1:  # una persona sola: il link si può copiare subito
            out.update(utente_id=uids[0], link=f"{_base()}/entra/{_nuovo_link(uids[0], 'team')}", durata=_durata())
        return jsonify(out)
    if len(uids) == 1:
        esito, frase = _manda_link(uids[0], _base(), "invito")
        out.update(utente_id=uids[0], mail=frase, mandata=esito == "mandata")
        if esito != "mandata":
            out.update(link=f"{_base()}/entra/{_nuovo_link(uids[0], 'team')}", durata=_durata())
        return jsonify(out)
    out["lavoro"] = _avvia_invii(uids, f"inviti, {cosa}", "invito", g.utente["nome"])
    return jsonify(out)


def _socio(uid):
    """Il profilo su cui il team può agire da qui: solo «socio». Per il team e gli amministratori non esiste."""
    u = _utente(uid)
    return u if u and u["ruolo"] == "socio" else None


NON_SOCIO = "Da qui si gestiscono solo i profili dei soci: questo profilo non c'è o è del team."


@bp.route("/api/portale/utenti/<int:uid>/link", methods=["POST"])
@solo_team
def api_link(uid):
    """Rigenera il link personale e lo mostra una sola volta: quelli di prima smettono di valere."""
    u = _socio(uid)
    if not u:
        return errore(NON_SOCIO, 404)
    if not u["attivo"]:
        return errore("Questo profilo è disattivato: riattivalo prima di creare un link.")
    token = _nuovo_link(uid, "team")
    registro("portale: link rigenerato", u["email"])
    return jsonify(ok=True, link=f"{_base()}/entra/{token}", durata=_durata(), nome=u["nome"])


@bp.route("/api/portale/utenti/<int:uid>/manda", methods=["POST"])
@solo_team
def api_manda(uid):
    u = _socio(uid)
    if not u:
        return errore(NON_SOCIO, 404)
    if not u["attivo"]:
        return errore("Questo profilo è disattivato: riattivalo prima di mandare un link.")
    esito, frase = _manda_link(uid, _base(), "rinnovo")
    registro("portale: link mandato di nuovo", f"{u['email']}: {frase}")
    if esito != "mandata":
        return errore("Mail " + frase + ". Puoi copiare il link e darlo tu alla persona.", 409)
    return jsonify(ok=True, mail=frase)


@bp.route("/api/portale/rimanda", methods=["POST"])
@solo_team
def api_rimanda():
    """Manda un link nuovo a tutte le persone invitate che non sono ancora entrate."""
    if not _posta_pronta():
        return errore("La posta non è collegata: la imposta un amministratore in «Integrazioni». Nel frattempo puoi copiare i link uno per uno.", 409)
    if _lavoro_aperto():
        return errore("C'è già un invio di link in corso: aspetta che finisca, poi riprova.", 409)
    uids = [r["id"] for r in righe("select u.id from utenti u join portale_utenti p on p.utente_id=u.id "
                                   "where u.ruolo='socio' and u.attivo=1 and u.ultimo is null order by u.id")]
    if not uids:
        return errore("Non c'è nessuna persona invitata che deve ancora entrare.")
    registro("portale: link mandati di nuovo", f"{len(uids)} persone non ancora entrate")
    return jsonify(ok=True, quanti=len(uids), lavoro=_avvia_invii(uids, "nuovo link a chi non è entrato", "rinnovo", g.utente["nome"]))


@bp.route("/api/portale/utenti/<int:uid>/attivo", methods=["POST"])
@solo_team
def api_attivo(uid):
    u = _socio(uid)
    if not u:
        return errore(NON_SOCIO, 404)
    attivo = 1 if (request.get_json(force=True, silent=True) or {}).get("attivo") else 0
    d = db()
    d.execute("update utenti set attivo=? where id=? and ruolo='socio'", (attivo, uid))
    if not attivo:  # chi è disattivato perde anche i link ancora buoni
        d.execute("delete from portale_link where utente_id=? and usato is null", (uid,))
    d.commit()
    registro("portale: profilo " + ("riattivato" if attivo else "disattivato"), u["email"])
    return jsonify(ok=True, attivo=attivo)


@bp.route("/api/portale/utenti/<int:uid>/livello", methods=["POST"])
@solo_team
def api_livello(uid):
    u, liv = _socio(uid), _livello((request.get_json(force=True, silent=True) or {}).get("livello_id"))
    if not u:
        return errore(NON_SOCIO, 404)
    if not liv:
        return errore("Scegli un livello fra quelli in elenco.")
    db().execute("update utenti set livello_id=? where id=? and ruolo='socio'", (liv["id"], uid))
    db().commit()
    registro("portale: livello cambiato", f"{u['email']}: {liv['nome']}")
    return jsonify(ok=True, livello=liv["nome"])


@bp.route("/api/portale/lavoro/<int:lid>")
@solo_team
def api_lavoro(lid):
    _lavoro_aperto()
    r = una("select * from portale_lavori where id=?", (lid,))
    return jsonify(lavoro=r) if r else errore("Invio non trovato.", 404)


@bp.route("/api/portale/impostazioni", methods=["POST"])
@solo_team
def api_impostazioni():
    """Il testo della mail lo può cambiare il team; durata del link e le altre scelte solo un amministratore."""
    j = request.get_json(force=True, silent=True) or {}
    if "testo" in j or "oggetto" in j:
        oggetto, corpo = testo(j, "oggetto", 200), str(j.get("testo") or "").replace("\r\n", "\n").strip()[:6000]
        if j.get("ripristina"):
            oggetto, corpo = OGGETTO, TESTO
        if not oggetto or not corpo:
            return errore("Servono sia l'oggetto sia il testo della mail.")
        if "{link}" not in corpo:
            return errore("Nel testo manca {link}: è il punto in cui compare il link personale. Senza, la persona non può entrare.")
        metti_imp("portale_oggetto", oggetto)
        metti_imp("portale_testo", corpo)
    regole = [k for k in ("ore", "conferma", "traccia") if k in j]
    if regole:
        if g.utente["ruolo"] != "admin":
            return errore("La durata del link e le altre regole le cambia solo un amministratore.", 403)
        if "ore" in j:
            if not str(j["ore"]).isdigit() or not 1 <= int(j["ore"]) <= ORE_MAX:
                return errore(f"La durata del link va da 1 a {ORE_MAX} ore (7 giorni).")
            metti_imp("portale_ore", str(int(j["ore"])))
        if "conferma" in j:
            metti_imp("portale_conferma", "1" if j["conferma"] else "0")
        if "traccia" in j:
            metti_imp("portale_traccia", "1" if j["traccia"] else "0")
    registro("portale: impostazioni", ", ".join(k for k in j if k in ("oggetto", "testo", "ore", "conferma", "traccia", "ripristina")))
    return jsonify(ok=True, impostazioni=_impostazioni(), durata=_durata())


@riquadro
def _riquadri():
    n = _numeri()
    if not n["invitati"] and not una("select 1 from portale_utenti limit 1"):
        return []
    return [dict(titolo="Invitati non ancora entrati", valore=n["invitati"], vista="portale",
                 nota=f"{n['senza_link']} con il link scaduto" if n["senza_link"] else "", tono="attenzione" if n["senza_link"] else "")]


@azione("portale_invita", "Invita al portale", [dict(nome="livello", etichetta="Livello di accesso", tipo="scelta",
                                                    scelte=lambda: [(str(r["id"]), r["nome"]) for r in righe("select id, nome from livelli order by ordine, id")])])
def _az_invita(contatto_id, p, _dati):
    liv = _livello(p.get("livello")) or una("select id, nome from livelli order by predefinito desc, ordine, id limit 1")
    if not contatto_id or not liv:
        return "niente da fare: manca il contatto o il livello"
    nuovi, gia, scartati = _esamina([contatto_id])
    if gia:
        return "ha già un profilo"
    if not nuovi:
        return "non invitato: " + (scartati[0]["motivo"] if scartati else "il contatto non c'è più")
    creati = _crea_profili(nuovi, liv, (g.get("utente") or {}).get("nome") or "automazione")
    if not creati:
        return "ha già un profilo"
    base = _base()
    _in_fondo(_manda_link, creati[0][0], base, "invito")
    return f"invitato con il livello «{liv['nome']}»" + ("" if _posta_pronta() and base else " (mail non mandata: il link si copia da «Portale»)")


# ---------------------------------------------------------------- ultimo accesso
#
# utenti.ultimo cambia solo quando si apre una sessione, e una sessione dura 14 giorni. Per sapere chi usa davvero la
# piattaforma si tiene una riga al giorno per persona (prima e ultima volta, quante volte), scritta al massimo ogni dieci
# minuti: il controllo è un dizionario in memoria, quindi quasi tutte le richieste non toccano il database.

@bp.before_app_request
def _traccia():
    uid = session.get("uid")
    if not uid or request.path.startswith("/static/"):
        return
    adesso = time.time()
    if adesso - VISTI.get(uid, 0) < 600:
        return
    VISTI[uid] = adesso
    try:
        if imp("portale_traccia") == "0":
            return
        t = ora()
        d = db()
        d.execute("insert into portale_accessi(utente_id, giorno, prima, ultima) select id, ?, ?, ? from utenti where id=? and attivo=1 "
                  "on conflict(utente_id, giorno) do update set ultima=excluded.ultima, volte=volte+1", (t[:10], t, t, uid))
        d.commit()
    except Exception:
        pass


# ---------------------------------------------------------------- pagine pubbliche

PAGINA = """<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="referrer" content="no-referrer">
<title>{{ app_nome }} — entra con un link</title>
<link rel="stylesheet" href="/static/app.css">
<style>body{display:grid;place-items:center;padding:20px}.scatola{width:min(440px,100%)}.scatola .marca{padding:0 0 18px}.scatola label{margin-top:12px}.trappola{position:absolute;left:-9999px}.largo{width:100%;justify-content:center;margin-top:16px}</style>
<link rel="stylesheet" href="/tema.css">
</head>
<body>
<main class="scatola" style="padding:0">
  <div class="marca"><i>{{ app_nome[0] }}</i><div><b>{{ app_nome }}</b><small class="mut">{{ sede }}</small></div></div>
  <div class="card">
  {% if stato == "mandato" %}<h1>Controlla la posta</h1>
    <p class="sotto" role="status">Se l’indirizzo è registrato, ti abbiamo scritto. Nella mail c’è un link per entrare: vale {{ durata }} e si usa una volta sola.</p>
    <p class="mut" style="font-size:13.5px">Non arriva niente? Guarda nella posta indesiderata, controlla di aver scritto l’indirizzo giusto, oppure chiedi alla sede.</p>
    <a class="b" href="/entra">Scrivi un altro indirizzo</a>
  {% elif stato == "troppi" %}<h1>Troppe richieste</h1>
    <p class="sotto" role="alert">Da questo collegamento sono partite troppe richieste. Aspetta un’ora e riprova, oppure chiedi il link alla sede.</p>
    <a class="b" href="/accesso">Vai all’accesso</a>
  {% elif stato == "conferma" %}<h1>Ciao{{ ' ' + nome if nome else '' }}</h1>
    <p class="sotto">Il tuo link è buono. Premi il bottone per entrare.</p>
    <form method="post"><button class="b p largo">Entra</button></form>
  {% elif stato in ("scaduto", "usato", "falso") %}
    <h1>{{ {'scaduto': 'Link scaduto', 'usato': 'Link già usato', 'falso': 'Link non valido'}[stato] }}</h1>
    <p class="sotto" role="alert">{{ {'scaduto': 'Questo link non vale più: è passato troppo tempo da quando te l’abbiamo mandato.',
      'usato': 'Questo link è già stato usato una volta, e vale una volta sola.',
      'falso': 'Questo link non corrisponde a nessun invito. Può essere stato copiato a metà, oppure è stato sostituito da uno più recente.'}[stato] }}
      Te ne mandiamo subito uno nuovo: basta la tua mail.</p>
    <a class="b p largo" href="/entra">Chiedi un nuovo link</a>
  {% else %}<h1>Entra con un link</h1>
    <p class="sotto">Scrivi la tua mail: ti mandiamo un link personale per entrare, senza password.</p>
    {% if avviso %}<div class="avviso rosso" role="alert">{{ avviso }}</div>{% endif %}
    <form method="post" action="/entra" novalidate>
      <div class="trappola" aria-hidden="true"><label>Sito<input type="text" name="sito" tabindex="-1" autocomplete="off"></label></div>
      <input type="hidden" name="gettone" value="{{ gettone }}">
      <label class="c">Mail<input type="email" name="email" value="{{ email }}" autocomplete="email" required autofocus></label>
      <button class="b p largo">Mandami il link</button>
    </form>
    <p class="sotto" style="margin:14px 0 0">Hai una password? <a href="/accesso">Entra dalla pagina di accesso</a></p>
  {% endif %}
  </div>
</main>
</body>
</html>"""


def _pagina(stato, codice=200, **k):
    return render_template_string(PAGINA, stato=stato, app_nome=imp("nome_app") or "Sede", sede=imp("nome_sede"), durata=_durata(),
                                  **{"avviso": "", "email": "", "gettone": "", "nome": "", **k}), codice


def _segna(reg, chiave):
    reg.setdefault(chiave, []).append(time.time())
    if len(reg) > 5000:  # il registro delle richieste non deve crescere senza limite
        limite = time.time() - 3600
        for k in [k for k, v in reg.items() if not v or v[-1] < limite]:
            reg.pop(k, None)


def _firma(ts, nonce):
    chiave = app.secret_key if isinstance(app.secret_key, bytes) else str(app.secret_key).encode()
    return hmac.new(chiave, f"portale|entra|{ts}|{nonce}".encode(), hashlib.sha256).hexdigest()[:40]


def _gettone():
    ts, nonce = int(time.time()), secrets.token_urlsafe(9)
    return f"{ts}.{nonce}.{_firma(ts, nonce)}"


def _gettone_buono(t):
    """Il gettone è firmato, dura due ore e vale per un solo invio. -> True se è buono (e lo consuma)."""
    p = str(t or "").split(".")
    if len(p) != 3 or not p[0].isdigit() or len(p[0]) > 12 or not re.fullmatch(r"[A-Za-z0-9_-]{8,20}", p[1]):
        return False
    if not hmac.compare_digest(_firma(int(p[0]), p[1]), p[2]):
        return False
    eta = time.time() - int(p[0])
    if eta > GETTONE_SECONDI or eta < -60:
        return False
    d = db()
    try:
        d.execute("insert into portale_gettoni(nonce, scade) values(?,?)", (p[1], int(p[0]) + GETTONE_SECONDI + 60))
        d.execute("delete from portale_gettoni where scade < ?", (int(time.time()),))
        d.commit()
    except sqlite3.IntegrityError:
        d.rollback()
        return False
    return True


def _richiesta(uid, base):
    try:
        _manda_link(uid, base, "richiesta")
    except Exception:
        pass


@bp.route("/entra", methods=["GET", "POST"])
def entra():
    """Chi ha un profilo chiede qui un nuovo link. La risposta è sempre la stessa, che l'indirizzo esista o no."""
    if request.method != "POST":
        return _pagina("modulo", gettone=_gettone())
    ip, f = nucleo.ip_cliente(), request.form
    if nucleo.troppi(RICHIESTE, "ip:" + ip, *LIM_IP):
        return _pagina("troppi", 429)
    _segna(RICHIESTE, "ip:" + ip)
    if f.get("sito"):  # campo trappola: a un robot si risponde come a tutti e non si fa niente
        return _pagina("mandato")
    email = testo(f, "email", 120).lower()
    if not _gettone_buono(f.get("gettone")):
        return _pagina("modulo", 400, gettone=_gettone(), email=email, avviso="La pagina è rimasta aperta troppo a lungo. Premi di nuovo il bottone.")
    if not EMAIL.fullmatch(email):
        return _pagina("modulo", 400, gettone=_gettone(), email=email, avviso="Scrivi una mail valida, per esempio nome@esempio.it.")
    chiave = "m:" + hashlib.sha256(email.encode()).hexdigest()[:24]
    oltre = nucleo.troppi(RICHIESTE, chiave, *LIM_INDIRIZZO)
    _segna(RICHIESTE, chiave)
    u = una("select id from utenti where lower(email)=? and attivo=1 and ruolo='socio'", (email,))
    if u and not oltre:
        _in_fondo(_richiesta, u["id"], _base())
    return _pagina("mandato")


def _apri_sessione(uid):
    """Apre la sessione con la stessa funzione del login di app.py; se non la trova fa gli stessi passi."""
    for nome in ("app", "__main__"):
        m = sys.modules.get(nome)
        f = getattr(m, "_apri_sessione", None)
        if callable(f) and getattr(m, "app", None) is app:
            return f(uid)
    session.clear()
    session.permanent = True
    session.update(uid=uid, csrf=secrets.token_hex(16))
    db().execute("update utenti set ultimo=? where id=?", (ora(), uid))
    db().commit()


@bp.route("/entra/<token>", methods=["GET", "POST"])
def entra_link(token):
    """Il link personale: se è buono apre la sessione (come il login) e porta alla pagina iniziale."""
    if request.method == "HEAD":  # i controlli automatici sui link non devono consumarlo
        return "", 200
    ip = nucleo.ip_cliente()
    if nucleo.troppi(SBAGLI, ip, *LIM_LINK):
        return _pagina("troppi", 429)
    impronta = _impronta(token) if TOKEN.fullmatch(token) else ""
    k = impronta and una("select k.id, k.hash, k.scade, k.usato, u.id uid, u.nome, u.ruolo, u.attivo, u.contatto_id, u.ultimo, u.livello_id "
                         "from portale_link k join utenti u on u.id=k.utente_id where k.hash=?", (impronta,))
    # il confronto dell'impronta è a tempo costante; un profilo del team o disattivato vale come «link non valido»
    if not k or not hmac.compare_digest(k["hash"], impronta) or k["ruolo"] != "socio" or not k["attivo"]:
        _segna(SBAGLI, ip)
        return _pagina("falso", 404)
    if k["usato"]:
        return _pagina("usato", 410)
    if k["scade"] <= ora():
        return _pagina("scaduto", 410)
    if request.method == "GET" and imp("portale_conferma") == "1":
        return _pagina("conferma", nome=(k["nome"] or "").split(" ")[0])
    d = db()
    usati = d.execute("update portale_link set usato=? where id=? and usato is null", (ora(), k["id"])).rowcount
    d.commit()
    if usati != 1:  # due aperture nello stesso istante: ne passa una sola
        return _pagina("usato", 410)
    _apri_sessione(k["uid"])
    VISTI.pop(k["uid"], None)
    prima_volta = not k["ultimo"]
    d.execute("update portale_utenti set primo_ingresso=coalesce(primo_ingresso, ?) where utente_id=?", (ora(), k["uid"]))
    d.execute("delete from portale_link where utente_id=? and usato is null", (k["uid"],))
    d.commit()
    g.utente = dict(id=k["uid"], nome=k["nome"])
    registro("entrato con il link personale", "primo ingresso" if prima_volta else "")
    if prima_volta:
        liv = nucleo.livello(dict(ruolo="socio", livello_id=k["livello_id"]))
        evento("portale_entrato", k["contatto_id"], livello=(liv or {}).get("nome", ""))
    return redirect("/")
