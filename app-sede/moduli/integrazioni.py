"""Integrazioni: posta (SMTP), SendFox, ElevenLabs, HeyGen, Higgsfield.

Regole di questo file:
- le chiavi stanno nelle impostazioni (`int_<servizio>_<campo>`) e non escono mai da nessuna rotta: si dice solo
  «impostata sì/no» e le ultime 4 lettere; le imposta o le toglie solo un amministratore;
- ogni chiamata verso l'esterno passa da `_http()` (o da `_smtp_sessione()` per la posta): nelle prove si sostituisce quella;
- ogni chiamata che costa parte da un comando esplicito, dice prima quanto consuma se si può sapere, e finisce nel registro;
- gli indirizzi qui sotto sono stati controllati sulla documentazione ufficiale l'11 dicembre 2026:
    SendFox     https://sendfox.com/developer/docs (API 1.6.0) e https://help.sendfox.com/article/278-endpoints
    ElevenLabs  https://elevenlabs.io/docs/api-reference/text-to-speech/convert, …/voices/search, …/user/subscription/get
    HeyGen      https://developers.heygen.com/docs/reference/create-video.md, upload-asset.md, get-video.md,
                list-avatar-looks.md, get-current-user.md (API v3)
    Higgsfield  https://docs.higgsfield.ai/docs/authentication.md e …/concepts/requests.md
"""
import json
import os
import re
import secrets
import smtplib
import socket
import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from email.message import EmailMessage
from email.utils import formataddr

from flask import Blueprint, g, has_app_context, jsonify, request, send_file

from nucleo import (FILE, app, azione, db, errore, imp, metti_imp, ora, registro, righe, schema, solo_admin, solo_team, testo, una)

bp = Blueprint("integrazioni", __name__)

schema("""
create table if not exists integrazioni_esiti(id integer primary key, quando text not null, servizio text not null, cosa text not null,
  contatto_id int, ok int not null, dettaglio text, chi text);
create table if not exists integrazioni_lavori(id integer primary key, tipo text not null, stato text not null, fatti int not null default 0,
  totale int not null default 0, esito text, creato text not null, finito text, chi text);
create table if not exists integrazioni_voce(id integer primary key, file text unique not null, caratteri int not null, modello text,
  voce text, quando text not null, chi text, inizio text);
create table if not exists integrazioni_video(id integer primary key, video_id text unique not null, titolo text, audio text,
  stato text not null, url text, pagina text, errore text, creato text not null, chi text);
""")

CARTELLA_VOCE = os.path.join(FILE, "integrazioni", "voce")
MODELLO_VOCE = "eleven_v4"       # il modello di punta multilingue indicato nella pagina «Models» di ElevenLabs
PROVA_VOCE_MAX = 1000            # lunghezza massima del testo nel riquadro «Prova la voce»
EMAIL = re.compile(r"[^@\s<>,;]+@[^@\s<>,;]+\.[A-Za-z]{2,}")
SINCRONO = False                 # le prove lo mettono a True: i lavori in sottofondo girano subito, senza thread

SERVIZI = {
    "posta": dict(nome="Posta (SMTP)", servono=["host", "mittente"], campi=[
        dict(nome="host", etichetta="Server SMTP", esempio="smtp.esempio.it"),
        dict(nome="porta", etichetta="Porta", esempio="587"),
        dict(nome="sicurezza", etichetta="Sicurezza", scelte=[["starttls", "STARTTLS (di solito porta 587)"], ["ssl", "SSL/TLS (di solito porta 465)"]]),
        dict(nome="utente", etichetta="Utente", esempio="sede@esempio.it"),
        dict(nome="password", etichetta="Password", segreto=True),
        dict(nome="mittente", etichetta="Indirizzo del mittente", esempio="sede@esempio.it")]),
    "sendfox": dict(nome="SendFox", servono=["token"], campi=[
        dict(nome="token", etichetta="Personal access token", segreto=True)]),
    "elevenlabs": dict(nome="ElevenLabs", servono=["chiave", "voce"], campi=[
        dict(nome="chiave", etichetta="Chiave API", segreto=True),
        dict(nome="voce", etichetta="Voce", elenco="voci"),
        dict(nome="voce_nome", nascosto=True),
        dict(nome="modello", etichetta="Modello", esempio=MODELLO_VOCE)]),
    "heygen": dict(nome="HeyGen", servono=["chiave", "avatar"], campi=[
        dict(nome="chiave", etichetta="Chiave API", segreto=True),
        dict(nome="avatar", etichetta="Avatar predefinito", elenco="avatar"),
        dict(nome="avatar_nome", nascosto=True)]),
    "higgsfield": dict(nome="Higgsfield", servono=["id", "segreto"], campi=[
        dict(nome="id", etichetta="ID della chiave (Key ID)"),
        dict(nome="segreto", etichetta="Segreto della chiave (Key secret)", segreto=True)]),
}


class Rete(Exception):
    """Il servizio non si è fatto raggiungere (rete, tempo scaduto)."""


class Errore(Exception):
    """Qualcosa è andato storto: il messaggio è già una frase in italiano da mostrare così com'è."""


# ---------------------------------------------------------------- impostazioni e segreti

def _chiave(servizio, campo):
    return f"int_{servizio}_{campo}"


def _val(servizio, campo):
    return (imp(_chiave(servizio, campo)) or "").strip()


def _segreti():
    return [v for s, d in SERVIZI.items() for c in d["campi"] if c.get("segreto") and len(v := _val(s, c["nome"])) >= 6]


def _pulisci(t, n=300):
    """Toglie da un testo qualunque segreto vi fosse finito dentro, e lo accorcia."""
    t = " ".join(str(t or "").split())
    for s in _segreti():
        t = t.replace(s, "•••")
    return t[:n]


def _stato(servizio):
    d = SERVIZI[servizio]
    campi = []
    for c in d["campi"]:
        if c.get("nascosto"):
            continue
        v = _val(servizio, c["nome"])
        r = dict(nome=c["nome"], etichetta=c["etichetta"], segreto=bool(c.get("segreto")), esempio=c.get("esempio", ""),
                 scelte=c.get("scelte"), elenco=c.get("elenco"))
        if c.get("segreto"):
            r.update(impostata=bool(v), coda=v[-4:] if len(v) >= 12 else "")
        else:
            r["valore"] = v
            if c.get("elenco"):
                r["valore_nome"] = _val(servizio, c["nome"] + "_nome")
        campi.append(r)
    try:
        prova = json.loads(imp(_chiave(servizio, "prova")) or "null")
    except ValueError:
        prova = None
    pronta = all(_val(servizio, n) for n in d["servono"])
    return dict(id=servizio, nome=d["nome"], campi=campi, pronta=pronta, prova=prova,
                stato="da collegare" if not pronta else "errore" if prova and not prova["ok"] else "collegato" if prova else "da provare")


def _nota(servizio, cosa, ok, dettaglio="", contatto_id=None, chi=None):
    db().execute("insert into integrazioni_esiti(quando, servizio, cosa, contatto_id, ok, dettaglio, chi) values(?,?,?,?,?,?,?)",
                 (ora(), servizio, cosa, contatto_id, 1 if ok else 0, _pulisci(dettaglio),
                  chi or (g.get("utente") or {}).get("nome") or "automazione"))
    db().execute("delete from integrazioni_esiti where id not in (select id from integrazioni_esiti order by id desc limit 400)")
    db().commit()


def _chi():
    return (g.get("utente") or {}).get("nome") or "automazione"


def _in_fondo(f, *a):
    """Fa girare f in un thread con il suo contesto, così chi ha generato l'evento non aspetta la rete."""
    if SINCRONO:
        return f(*a)

    def lavoro():
        with app.app_context():
            try:
                f(*a)
            except Exception as e:  # un lavoro in sottofondo non deve mai far cadere niente
                try:
                    _nota("sistema", "lavoro in sottofondo", False, str(e))
                except Exception:
                    pass
    threading.Thread(target=lavoro, daemon=True).start()


def _pausa(secondi):
    time.sleep(secondi)


# ---------------------------------------------------------------- la sola porta verso l'esterno

def _http(metodo, url, intestazioni=None, corpo=None, timeout=20):
    """-> (stato HTTP, intestazioni con nomi minuscoli, corpo in byte). Solleva Rete se non si arriva al servizio."""
    if not url.startswith("https://"):
        raise Rete("indirizzo non ammesso")
    richiesta = urllib.request.Request(url, data=corpo, method=metodo, headers=intestazioni or {})
    try:
        with urllib.request.urlopen(richiesta, timeout=min(timeout, 30)) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read(60 * 1024 * 1024)
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in (e.headers or {}).items()}, e.read(200000)
    except (socket.timeout, TimeoutError):
        raise Rete("tempo scaduto")
    except urllib.error.URLError as e:
        raise Rete("tempo scaduto" if isinstance(e.reason, (socket.timeout, TimeoutError)) else "non raggiungibile")
    except (OSError, ValueError):
        raise Rete("non raggiungibile")


def _messaggio_servizio(corpo):
    """Cerca la frase d'errore nelle forme usate dai quattro servizi."""
    try:
        j = json.loads(corpo.decode("utf-8", "replace"))
    except ValueError:
        return ""
    if not isinstance(j, dict):
        return ""
    for x in (j.get("error"), j.get("detail"), j):
        if isinstance(x, dict) and isinstance(x.get("message"), str):
            return x["message"]
        if isinstance(x, str):
            return x
    return ""


def _chiama(servizio, metodo, url, intestazioni, dati=None, corpo=None, timeout=20, grezzo=False, accetta=()):
    """Chiama un servizio e restituisce il JSON (o i byte, con grezzo=True). Ogni guaio diventa un Errore in italiano.
    accetta: stati HTTP che chi chiama vuole gestire da sé -> restituisce (stato, intestazioni, corpo)."""
    nome = SERVIZI[servizio]["nome"]
    h = {"Accept": "application/json", "User-Agent": "SedeDigitale/1.0", **intestazioni}
    if dati is not None:
        corpo, h["Content-Type"] = json.dumps(dati).encode(), "application/json"
    try:
        stato, hh, risposta = _http(metodo, url, h, corpo, timeout)
    except Rete as e:
        if str(e) == "tempo scaduto":
            raise Errore(f"{nome} non ha risposto in tempo (ho aspettato {min(timeout, 30)} secondi). Riprova tra poco.")
        raise Errore(f"Non riesco a raggiungere {nome}: controlla la connessione del server e riprova.")
    if stato in accetta:
        return stato, hh, risposta
    if stato >= 400:
        detto = _pulisci(_messaggio_servizio(risposta), 200)
        coda = f" ({nome} dice: «{detto}»)" if detto else ""
        if stato in (401, 403):
            raise Errore(f"{nome} non accetta la chiave: controlla di averla copiata tutta, che non sia scaduta o revocata.{coda}")
        if stato == 402:
            raise Errore(f"Il piano o il credito su {nome} non basta per questa operazione.{coda}")
        if stato == 404:
            raise Errore(f"{nome} non trova quello che ho chiesto: forse è stato cancellato dal loro lato.{coda}")
        if stato == 429:
            tra = hh.get("retry-after", "")
            raise Errore(f"{nome} ha ricevuto troppe richieste in poco tempo: riprova tra {tra + ' secondi' if tra.isdigit() else 'un minuto'}.")
        if stato >= 500:
            raise Errore(f"{nome} ha un problema in questo momento (errore {stato}). Non dipende da noi: riprova più tardi.")
        raise Errore(f"{nome} ha rifiutato la richiesta (errore {stato}).{coda}")
    if grezzo:
        return risposta
    try:
        j = json.loads(risposta.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        raise Errore(f"{nome} ha dato una risposta che non riesco a leggere. Riprova; se continua, il servizio ha un problema.")
    if not isinstance(j, (dict, list)):
        raise Errore(f"{nome} ha dato una risposta in una forma inattesa.")
    return j


def _serve(servizio, campo, cosa):
    v = _val(servizio, campo)
    if not v:
        raise Errore(f"{SERVIZI[servizio]['nome']} non è ancora collegato: manca {cosa}. La imposta un amministratore in «Integrazioni».")
    return v


CACHE = {}


def _cache(nome, f, secondi=300, aggiorna=False):
    v = CACHE.get(nome)
    if v and not aggiorna and time.time() - v[0] < secondi:
        return v[1]
    dato = f()
    CACHE[nome] = (time.time(), dato)
    return dato


# ---------------------------------------------------------------- posta (SMTP)

def _conf_posta():
    porta = _val("posta", "porta")
    sicurezza = _val("posta", "sicurezza") or "starttls"
    return dict(host=_val("posta", "host"), porta=int(porta) if porta.isdigit() else (465 if sicurezza == "ssl" else 587),
                sicurezza=sicurezza, utente=_val("posta", "utente"), password=_val("posta", "password"), mittente=_val("posta", "mittente"))


def _smtp_sessione(c):
    """Apre la sessione SMTP già autenticata. È la sola funzione che tocca la rete per la posta."""
    if c["sicurezza"] == "ssl":
        s = smtplib.SMTP_SSL(c["host"], c["porta"], timeout=20, context=ssl.create_default_context())
    else:
        s = smtplib.SMTP(c["host"], c["porta"], timeout=20)
        s.starttls(context=ssl.create_default_context())
    if c["utente"]:
        s.login(c["utente"], c["password"])
    return s


def _con_posta(f):
    """Apre la sessione, fa f(sessione), chiude. Traduce gli errori di SMTP."""
    c = _conf_posta()
    if not c["host"] or not c["mittente"]:
        raise Errore("La posta non è ancora collegata: mancano il server SMTP o il mittente. Li imposta un amministratore in «Integrazioni».")
    try:
        s = _smtp_sessione(c)
        try:
            return f(s, c)
        finally:
            try:
                s.quit()
            except Exception:
                pass
    except Errore:
        raise
    except smtplib.SMTPAuthenticationError:
        raise Errore("Il server di posta non accetta utente e password: controllali (con alcune caselle serve una «password per le app»).")
    except smtplib.SMTPRecipientsRefused:
        raise Errore("Il server di posta ha rifiutato l'indirizzo del destinatario.")
    except smtplib.SMTPSenderRefused:
        raise Errore("Il server di posta non accetta il mittente indicato: deve essere una casella di quell'account.")
    except ssl.SSLError:
        raise Errore("Il collegamento sicuro non è riuscito: prova l'altro tipo di sicurezza (STARTTLS con la porta 587, SSL/TLS con la 465).")
    except (socket.timeout, TimeoutError):
        raise Errore("Il server di posta non ha risposto in tempo: controlla nome del server e porta.")
    except (socket.gaierror, ConnectionError, OSError):
        raise Errore("Non riesco a raggiungere il server di posta: controlla nome del server e porta.")
    except smtplib.SMTPException as e:
        raise Errore("Il server di posta ha risposto con un errore: " + _pulisci(e, 160))


def manda_posta(a, oggetto, corpo):
    """Manda una mail di solo testo. Solleva Errore con una frase chiara se non parte."""
    a = (a or "").strip()
    if not EMAIL.fullmatch(a):
        raise Errore("L'indirizzo del destinatario non è una mail valida.")
    oggetto = " ".join(str(oggetto or "").split())[:200]
    if not oggetto or not str(corpo or "").strip():
        raise Errore("Servono sia l'oggetto sia il testo della mail.")

    def invia(s, c):
        m = EmailMessage()
        m["From"], m["To"], m["Subject"] = formataddr((imp("nome_sede"), c["mittente"])), a, oggetto
        m.set_content(str(corpo))
        s.send_message(m)
    _con_posta(invia)


def _segnaposto(t, c):
    return str(t or "").replace("{nome}", c.get("nome") or "").replace("{cognome}", c.get("cognome") or "")


def _posta_al_contatto(contatto_id, a, oggetto, corpo, chi):
    try:
        manda_posta(a, oggetto, corpo)
        _nota("posta", f"mail «{oggetto[:80]}» a {a}", True, "", contatto_id, chi)
    except Errore as e:
        _nota("posta", f"mail «{oggetto[:80]}» a {a}", False, str(e), contatto_id, chi)


# Quando un'azione non può fare il suo lavoro solleva Errore: il nucleo lo scrive nell'esito come «errore – …»
# e chi ha generato l'evento va avanti lo stesso.

@azione("manda_mail", "Manda una mail al contatto", [
    dict(nome="oggetto", etichetta="Oggetto (puoi usare {nome} e {cognome})", tipo="testo"),
    dict(nome="testo", etichetta="Testo della mail (puoi usare {nome} e {cognome})", tipo="lungo")])
def _az_mail(contatto_id, p, _dati):
    c = una("select nome, cognome, email from contatti where id=?", (contatto_id,))
    if not c or not EMAIL.fullmatch((c["email"] or "").strip()):
        raise Errore("mail non mandata: il contatto non ha una mail")
    try:  # chi si è disiscritto dalle campagne non riceve nemmeno le mail automatiche
        from moduli.campagne import disiscritto
        if disiscritto(c["email"]):
            return "non mandata: la persona si è disiscritta dalle mail"
    except ImportError:
        pass
    if not _val("posta", "host") or not _val("posta", "mittente"):
        _nota("posta", f"mail a {c['email']}", False, "La posta non è collegata.", contatto_id)
        raise Errore("mail non mandata: la posta non è ancora collegata (vedi «Integrazioni»)")
    oggetto, corpo = _segnaposto(p.get("oggetto"), c), _segnaposto(p.get("testo"), c)
    if not oggetto.strip() or not corpo.strip():
        raise Errore("mail non mandata: nell'automazione mancano oggetto o testo")
    _in_fondo(_posta_al_contatto, contatto_id, c["email"].strip(), oggetto, corpo, _chi())
    return f"in partenza per {c['email']}"


def _prova_posta():
    def saluta(s, c):
        s.noop()
        return f"Il server {c['host']} risponde e accetta l'accesso."
    return _con_posta(saluta)


# ---------------------------------------------------------------- SendFox

SF = "https://api.sendfox.com"


def _sf(metodo, percorso, dati=None, **k):
    return _chiama("sendfox", metodo, SF + percorso, {"Authorization": "Bearer " + _serve("sendfox", "token", "il token")}, dati, **k)


def _sf_leggi_liste():
    liste, pagina = [], 1
    while pagina <= 10:
        j = _sf("GET", f"/lists?page={pagina}", timeout=12)
        dati = j.get("data") if isinstance(j, dict) else None
        if not isinstance(dati, list):
            raise Errore("SendFox ha dato una risposta in una forma inattesa: non trovo l'elenco delle liste.")
        nuove = [dict(id=x["id"], nome=str(x.get("name") or f"Lista {x['id']}"), iscritti=x.get("subscribed_contacts_count"))
                 for x in dati if isinstance(x, dict) and "id" in x and x["id"] not in {y["id"] for y in liste}]
        liste += nuove
        if not nuove or len(liste) >= int(j.get("total") or 0):
            break
        pagina += 1
    return liste


def sendfox_liste(aggiorna=False):
    return _cache("sendfox_liste", _sf_leggi_liste, 300, aggiorna)


def _scelte_liste():
    """Per il catalogo delle automazioni: non deve mai far aspettare né sbagliare."""
    if not _val("sendfox", "token"):
        return []
    try:
        return [(str(x["id"]), x["nome"]) for x in sendfox_liste()]
    except Errore:
        CACHE["sendfox_liste"] = (time.time() - 240, [])  # non si riprova a ogni apertura: fra un minuto
        return []


def _nome_lista(lista):
    """Il nome della lista, se l'elenco è già in memoria (non fa chiamate)."""
    for x in (CACHE.get("sendfox_liste") or (0, []))[1]:
        if str(x["id"]) == str(lista):
            return f"«{x['nome']}»"
    return str(lista)


def _sf_persona(c, lista):
    return dict(email=c["email"].strip().lower(), first_name=(c["nome"] or "")[:60], last_name=(c["cognome"] or "")[:60], lists=[int(lista)])


def _sf_aggiungi(contatto_id, c, lista, chi):
    cosa = f"{c['email']} nella lista {_nome_lista(lista)}"
    try:
        j = _sf("POST", "/contacts", _sf_persona(c, lista), timeout=15)
        stato = j.get("subscription_status") if isinstance(j, dict) else None
        _nota("sendfox", cosa, True, "disiscritto su SendFox: resta disiscritto" if stato in ("unsubscribed", "bounced") else
              ("nuovo contatto" if j.get("created") else "già presente, aggiornato"), contatto_id, chi)
    except Errore as e:
        _nota("sendfox", cosa, False, str(e), contatto_id, chi)


@azione("sendfox_lista", "Aggiungi il contatto a una lista SendFox", [
    dict(nome="lista", etichetta="Lista di SendFox", tipo="scelta", scelte=_scelte_liste)])
def _az_sendfox(contatto_id, p, _dati):
    lista = str(p.get("lista") or "")
    if not lista.isdigit():
        raise Errore("non fatto: scegli la lista nell'automazione")
    c = una("select nome, cognome, email from contatti where id=?", (contatto_id,))
    if not c or not EMAIL.fullmatch((c["email"] or "").strip()):
        raise Errore("non fatto: il contatto non ha una mail")
    if not _val("sendfox", "token"):
        raise Errore("non fatto: SendFox non è ancora collegato (vedi «Integrazioni»)")
    _in_fondo(_sf_aggiungi, contatto_id, c, lista, _chi())
    return "in invio a SendFox"


def _prova_sendfox():
    j = _sf("GET", "/me", timeout=12)
    if not isinstance(j, dict) or "email" not in j:
        raise Errore("SendFox ha risposto, ma non nella forma attesa: non riesco a leggere l'account.")
    limite = f" su {j['contact_limit']}" if j.get("contact_limit") else ""
    return f"Collegato all'account {j['email']}: {j.get('contacts_count', '?')} contatti{limite}."


def _da_sincronizzare(chi, etichetta):
    if chi == "etichetta":
        tutti = righe("select c.id, c.nome, c.cognome, c.email from contatti c join contatti_etichette ce on ce.contatto_id=c.id "
                      "join etichette e on e.id=ce.etichetta_id where e.nome=? order by c.id", (etichetta,))
    else:
        tutti = righe("select id, nome, cognome, email from contatti where stato='iscritto' order by id")
    visti, buoni = set(), []
    for c in tutti:
        m = (c["email"] or "").strip().lower()
        if EMAIL.fullmatch(m) and m not in visti:
            visti.add(m)
            buoni.append(c)
    return buoni, len(tutti) - len(buoni)


def _sincronizza(lavoro, persone, lista, chi):
    """Manda i contatti a SendFox: a blocchi di 1000 (POST /contacts/batch); se il piano non lo consente (402),
    uno alla volta restando sotto le 60 richieste al minuto."""
    d, nome_lista = db(), _nome_lista(lista)

    def avanza(fatti, stato="in corso", esito=None):
        d.execute("update integrazioni_lavori set fatti=?, stato=?, esito=?, finito=? where id=?",
                  (fatti, stato, esito, ora() if stato != "in corso" else None, lavoro))
        d.commit()
    fatti, nuovi, aggiornati, falliti = 0, 0, 0, 0
    try:
        a_blocchi = True
        for i in range(0, len(persone), 1000):
            blocco = persone[i:i + 1000]
            if a_blocchi:
                r = _sf("POST", "/contacts/batch", {"contacts": [_sf_persona(c, lista) for c in blocco]}, timeout=30, accetta=(402,))
                if isinstance(r, tuple):
                    a_blocchi = False
                else:
                    nuovi, aggiornati = nuovi + int(r.get("created") or 0), aggiornati + int(r.get("updated") or 0)
                    fatti += len(blocco)
                    avanza(fatti)
                    if i + 1000 < len(persone):
                        _pausa(1.1)
            if not a_blocchi:
                for c in blocco:
                    for tentativo in range(3):
                        r = _sf("POST", "/contacts", _sf_persona(c, lista), timeout=15, accetta=(429, 400, 422))
                        if isinstance(r, tuple) and r[0] == 429:
                            attesa = r[1].get("retry-after", "")
                            _pausa(min(int(attesa) if attesa.isdigit() else 30, 60) + 1)
                            continue
                        break
                    if isinstance(r, tuple):
                        falliti += 1
                    elif r.get("created"):
                        nuovi += 1
                    else:
                        aggiornati += 1
                    fatti += 1
                    if fatti % 10 == 0:
                        avanza(fatti)
                    _pausa(1.1)
        esito = f"{nuovi} nuovi, {aggiornati} già presenti" + (f", {falliti} rifiutati da SendFox" if falliti else "")
        avanza(fatti, "finito", esito)
        _nota("sendfox", f"sincronizzazione di {len(persone)} contatti nella lista {nome_lista}", True, esito, None, chi)
    except Errore as e:
        avanza(fatti, "errore", str(e))
        _nota("sendfox", f"sincronizzazione nella lista {nome_lista}", False, f"fermata dopo {fatti} contatti: {e}", None, chi)
    CACHE.pop("sendfox_liste", None)


# ---- SendFox per le campagne (usate da moduli/campagne.py). Nomi dei campi e codici presi dalla specifica OpenAPI 1.6.0.
# Qui gli stati HTTP contano uno per uno (402 = piano, 403 = account, 429 = aspetta), e conta sapere se una richiesta
# «non riuscita» potrebbe essere arrivata lo stesso: per questo non passano da _chiama() ma da sf_chiama().

class ErroreSF(Errore):
    """Un guaio con SendFox. stato: codice HTTP (0 = non collegato o non raggiunto); attesa: secondi da aspettare (429);
    incerto: True se la richiesta potrebbe essere stata eseguita lo stesso (rete caduta, tempo scaduto, errore 5xx)."""

    def __init__(self, frase, stato=0, attesa=0, incerto=False):
        super().__init__(frase)
        self.stato, self.attesa, self.incerto = stato, attesa, incerto


def sendfox_pronto():
    """True se il token di SendFox è impostato (non dice niente sul token)."""
    return bool(_val("sendfox", "token"))


def sf_fra(secondi):
    """«fra 40 secondi», «fra 12 minuti», «fra circa 3 ore»."""
    s = max(1, int(secondi or 0))
    if s < 90:
        return f"fra {s} secondi"
    if s < 5400:
        return f"fra {round(s / 60)} minuti"
    return f"fra circa {round(s / 3600)} ore"


def _sf_detto(risposta):
    """La frase di SendFox e i primi errori dei campi (forma di Laravel: message + errors), ripuliti."""
    try:
        j = json.loads(risposta.decode("utf-8", "replace"))
    except ValueError:
        return "", ""
    if not isinstance(j, dict):
        return "", ""
    pezzi = [j.get("message") if isinstance(j.get("message"), str) else j.get("error") if isinstance(j.get("error"), str) else ""]
    if isinstance(j.get("errors"), dict):
        for campo, v in list(j["errors"].items())[:3]:
            v = v[0] if isinstance(v, list) and v else v
            if isinstance(v, str) and v not in pezzi:
                pezzi.append(f"{campo}: {v}")
    return _pulisci(" — ".join(p for p in pezzi if p), 260), str(j.get("code") or "")


def sf_chiama(metodo, percorso, dati=None, timeout=20, aspetta=6):
    """Chiama l'API di SendFox e restituisce il JSON. Ogni guaio diventa un ErroreSF con una frase da mostrare.
    Se SendFox risponde 429 e chiede di aspettare al massimo `aspetta` secondi, aspetta e riprova una volta sola."""
    token = _val("sendfox", "token")
    if not token:
        raise ErroreSF("SendFox non è ancora collegato: manca il token. Lo imposta un amministratore in «Integrazioni», nella scheda «SendFox».")
    h = {"Accept": "application/json", "User-Agent": "SedeDigitale/1.0", "Authorization": "Bearer " + token}
    corpo = None
    if dati is not None:
        corpo, h["Content-Type"] = json.dumps(dati).encode(), "application/json"
    for giro in (0, 1):
        try:
            stato, hh, risposta = _http(metodo, SF + percorso, h, corpo, timeout)
        except Rete as e:
            if str(e) == "tempo scaduto":
                raise ErroreSF(f"SendFox non ha risposto in tempo (ho aspettato {min(timeout, 30)} secondi).", incerto=True)
            raise ErroreSF("Non riesco a raggiungere SendFox: controlla la connessione del server.", incerto=True)
        if stato != 429:
            break
        tra = str(hh.get("retry-after", "")).strip()
        tra = int(tra) if tra.isdigit() else 60
        if giro == 0 and tra <= aspetta:
            _pausa(tra + 0.5)
            continue
        raise ErroreSF(f"SendFox chiede di aspettare: ha ricevuto troppe richieste (il limite è 60 al minuto, e le prove d'invio ne hanno "
                       f"uno al giorno). Riprova {sf_fra(tra)}.", 429, tra)
    if stato >= 500:
        raise ErroreSF(f"SendFox ha un problema in questo momento (errore {stato}). Non dipende da noi.", stato, incerto=True)
    if stato >= 400:
        detto, codice = _sf_detto(risposta)
        coda = f" SendFox dice: «{detto}»" if detto else ""
        if stato == 401:
            frase = "SendFox non accetta il token: controlla di averlo copiato tutto e che non sia stato revocato (lo si cambia in «Integrazioni»)."
        elif stato == 402:
            frase = ("Il piano di SendFox non consente questa operazione: con il piano gratuito l'API non può creare né mandare campagne "
                     "(servono i piani Lifetime o Pro), oppure è stato raggiunto il tetto dei contatti.")
        elif stato == 403 and codice == "account_restricted":
            frase = "SendFox ha messo dei limiti a questo account: finché restano, l'API non funziona. Lo stato si vede su sendfox.com/account/status."
        elif stato == 403:
            frase = ("SendFox non permette questa operazione a questo account (errore 403): succede se l'account non può ancora mandare "
                     "o programmare campagne, o se la risorsa non è sua.")
        elif stato == 404:
            frase = "SendFox non trova quello che ho chiesto: forse è stato cancellato dal loro sito."
        elif stato == 409:
            frase = "SendFox dice che questa campagna è già stata mandata o programmata."
        else:
            frase = f"SendFox ha rifiutato la richiesta (errore {stato}): c'è un dato che non accetta."
        raise ErroreSF(frase + coda, stato)
    try:
        j = json.loads(risposta.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        raise ErroreSF("SendFox ha dato una risposta che non riesco a leggere.", stato, incerto=True)
    if not isinstance(j, (dict, list)):
        raise ErroreSF("SendFox ha dato una risposta in una forma inattesa.", stato, incerto=True)
    return j


def _sf_pagine(percorso, massimo=10):
    """Legge un elenco a pagine ({data, current_page, total}) fino a `massimo` pagine."""
    tutti, pagina, sep = [], 1, "&" if "?" in percorso else "?"
    while pagina <= massimo:
        j = sf_chiama("GET", f"{percorso}{sep}page={pagina}", timeout=15)
        dati = j.get("data") if isinstance(j, dict) else j if isinstance(j, list) else None
        if not isinstance(dati, list):
            raise ErroreSF("SendFox ha dato una risposta in una forma inattesa: non trovo l'elenco.")
        visti = {x.get("id") for x in tutti}
        nuovi = [x for x in dati if isinstance(x, dict) and x.get("id") not in visti]
        tutti += nuovi
        if not nuovi or not isinstance(j, dict) or len(tutti) >= int(j.get("total") or 0):
            break
        pagina += 1
    return tutti


def sendfox_etichette(aggiorna=False):
    """Le etichette («contact tags») dell'account: [{id, nome, contatti}]."""
    return _cache("sendfox_etichette", lambda: [dict(id=x["id"], nome=str(x.get("name") or f"Etichetta {x['id']}"), contatti=x.get("contacts_count"))
                                                 for x in _sf_pagine("/contact-tags") if "id" in x], 300, aggiorna)


def sendfox_account():
    """Nome e mail dell'account (GET /me), tenuti in memoria qualche minuto."""
    def leggi():
        j = sf_chiama("GET", "/me", timeout=12)
        return dict(nome=str(j.get("name") or ""), email=str(j.get("email") or "")) if isinstance(j, dict) else dict(nome="", email="")
    return _cache("sendfox_account", leggi, 600)


def sendfox_lista(lista_id):
    """Una lista con i suoi conti: {id, nome, iscritti}."""
    j = sf_chiama("GET", f"/lists/{int(lista_id)}", timeout=12)
    return dict(id=j.get("id"), nome=str(j.get("name") or ""), iscritti=j.get("subscribed_contacts_count"))


def sendfox_crea_lista(nome):
    """Crea una lista e ne restituisce l'id."""
    j = sf_chiama("POST", "/lists", {"name": _pulisci(nome, 180)}, timeout=15)
    if not isinstance(j, dict) or not str(j.get("id") or "").isdigit():
        raise ErroreSF("SendFox ha creato la lista ma non mi ha detto il suo numero: controlla sul loro sito.", incerto=True)
    CACHE.pop("sendfox_liste", None)
    return int(j["id"])


def sendfox_copia_in_lista(persone, lista, chi):
    """Copia delle persone (dict con nome, cognome, email) in una lista: riusa la sincronizzazione di questa pagina.
    -> id del lavoro in integrazioni_lavori (gira in sottofondo; con SINCRONO è già finito al ritorno)."""
    lid = db().execute("insert into integrazioni_lavori(tipo, stato, totale, creato, chi) values('sendfox','in corso',?,?,?)",
                       (len(persone), ora(), chi)).lastrowid
    db().commit()
    _in_fondo(_sincronizza, lid, persone, int(lista), chi)
    return lid


def sendfox_lavoro(lid):
    return una("select * from integrazioni_lavori where id=?", (lid,)) if lid else None


def sendfox_lavoro_in_corso():
    mezzora_fa = (datetime.now() - timedelta(minutes=30)).isoformat(timespec="seconds")
    return una("select * from integrazioni_lavori where tipo='sendfox' and stato='in corso' and creato > ? order by id desc", (mezzora_fa,))


def sendfox_campagna_salva(sf_id, dati):
    """Crea (sf_id vuoto) o aggiorna la bozza di una campagna. dati: i campi della specifica (title, subject, html, lists…).
    -> la campagna come la restituisce SendFox."""
    j = sf_chiama("PATCH", f"/campaigns/{int(sf_id)}", dati, timeout=30) if sf_id else sf_chiama("POST", "/campaigns", dati, timeout=30)
    if not isinstance(j, dict) or not str(j.get("id") or "").isdigit():
        raise ErroreSF("SendFox ha risposto senza il numero della campagna: non so se la bozza è stata salvata.", incerto=True)
    return j


def sendfox_campagna(sf_id):
    return sf_chiama("GET", f"/campaigns/{int(sf_id)}", timeout=15)


def sendfox_prova(sf_id, indirizzi):
    """Manda la prova di una bozza ai soli indirizzi dati (al massimo 30). -> {sent, sent_to, notice}"""
    return sf_chiama("POST", f"/campaigns/{int(sf_id)}/send-test", {"emails": list(indirizzi)[:30]}, timeout=30, aspetta=0)


def sendfox_manda(sf_id):
    """Chiede a SendFox di mandare subito la campagna. Non riprova mai da sola: un 429 torna a chi chiama."""
    return sf_chiama("POST", f"/campaigns/{int(sf_id)}/send", timeout=30, aspetta=0)


def sendfox_numeri(sf_id, link=10):
    return sf_chiama("GET", f"/campaigns/{int(sf_id)}/stats?include_link_stats=true&link_limit={int(link)}", timeout=20)


def sendfox_coinvolti(sf_id, tipo, pagine=5):
    """I contatti di un gruppo di una campagna mandata: openers, clickers, non_openers, bounced, unsubscribed."""
    return _sf_pagine(f"/campaigns/{int(sf_id)}/engagement?type={urllib.parse.quote(tipo)}&per_page=1000", pagine)


def sendfox_disiscrivi(email):
    """Disiscrive un indirizzo da tutto l'account SendFox. -> True se SendFox l'ha fatto, False se non conosce l'indirizzo."""
    try:
        sf_chiama("PATCH", "/unsubscribe", {"email": email}, timeout=15)
        return True
    except ErroreSF as e:
        if e.stato in (400, 404, 422):
            return False
        raise


def sendfox_elimina_lista(lista_id):
    """Butta una lista (su SendFox resta recuperabile). Non solleva: è una pulizia."""
    try:
        sf_chiama("DELETE", f"/lists/{int(lista_id)}", timeout=15)
        CACHE.pop("sendfox_liste", None)
        return True
    except Errore:
        return False


# ---------------------------------------------------------------- ElevenLabs

EL = "https://api.elevenlabs.io"


def _el(metodo, percorso, dati=None, **k):
    return _chiama("elevenlabs", metodo, EL + percorso, {"xi-api-key": _serve("elevenlabs", "chiave", "la chiave API")}, dati, **k)


def _el_leggi_voci():
    voci, gettone = [], ""
    for _ in range(5):
        j = _el("GET", "/v2/voices?page_size=100&include_total_count=false" + (f"&next_page_token={urllib.parse.quote(gettone)}" if gettone else ""), timeout=15)
        if not isinstance(j, dict) or not isinstance(j.get("voices"), list):
            raise Errore("ElevenLabs ha dato una risposta in una forma inattesa: non trovo l'elenco delle voci.")
        for v in j["voices"]:
            if isinstance(v, dict) and v.get("voice_id"):
                et = v.get("labels") if isinstance(v.get("labels"), dict) else {}
                voci.append(dict(id=str(v["voice_id"]), nome=str(v.get("name") or v["voice_id"]), categoria=str(v.get("category") or ""),
                                 lingua=str(et.get("language") or ""), anteprima=v.get("preview_url") or ""))
        gettone = j.get("next_page_token") or ""
        if not j.get("has_more") or not gettone:
            break
    ordine = {"cloned": 0, "professional": 0, "generated": 1}
    return sorted(voci, key=lambda v: (ordine.get(v["categoria"], 2), v["nome"].lower()))


def _prova_elevenlabs():
    j = _el("GET", "/v2/voices?page_size=1", timeout=12)
    if not isinstance(j, dict) or "voices" not in j:
        raise Errore("ElevenLabs ha risposto, ma non nella forma attesa.")
    t = "La chiave funziona."
    try:  # il consumo si può leggere solo se la chiave ne ha il permesso: se no, pazienza
        a = _el("GET", "/v1/user/subscription", timeout=10)
        if isinstance(a, dict) and isinstance(a.get("character_limit"), int):
            t += f" Piano {a.get('tier', '?')}: usati {a.get('character_count', 0):,} crediti su {a['character_limit']:,}.".replace(",", ".")
    except Errore:
        t += " (Il consumo non si può leggere con questa chiave: manca il permesso, ma per generare la voce non serve.)"
    return t


def _contesto(f):
    """Per le funzioni che altri moduli chiamano: funzionano anche fuori da una richiesta."""
    def w(*a, **k):
        if has_app_context():
            return f(*a, **k)
        with app.app_context():
            return f(*a, **k)
    w.__name__, w.__doc__ = f.__name__, f.__doc__
    return w


def _genera_voce(testo_da_dire, nome_file=None):
    t = str(testo_da_dire or "").strip()
    if not t:
        raise Errore("Non c'è nessun testo da trasformare in voce.")
    if len(t) > 100000:
        raise Errore("Il testo è troppo lungo per una sola richiesta: dividilo in più parti.")
    voce_id = _serve("elevenlabs", "voce", "la voce da usare")
    modello = _val("elevenlabs", "modello") or MODELLO_VOCE
    audio = _el("POST", f"/v1/text-to-speech/{urllib.parse.quote(voce_id, safe='')}?output_format=mp3_44100_128",
                {"text": t, "model_id": modello}, timeout=30, grezzo=True)
    if len(audio) < 200 or audio[:1] in (b"{", b"["):
        raise Errore("ElevenLabs non ha restituito un audio valido. Riprova; se continua, controlla voce e modello.")
    os.makedirs(CARTELLA_VOCE, exist_ok=True)
    base = re.sub(r"[^a-z0-9_-]+", "-", str(nome_file or "").lower().rsplit(".mp3", 1)[0]).strip("-")[:60]
    nome = (base + "-" if base else "voce-") + secrets.token_hex(5) + ".mp3"
    percorso = os.path.join(CARTELLA_VOCE, nome)
    with open(percorso, "wb") as f:
        f.write(audio)
    db().execute("insert into integrazioni_voce(file, caratteri, modello, voce, quando, chi, inizio) values(?,?,?,?,?,?,?)",
                 (nome, len(t), modello, _val("elevenlabs", "voce_nome") or voce_id, ora(), _chi(), t[:80]))
    db().commit()
    registro("voce ElevenLabs generata", f"{len(t)} caratteri, modello {modello}, file {nome}", _chi())
    _nota("elevenlabs", f"voce di {len(t)} caratteri", True, nome)
    return percorso


ULTIMO_ERRORE = {"voce": "", "video": ""}


@_contesto
def voce(testo, nome_file=None):
    """Trasforma un testo in un mp3 con la voce e il modello scelti in «Integrazioni» (ElevenLabs).
    -> percorso del file, oppure None se non è riuscito (il motivo è in voce_errore()).
    Costa crediti ElevenLabs, circa uno a carattere: chi la chiama deve averlo fatto dire e confermare all'utente."""
    try:
        ULTIMO_ERRORE["voce"] = ""
        return _genera_voce(testo, nome_file)
    except Errore as e:
        ULTIMO_ERRORE["voce"] = str(e)
        try:
            _nota("elevenlabs", f"voce di {len(str(testo or ''))} caratteri", False, str(e))
        except Exception:
            pass
        return None


def voce_errore():
    return ULTIMO_ERRORE["voce"]


# ---------------------------------------------------------------- HeyGen
#
# Regola della sede: la voce dell'avatar è sempre un audio di ElevenLabs, mai la sintesi vocale di HeyGen.
# Per questo qui non esiste nessuna chiamata che mandi a HeyGen un testo da leggere (`script`): si carica
# l'mp3 (POST /v3/assets) e si crea il video con `audio_asset_id`.

HG = "https://api.heygen.com"


def _hg(metodo, percorso, dati=None, **k):
    h = {"x-api-key": _serve("heygen", "chiave", "la chiave API"), **k.pop("intestazioni", {})}
    return _chiama("heygen", metodo, HG + percorso, h, dati, **k)


def _prova_heygen():
    j = _hg("GET", "/v3/users/me", timeout=12)
    d = j.get("data") if isinstance(j, dict) else None
    if not isinstance(d, dict):
        raise Errore("HeyGen ha risposto, ma non nella forma attesa: non riesco a leggere l'account.")
    t = f"Collegato all'account {d.get('email') or d.get('username') or ''}".rstrip() + "."
    p, s, u = d.get("wallet"), d.get("subscription"), d.get("usage_based")
    if isinstance(p, dict) and p.get("remaining_balance") is not None:
        t += f" Saldo: {p['remaining_balance']} {'dollari' if p.get('currency') == 'usd' else 'crediti'}."
    elif isinstance(s, dict):
        c = (s.get("credits") or {}).get("premium_credits") or {}
        t += f" Piano {s.get('plan', '?')}" + (f", crediti rimasti: {c['remaining']}." if c.get("remaining") is not None else ".")
    elif isinstance(u, dict) and u.get("remaining_credits") is not None:
        t += f" Crediti rimasti: {u['remaining_credits']}."
    return t


def _hg_leggi_avatar(pubblici=False):
    looks, gettone = [], ""
    for _ in range(4):
        q = f"/v3/avatars/looks?limit=50&ownership={'public' if pubblici else 'private'}" + (f"&token={urllib.parse.quote(gettone)}" if gettone else "")
        j = _hg("GET", q, timeout=15)
        if not isinstance(j, dict) or not isinstance(j.get("data"), list):
            raise Errore("HeyGen ha dato una risposta in una forma inattesa: non trovo l'elenco degli avatar.")
        for a in j["data"]:
            if isinstance(a, dict) and a.get("id") and a.get("status") in (None, "completed"):
                looks.append(dict(id=str(a["id"]), nome=str(a.get("name") or a["id"]), tipo=str(a.get("avatar_type") or ""),
                                  anteprima=a.get("preview_image_url") or ""))
        gettone = j.get("next_token") or ""
        if not j.get("has_more") or not gettone:
            break
    return looks


def _multipart(nome_file, contenuto, tipo):
    confine = "----sede" + secrets.token_hex(12)
    corpo = (f"--{confine}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{nome_file}\"\r\nContent-Type: {tipo}\r\n\r\n").encode() \
        + contenuto + f"\r\n--{confine}--\r\n".encode()
    return corpo, "multipart/form-data; boundary=" + confine


TIPI_AUDIO = {".mp3": "audio/mpeg", ".wav": "audio/wav", ".m4a": "audio/mp4"}


def _crea_video(sorgente, titolo):
    avatar = _serve("heygen", "avatar", "l'avatar predefinito")
    _serve("heygen", "chiave", "la chiave API")
    titolo = " ".join(str(titolo or "").split())[:120] or "Video dalla Sede digitale"
    if isinstance(sorgente, str) and os.path.isfile(sorgente):
        percorso = sorgente
    else:  # è un testo: prima diventa audio con ElevenLabs, mai con la voce di HeyGen
        percorso = _genera_voce(sorgente, "per-video")
    est = os.path.splitext(percorso)[1].lower()
    if est not in TIPI_AUDIO:
        raise Errore("L'audio per l'avatar deve essere un file mp3, wav o m4a.")
    if os.path.getsize(percorso) > 50 * 1024 * 1024:
        raise Errore("L'audio supera i 50 MB che HeyGen accetta: accorcialo o dividilo.")
    with open(percorso, "rb") as f:
        corpo, tipo = _multipart("voce" + est, f.read(), TIPI_AUDIO[est])
    idem = secrets.token_hex(16)
    j = _hg("POST", "/v3/assets", corpo=corpo, timeout=30, intestazioni={"Content-Type": tipo, "Idempotency-Key": "a" + idem})
    asset = (j.get("data") or {}).get("asset_id") if isinstance(j, dict) and isinstance(j.get("data"), dict) else None
    if not asset:
        raise Errore("HeyGen ha ricevuto l'audio ma non ha restituito il suo identificativo: il video non è stato creato.")
    j = _hg("POST", "/v3/videos", {"type": "avatar", "avatar_id": avatar, "audio_asset_id": asset, "title": titolo},
            timeout=30, intestazioni={"Idempotency-Key": "v" + idem})
    d = j.get("data") if isinstance(j, dict) else None
    if not isinstance(d, dict) or not d.get("video_id"):
        raise Errore("HeyGen non ha restituito l'identificativo del video: controlla dal loro pannello se è partito, prima di riprovare.")
    vid = str(d["video_id"])
    db().execute("insert or ignore into integrazioni_video(video_id, titolo, audio, stato, creato, chi) values(?,?,?,?,?,?)",
                 (vid, titolo, os.path.basename(percorso), "in lavorazione", ora(), _chi()))
    db().commit()
    registro("video HeyGen avviato", f"«{titolo}», avatar {_val('heygen', 'avatar_nome') or avatar}, audio {os.path.basename(percorso)}", _chi())
    _nota("heygen", f"video «{titolo}» avviato", True, vid)
    return vid


@_contesto
def video_avatar(sorgente, titolo):
    """Avvia un video con l'avatar predefinito. sorgente: percorso di un audio (mp3/wav/m4a) oppure un testo,
    che viene prima trasformato in audio con ElevenLabs (voce()). -> id del video su HeyGen, o None (motivo in video_errore()).
    Consuma crediti HeyGen in proporzione alla durata (e crediti ElevenLabs se parte da un testo): va chiamata solo dopo un sì esplicito."""
    try:
        ULTIMO_ERRORE["video"] = ""
        return _crea_video(sorgente, titolo)
    except Errore as e:
        ULTIMO_ERRORE["video"] = str(e)
        try:
            _nota("heygen", "video non avviato", False, str(e))
        except Exception:
            pass
        return None


def video_errore():
    return ULTIMO_ERRORE["video"]


STATI_VIDEO = {"pending": "in coda", "waiting": "in coda", "processing": "in lavorazione", "completed": "pronto", "failed": "non riuscito"}


@_contesto
def stato_video(job):
    """-> dict(stato, url, pagina, durata, errore). stato: in coda, in lavorazione, pronto, non riuscito, sconosciuto."""
    try:
        j = _hg("GET", "/v3/videos/" + urllib.parse.quote(str(job), safe=""), timeout=15)
    except Errore as e:
        return dict(stato="sconosciuto", url="", pagina="", durata=None, errore=str(e))
    d = j.get("data") if isinstance(j, dict) and isinstance(j.get("data"), dict) else {}
    r = dict(stato=STATI_VIDEO.get(d.get("status"), "sconosciuto"), url=d.get("video_url") or "", pagina=d.get("video_page_url") or "",
             durata=d.get("duration"), errore=_pulisci(d.get("failure_message") or d.get("failure_code") or "", 200))
    if not d:
        r["errore"] = "HeyGen ha dato una risposta in una forma inattesa."
    db().execute("update integrazioni_video set stato=?, url=?, pagina=?, errore=? where video_id=?",
                 (r["stato"], r["url"], r["pagina"], r["errore"], str(job)))
    db().commit()
    return r


# ---------------------------------------------------------------- Higgsfield
#
# L'API pubblica esiste (docs.higgsfield.ai), con un saldo prepagato suo. La documentazione non indica una chiamata
# gratuita fatta apposta per verificare le credenziali: la prova chiede lo stato di una richiesta che non esiste.

HF = "https://api.higgsfield.ai"


def _prova_higgsfield():
    intest = {"Authorization": f"Key {_serve('higgsfield', 'id', 'l’ID della chiave')}:{_serve('higgsfield', 'segreto', 'il segreto della chiave')}"}
    r = _chiama("higgsfield", "GET", HF + "/requests/00000000-0000-4000-8000-000000000000/status", intest, timeout=12, accetta=(200, 404))
    if r[0] == 404:
        return "Higgsfield ha accettato le credenziali (alla domanda di prova ha risposto, com'è giusto, che quella richiesta non esiste)."
    return "Higgsfield ha accettato le credenziali."


PROVE = {"posta": _prova_posta, "sendfox": _prova_sendfox, "elevenlabs": _prova_elevenlabs, "heygen": _prova_heygen, "higgsfield": _prova_higgsfield}


# ---------------------------------------------------------------- rotte

def _tutto():
    esiti = righe("select e.quando, e.servizio, e.cosa, e.ok, e.dettaglio, e.chi from integrazioni_esiti e order by e.id desc limit 30")
    return dict(servizi=[_stato(s) for s in SERVIZI], admin=g.utente["ruolo"] == "admin", esiti=esiti,
                voci_prova=righe("select file, caratteri, modello, voce, quando, inizio from integrazioni_voce order by id desc limit 6"),
                video=righe("select video_id, titolo, stato, url, pagina, errore, creato from integrazioni_video order by id desc limit 6"),
                modello_predefinito=MODELLO_VOCE, prova_voce_max=PROVA_VOCE_MAX,
                etichette=[x["nome"] for x in righe("select nome from etichette order by nome")])


@bp.route("/api/integrazioni")
@solo_team
def api_integrazioni():
    return jsonify(_tutto())


@bp.route("/api/integrazioni/<servizio>/impostazioni", methods=["POST"])
@solo_admin
def api_imposta(servizio):
    if servizio not in SERVIZI:
        return errore("Servizio sconosciuto.", 404)
    j = request.get_json(silent=True) or {}
    campi = {c["nome"]: c for c in SERVIZI[servizio]["campi"]}
    togli = [n for n in (j.get("togli") or []) if n in campi] if isinstance(j.get("togli"), list) else []
    nuovi = {}
    for n, c in campi.items():
        if n in togli or n not in j or not isinstance(j[n], (str, int)):
            continue
        v = str(j[n]).strip()[:400] if c.get("segreto") else testo(j, n, 200)
        if c.get("segreto") and not v:
            continue  # campo lasciato vuoto: la chiave resta quella che c'è
        if c.get("scelte") and v not in [s[0] for s in c["scelte"]]:
            return errore(f"«{c['etichetta']}»: scegli uno dei valori dell'elenco.")
        if n == "porta" and v and not (v.isdigit() and 0 < int(v) < 65536):
            return errore("La porta è un numero, di solito 587 o 465.")
        if n == "mittente" and v and not EMAIL.fullmatch(v):
            return errore("Il mittente deve essere un indirizzo mail, per esempio sede@esempio.it.")
        if n == "host" and v and not re.fullmatch(r"[A-Za-z0-9.-]+", v):
            return errore("Il server SMTP va scritto senza «https://» e senza spazi, per esempio smtp.esempio.it.")
        if c.get("segreto") and (len(v) < 6 or re.search(r"\s", v)) and servizio != "posta":
            return errore("La chiave sembra incompleta: copiala di nuovo, tutta e senza spazi.")
        nuovi[n] = v
    for n in togli:
        metti_imp(_chiave(servizio, n), "")
    for n, v in nuovi.items():
        metti_imp(_chiave(servizio, n), v)
    if nuovi or togli:
        metti_imp(_chiave(servizio, "prova"), "")  # cambiate le impostazioni, la vecchia prova non vale più
        for k in [k for k in CACHE if k.startswith(servizio)]:
            CACHE.pop(k, None)
        registro("integrazione: impostazioni", f"{SERVIZI[servizio]['nome']}: " + ", ".join(
            [n for n in nuovi if not campi[n].get("nascosto")] + [f"tolto {n}" for n in togli]))  # solo i nomi dei campi, mai i valori
    return jsonify(_tutto())


@bp.route("/api/integrazioni/<servizio>/prova", methods=["POST"])
@solo_team
def api_prova(servizio):
    """Una chiamata di sola lettura che non consuma niente; il risultato è quello vero."""
    if servizio not in PROVE:
        return errore("Servizio sconosciuto.", 404)
    try:
        esito = dict(ok=True, testo=PROVE[servizio]())
    except Errore as e:
        esito = dict(ok=False, testo=str(e))
    esito["quando"] = ora()
    esito["testo"] = _pulisci(esito["testo"], 400)
    metti_imp(_chiave(servizio, "prova"), json.dumps(esito, ensure_ascii=False))
    return jsonify(prova=esito, **_tutto())


@bp.route("/api/integrazioni/posta/mail", methods=["POST"])
@solo_team
def api_mail_prova():
    a = testo(request.get_json(silent=True) or {}, "a", 120) or g.utente["email"]
    try:
        manda_posta(a, f"Prova dalla {imp('nome_app')}", f"Questa è una mail di prova mandata dalla piattaforma «{imp('nome_app')}» di {imp('nome_sede')}.\n"
                    "Se la leggi, la posta è collegata bene.\n")
    except Errore as e:
        _nota("posta", f"mail di prova a {a}", False, str(e))
        return errore(str(e))
    _nota("posta", f"mail di prova a {a}", True)
    return jsonify(ok=True, testo=f"Mail di prova consegnata al server per {a}: controlla la casella (anche lo spam).", **_tutto())


@bp.route("/api/integrazioni/sendfox/liste")
@solo_team
def api_sf_liste():
    try:
        return jsonify(liste=sendfox_liste(request.args.get("aggiorna") == "1"))
    except Errore as e:
        return errore(str(e), 502)


@bp.route("/api/integrazioni/sendfox/sincronizza", methods=["POST"])
@solo_team
def api_sf_sincronizza():
    """Senza `conferma` conta soltanto. Con `conferma` parte davvero, in sottofondo."""
    j = request.get_json(silent=True) or {}
    chi, etichetta, lista = ("etichetta" if j.get("chi") == "etichetta" else "iscritti"), testo(j, "etichetta", 40), str(j.get("lista") or "")
    if chi == "etichetta" and not una("select 1 from etichette where nome=?", (etichetta,)):
        return errore("Scegli un'etichetta che esiste.")
    try:
        liste = sendfox_liste()
    except Errore as e:
        return errore(str(e), 502)
    scelta = next((x for x in liste if str(x["id"]) == lista), None)
    if not scelta:
        return errore("Scegli la lista di SendFox in cui mandare i contatti.")
    persone, scartati = _da_sincronizzare(chi, etichetta)
    quali = f"con l'etichetta «{etichetta}»" if chi == "etichetta" else "con stato «iscritto»"
    if not j.get("conferma"):
        return jsonify(conta=len(persone), scartati=scartati, lista=scelta["nome"], quali=quali,
                       richieste=(len(persone) + 999) // 1000 if persone else 0)
    if not persone:
        return errore(f"Non c'è nessun contatto {quali} con una mail valida: niente da mandare.")
    mezzora_fa = (datetime.now() - timedelta(minutes=30)).isoformat(timespec="seconds")
    if una("select 1 from integrazioni_lavori where tipo='sendfox' and stato='in corso' and creato > ?", (mezzora_fa,)):
        return errore("C'è già una sincronizzazione in corso: aspetta che finisca.")
    lid = db().execute("insert into integrazioni_lavori(tipo, stato, totale, creato, chi) values('sendfox','in corso',?,?,?)",
                       (len(persone), ora(), g.utente["nome"])).lastrowid
    db().commit()
    registro("SendFox: sincronizzazione avviata", f"{len(persone)} contatti {quali} nella lista «{scelta['nome']}»")
    _in_fondo(_sincronizza, lid, persone, scelta["id"], g.utente["nome"])
    return jsonify(lavoro=una("select * from integrazioni_lavori where id=?", (lid,)))


@bp.route("/api/integrazioni/lavori/<int:lid>")
@solo_team
def api_lavoro(lid):
    lavoro = una("select * from integrazioni_lavori where id=?", (lid,))
    return jsonify(lavoro=lavoro) if lavoro else errore("Lavoro non trovato.", 404)


@bp.route("/api/integrazioni/elevenlabs/voci")
@solo_team
def api_el_voci():
    try:
        return jsonify(voci=_cache("elevenlabs_voci", _el_leggi_voci, 300, request.args.get("aggiorna") == "1"))
    except Errore as e:
        return errore(str(e), 502)


@bp.route("/api/integrazioni/elevenlabs/voce", methods=["POST"])
@solo_team
def api_el_voce():
    """«Prova la voce»: genera solo con conferma esplicita, perché consuma crediti."""
    j = request.get_json(silent=True) or {}
    t = str(j.get("testo") or "").strip()
    if not t:
        return errore("Scrivi il testo da far dire alla voce.")
    if len(t) > PROVA_VOCE_MAX:
        return errore(f"Per la prova bastano {PROVA_VOCE_MAX} caratteri: questo testo ne ha {len(t)}.")
    if j.get("conferma") is not True:
        return errore(f"Serve la conferma: generare questo audio consuma circa {len(t)} crediti ElevenLabs.")
    try:
        percorso = _genera_voce(t, "prova")
    except Errore as e:
        _nota("elevenlabs", f"voce di {len(t)} caratteri", False, str(e))
        return errore(str(e), 502)
    return jsonify(file=os.path.basename(percorso), caratteri=len(t), **_tutto())


@bp.route("/api/integrazioni/voce/<nome>")
@solo_team
def api_voce_file(nome):
    if not re.fullmatch(r"[a-z0-9_-]+\.mp3", nome) or not una("select 1 from integrazioni_voce where file=?", (nome,)):
        return errore("Audio non trovato.", 404)
    percorso = os.path.join(CARTELLA_VOCE, nome)
    if not os.path.isfile(percorso):
        return errore("Audio non trovato.", 404)
    return send_file(percorso, mimetype="audio/mpeg", conditional=True)


@bp.route("/api/integrazioni/heygen/avatar")
@solo_team
def api_hg_avatar():
    pubblici = request.args.get("pubblici") == "1"
    try:
        return jsonify(avatar=_cache("heygen_avatar_" + ("pubblici" if pubblici else "miei"), lambda: _hg_leggi_avatar(pubblici), 300,
                                     request.args.get("aggiorna") == "1"))
    except Errore as e:
        return errore(str(e), 502)


@bp.route("/api/integrazioni/heygen/video", methods=["POST"])
@solo_team
def api_hg_video():
    """«Crea un video di prova»: parte da un audio già generato con ElevenLabs, mai da un testo letto da HeyGen."""
    j = request.get_json(silent=True) or {}
    audio = una("select file from integrazioni_voce where file=?", (str(j.get("audio") or ""),))
    if not audio or not os.path.isfile(os.path.join(CARTELLA_VOCE, audio["file"])):
        return errore("Scegli l'audio da far dire all'avatar: generane uno con «Prova la voce» qui sopra, nella scheda di ElevenLabs.")
    if j.get("conferma") is not True:
        return errore("Serve la conferma: creare un video consuma crediti HeyGen, in proporzione alla durata dell'audio.")
    try:
        vid = _crea_video(os.path.join(CARTELLA_VOCE, audio["file"]), testo(j, "titolo", 120) or "Video di prova")
    except Errore as e:
        _nota("heygen", "video non avviato", False, str(e))
        return errore(str(e), 502)
    return jsonify(video_id=vid, **_tutto())


@bp.route("/api/integrazioni/heygen/video/<job>")
@solo_team
def api_hg_stato(job):
    if not una("select 1 from integrazioni_video where video_id=?", (job,)):
        return errore("Video non trovato.", 404)
    return jsonify(stato=stato_video(job), **_tutto())
