"""Automazioni: flussi di lavoro a nodi («quando succede questo, fai quello», con rami, attese e prove).

Che cosa c'è qui dentro:
- i FLUSSI: un grafo di nodi (inneschi, azioni, condizioni, attese, richieste HTTP…) disegnato nell'editor;
- il MOTORE: ogni esecuzione è scritta nel database passo per passo e riprende da dove era dopo un riavvio.
  Le attese non tengono fermo nessun thread: uno schedulatore leggero passa ogni ~30 secondi e prende ciò che è scaduto;
- le automazioni semplici di prima (tabella `automazioni` del nucleo): diventano flussi equivalenti e restano
  visibili alle vecchie rotte /api/automazioni, che continuano a rispondere come prima;
- webhook in entrata (/gancio/<token>), cassaforte delle credenziali, modelli pronti, cronologia e numeri.

Inneschi e azioni dei moduli non sono scritti qui: si leggono da nucleo.INNESCHI e nucleo.AZIONI.
Sicurezza: nessun eval, nessun motore di template; le richieste HTTP in uscita passano da controlla_url() (niente
indirizzi interni); le credenziali non escono mai dalle API né finiscono nella cronologia.
"""
import calendar
import hashlib
import hmac
import http.client
import ipaddress
import json
import os
import random
import re
import secrets
import socket
import ssl
import threading
import time
from datetime import date, datetime, timedelta
from urllib.parse import urljoin, urlsplit
from zoneinfo import ZoneInfo

from flask import Blueprint, Response, g, jsonify, request

import nucleo
from nucleo import app, db, errore, registro, righe, riquadro, schema, solo_admin, solo_team, testo, una

bp = Blueprint("automazioni", __name__)

schema("""
create table if not exists automazioni_log(id integer primary key, automazione_id int, nome text not null, quando text not null,
  modo text not null, contatto_id int, contatto text, chi text, esiti text not null, conteggio int not null default 0,
  saltate int not null default 0);
create index if not exists automazioni_log_aut on automazioni_log(automazione_id, id);
create table if not exists automazioni_flussi(id integer primary key, nome text not null, stato text not null default 'bozza',
  cartella text not null default '', note text not null default '', grafo text not null, impostazioni text not null default '{}',
  versione int not null default 1, origine_id int, impronta text, semplice int not null default 0,
  creato text not null, aggiornato text not null, creato_da text, aggiornato_da text);
create unique index if not exists automazioni_flussi_origine on automazioni_flussi(origine_id);
create table if not exists automazioni_versioni(id integer primary key, flusso_id int not null, n int not null, nome text not null,
  grafo text not null, impostazioni text not null default '{}', quando text not null, chi text, nota text not null default '');
create index if not exists automazioni_versioni_f on automazioni_versioni(flusso_id, n);
create table if not exists automazioni_inneschi(flusso_id int not null, nodo int not null, genere text not null,
  chiave text not null default '', prossimo real, primary key(flusso_id, nodo));
create index if not exists automazioni_inneschi_g on automazioni_inneschi(genere, chiave);
create table if not exists automazioni_esecuzioni(id integer primary key, flusso_id int not null, versione int not null default 1,
  contatto_id int, modo text not null, innesco int, stato text not null, nodo int, scadenza real, attende text,
  contesto text not null default '{}', profondita int not null default 0, genitore_id int, secco int not null default 0,
  presa text, presa_il real, passo_id int, creata text not null, creata_ts real not null, aggiornata text not null,
  finita text, errore text, chi text, contata int not null default 0);
create index if not exists automazioni_esecuzioni_s on automazioni_esecuzioni(stato, scadenza);
create index if not exists automazioni_esecuzioni_f on automazioni_esecuzioni(flusso_id, id);
create index if not exists automazioni_esecuzioni_c on automazioni_esecuzioni(contatto_id, stato);
create table if not exists automazioni_passi(id integer primary key, esecuzione_id int not null, flusso_id int not null, nodo int not null,
  tipo text not null, nome text not null default '', n int not null, tentativo int not null default 1, stato text not null,
  uscita text, ingresso text, risultato text, errore text, inizio text not null, fine text, ms int);
create index if not exists automazioni_passi_e on automazioni_passi(esecuzione_id, id);
create table if not exists automazioni_conti(flusso_id int not null, nodo int not null, chiave text not null, n int not null default 0,
  primary key(flusso_id, nodo, chiave));
create table if not exists automazioni_fatte(flusso_id int not null, nodo int not null, chiave text not null, quando text not null,
  primary key(flusso_id, nodo, chiave));
create table if not exists automazioni_ganci(id integer primary key, flusso_id int not null, nodo int not null, token text unique not null,
  attivo int not null default 1, segreto text not null default '', intestazione text not null default 'X-Firma',
  limite int not null default 60, ultimo_corpo text, ultimo_quando text, ricevute int not null default 0,
  rifiutate int not null default 0, creato text not null, unique(flusso_id, nodo));
create table if not exists automazioni_segreti(nome text primary key, valore text not null, creato text not null, aggiornato text not null, da text);
""")

MAX_AZIONI = 10            # automazioni semplici (vecchie rotte)
MAX_NODI = 200
MAX_PASSI = 200            # passi per esecuzione, se il flusso non dice altro
MAX_PROFONDITA = 5         # flussi che chiamano flussi
MAX_VERSIONI = 50
MAX_CONTESTO = 200_000     # caratteri del contesto salvato di un'esecuzione
MAX_RISPOSTA = 1024 * 1024  # byte letti da una risposta HTTP
MAX_GANCIO = 256 * 1024    # byte accettati da un webhook in entrata
MAX_AVVII = 2000           # contatti in un avvio a mano o a orario
ROMA = ZoneInfo("Europe/Rome")
OROLOGIO = [time.time]     # le prove ci mettono un orologio finto: tutto il motore legge l'ora da qui
BOOT = [secrets.token_hex(6)]   # cambia a ogni avvio del processo: serve a riconoscere le esecuzioni rimaste a metà
SCHEDULATORE = {"acceso": os.environ.get("SEDE_SENZA_SCHEDULATORE") != "1", "partito": False, "recuperato": None, "pulizia": 0.0}
SVEGLIA = threading.Event()
_L = threading.Lock()
MASCHERA = "•••"


class Errato(ValueError):
    """Un dato arrivato dal browser (o da un file importato) che non va bene: il messaggio è per la persona."""


class Fallito(Exception):
    """Un passo che non è riuscito: il messaggio finisce nella cronologia."""


# ---------------------------------------------------------------- ore e date (fuso di Roma, orologio sostituibile)

def adesso():
    return float(OROLOGIO[0]())


def _dt(ts=None):
    return datetime.fromtimestamp(adesso() if ts is None else ts, ROMA)


def _ora(ts=None):
    """Data e ora di Roma, in chiaro, per le righe che si leggono."""
    return _dt(ts).replace(tzinfo=None).isoformat(timespec="seconds")


def locale_a_ts(giorno, ore, minuti):
    """Un'ora di muro a Roma -> istante. Un'ora che non esiste (notte del cambio all'ora legale) scivola avanti
    di un'ora; un'ora che capita due volte (ritorno all'ora solare) vale la prima volta."""
    return datetime(giorno.year, giorno.month, giorno.day, ore, minuti, tzinfo=ROMA).timestamp()


def _hm(t, pred=(9, 0)):
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", str(t or "").strip())
    if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59:
        return pred
    return int(m.group(1)), int(m.group(2))


def prossimo_orario(par, dopo):
    """Il prossimo scatto di un innesco a orario dopo l'istante `dopo`. par: ogni=giorno|settimana|mese, ora='HH:MM',
    giorni=[0..6] (0 = lunedì), giorno_mese=1..31 (se il mese è più corto vale l'ultimo giorno)."""
    h, m = _hm(par.get("ora"))
    g0 = _dt(dopo).date()
    for k in range(0, 400):
        d = g0 + timedelta(days=k)
        ogni = par.get("ogni") or "giorno"
        if ogni == "settimana" and d.weekday() not in [int(x) for x in par.get("giorni") or [0]]:
            continue
        if ogni == "mese" and d.day != min(int(par.get("giorno_mese") or 1), calendar.monthrange(d.year, d.month)[1]):
            continue
        ts = locale_a_ts(d, h, m)
        if ts > dopo:
            return ts
    return None


def prossima_fascia(par, da):
    """Il primo istante, da `da` in poi, che cade nei giorni e nella fascia oraria indicati (es. lun–ven 9–18)."""
    giorni = [int(x) for x in par.get("giorni") or range(7)]
    (h1, m1), (h2, m2) = _hm(par.get("dalle"), (9, 0)), _hm(par.get("alle"), (18, 0))
    g0 = _dt(da).date()
    for k in range(0, 15):
        d = g0 + timedelta(days=k)
        if d.weekday() not in giorni:
            continue
        inizio, fine = locale_a_ts(d, h1, m1), locale_a_ts(d, h2, m2)
        if fine <= inizio:
            fine = locale_a_ts(d + timedelta(days=1), 0, 0)
        if da < fine:
            return max(da, inizio)
    return da


SECONDI = {"minuti": 60, "ore": 3600, "giorni": 86400}


def _durata(quanto, unita):
    try:
        n = float(str(quanto).replace(",", "."))
    except (TypeError, ValueError):
        n = 0
    return max(0.0, min(n, 3660)) * SECONDI.get(unita, 60)


def _data_ora_ts(t):
    """'2026-12-24T09:00' oppure '2026-12-24' (ora di Roma) -> istante, o None."""
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{1,2}):(\d{2}))?(?::\d{2})?", str(t or "").strip())
    if not m:
        return None
    try:
        return locale_a_ts(date(int(m.group(1)), int(m.group(2)), int(m.group(3))), int(m.group(4) or 9), int(m.group(5) or 0))
    except ValueError:
        return None


# ---------------------------------------------------------------- piccoli attrezzi

def _json(t, vuoto):
    try:
        v = json.loads(t or "")
        return v if isinstance(v, type(vuoto)) else vuoto
    except (ValueError, TypeError):
        return vuoto


def _js(v):
    return json.dumps(v, ensure_ascii=False, default=str)


def _chi():
    return (g.get("utente") or {}).get("nome") or "sistema"


def _admin():
    return (g.get("utente") or {}).get("ruolo") == "admin"


def _corto(t, n=300):
    t = str(t if t is not None else "")
    return t if len(t) <= n else t[:n - 1] + "…"


def _tabella(nome):
    """True se la tabella esiste (un modulo può mancare: tutto ciò che lo usa diventa facoltativo)."""
    return bool(una("select 1 from sqlite_master where type='table' and name=?", (nome,)))


def _modulo(nome):
    try:
        return __import__("moduli." + nome, fromlist=["x"])
    except Exception:
        return None


def _fermo():
    return nucleo.imp("automazioni_ferme") == "1"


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


# ---------------------------------------------------------------- contatto e contesto di un'esecuzione

CAMPI_CONTATTO = {"nome": "Nome", "cognome": "Cognome", "nome_completo": "Nome e cognome", "email": "Mail", "telefono": "Telefono",
                  "matricola": "Matricola", "uo": "Unità operativa", "profilo": "Profilo", "stato": "Stato", "fonte": "Fonte",
                  "creato": "Data di creazione", "etichette": "Etichette"}


def _campi_personali():
    m = _modulo("campi")
    if not m or not _tabella("campi"):
        return []
    try:
        return m.definizioni()
    except Exception:
        return []


def dati_contatto(cid):
    """Tutto quello che una condizione può guardare di un contatto: dati di base, etichette, campi personalizzati."""
    c = cid and una("select * from contatti where id=?", (cid,))
    if not c:
        return {}
    out = {k: c.get(k) or "" for k in ("id", "nome", "cognome", "email", "telefono", "matricola", "uo", "profilo", "stato", "fonte", "creato")}
    out["nome_completo"] = f"{c['nome'] or ''} {c['cognome'] or ''}".strip()
    out["etichette"] = [r["nome"] for r in righe("select e.nome from contatti_etichette ce join etichette e on e.id=ce.etichetta_id "
                                                 "where ce.contatto_id=? order by e.nome", (cid,))]
    pers = _campi_personali()
    if pers:
        vv = {r["campo_id"]: r["valore"] for r in righe("select campo_id, valore from campi_valori where contatto_id=?", (cid,))}
        for p in pers:
            out.setdefault(p["chiave"], vv.get(p["id"], ""))
    return out


class Ctx:
    """Il contesto di un'esecuzione: evento che l'ha fatta partire, variabili, esiti dei passi, contatto."""

    def __init__(self, dati=None, contatto_id=None, secco=False, flusso=None, esecuzione_id=None):
        d = dati if isinstance(dati, dict) else {}
        self.evento = d.get("evento") if isinstance(d.get("evento"), dict) else {}
        self.var = d.get("var") if isinstance(d.get("var"), dict) else {}
        self.passi = d.get("passi") if isinstance(d.get("passi"), dict) else {}
        self.pila = d.get("pila") if isinstance(d.get("pila"), list) else []
        self.tent = d.get("tent") if isinstance(d.get("tent"), dict) else {}
        self.n = int(d.get("n") or 0)
        self.ultimo = d.get("ultimo")
        self.forza = d.get("forza") if isinstance(d.get("forza"), dict) else {}
        self.contatto_id, self.secco, self.flusso, self.esecuzione_id = contatto_id, secco, flusso or {}, esecuzione_id
        self._c = None

    def fuori(self):
        d = dict(evento=self.evento, var=self.var, passi=self.passi, pila=self.pila, tent=self.tent, n=self.n, ultimo=self.ultimo)
        if self.forza:
            d["forza"] = self.forza
        t = _js(d)
        if len(t) > MAX_CONTESTO:   # si tagliano prima gli esiti dei passi, che sono i più ingombranti
            d["passi"] = {k: {"esito": (v or {}).get("esito")} for k, v in self.passi.items()}
            t = _js(d)
            if len(t) > MAX_CONTESTO:
                raise Fallito("i dati dell'esecuzione sono diventati troppo grandi: riduci variabili ed elenchi")
        return t

    def contatto(self, fresco=False):
        if self._c is None or fresco:
            self._c = dati_contatto(self.contatto_id)
        return self._c

    def metti(self, nome, valore):
        nome = str(nome or "").strip()
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,39}", nome):
            raise Fallito(f"«{_corto(nome, 40)}» non è un nome di variabile valido (lettere, numeri e _)")
        if nome not in self.var and len(self.var) >= 60:
            raise Fallito("troppe variabili in questa esecuzione (al massimo 60)")
        if isinstance(valore, str):
            valore = valore[:20000]
        self.var[nome] = valore

    def valore(self, percorso):
        """'contatto.nome', 'evento.fonte', 'variabile.totale', 'passo.3.stato', 'passo.precedente.esito'… -> valore o None."""
        pezzi = [p for p in str(percorso or "").strip().split(".") if p != ""]
        if not pezzi:
            return None
        testa, resto = pezzi[0], pezzi[1:]
        if testa == "contatto":
            base = self.contatto()
        elif testa == "evento":
            base = self.evento
        elif testa in ("variabile", "var"):
            base = self.var
        elif testa == "passo":
            if not resto:
                return None
            chiave = str(self.ultimo) if resto[0] == "precedente" else resto[0]
            base, resto = self.passi.get(chiave) or {}, resto[1:]
        elif testa == "flusso":
            base = {"nome": self.flusso.get("nome", ""), "id": self.flusso.get("id", "")}
        elif testa == "oggi" and not resto:
            return _dt().date().isoformat()
        elif testa == "adesso" and not resto:
            return _ora()
        else:
            base, resto = self.var, pezzi   # senza prefisso: è una variabile
        return _scendi(base, resto)


def _scendi(base, pezzi):
    for p in pezzi:
        if isinstance(base, dict):
            base = base.get(p)
        elif isinstance(base, list) and re.fullmatch(r"\d{1,4}", p):
            base = base[int(p)] if int(p) < len(base) else None
        else:
            return None
        if base is None:
            return None
    return base


def _in_testo(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "sì" if v else "no"
    if isinstance(v, float) and v == int(v) and abs(v) < 1e15:
        return str(int(v))
    if isinstance(v, (dict, list)):
        return _js(v)
    return str(v)


# ---------------------------------------------------------------- segnaposto: sostituzioni semplici, in un solo passaggio

SEGNAPOSTO = re.compile(r"\{\{\s*([a-z_]+)\.([A-Za-z0-9_.]+)\s*(?:\|([^{}]*))?\}\}")


def segreti_tutti():
    return {r["nome"]: r["valore"] for r in righe("select nome, valore from automazioni_segreti")}


def riempi(t, ctx, segreti=None, usati=None):
    """Riempie {{contatto.*}}, {{valore.*}}, {{evento.*}}, {{variabile.*}}, {{passo.N.*}} e, solo dove è permesso
    (segreti non None), {{segreto.nome}}. Un solo passaggio: quello che viene scritto non è mai riletto, così un dato
    del contatto non può «chiamare» un altro segnaposto. Una chiave che non esiste resta com'è, così l'errore si vede."""
    t = str(t if t is not None else "")
    if "{{" not in t:
        return t
    campi = _modulo("campi") if _tabella("campi_globali") else None

    def cambia(m):
        spazio, chiave, riserva = m.group(1), m.group(2), (m.group(3) or "").strip()
        if spazio == "segreto":
            if segreti is None or chiave not in segreti:
                return m.group(0)
            if usati is not None:
                usati.add(chiave)
            return segreti[chiave]
        if spazio in ("contatto", "valore"):
            if campi and "." not in chiave:
                try:
                    r = campi.sostituisci(m.group(0), ctx.contatto_id)
                    if r != m.group(0):
                        return r
                except Exception:
                    pass
            if spazio == "valore":
                return m.group(0)
            c = ctx.contatto()
            if chiave not in c and chiave not in CAMPI_CONTATTO:
                return m.group(0)
            return _in_testo(c.get(chiave) if chiave != "etichette" else ", ".join(c.get("etichette") or [])) or riserva
        if spazio in ("evento", "variabile", "var", "passo", "flusso"):
            v = ctx.valore(f"{spazio}.{chiave}")
            if v is None and spazio == "variabile" and chiave.split(".")[0] not in ctx.var:
                return riserva or m.group(0)
            return _in_testo(v) or riserva
        return m.group(0)
    return SEGNAPOSTO.sub(cambia, t)[:60000]


def maschera(t, valori):
    """Toglie da un testo i valori delle credenziali (per cronologia, registri, risposte delle API)."""
    t = str(t if t is not None else "")
    for v in sorted({str(x) for x in valori if x and len(str(x)) >= 3}, key=len, reverse=True):
        t = t.replace(v, MASCHERA)
    return t


def _maschera_tutto(v, valori):
    if isinstance(v, str):
        return maschera(v, valori)
    if isinstance(v, dict):
        return {maschera(k, valori): _maschera_tutto(x, valori) for k, x in v.items()}
    if isinstance(v, list):
        return [_maschera_tutto(x, valori) for x in v]
    return v


# ---------------------------------------------------------------- «Calcola»: un piccolo interprete, niente eval
#
# numeri, testi tra apici, nomi (variabili o percorsi come contatto.nome), + - * / %, confronti, e / o / non,
# parentesi e poche funzioni. Tutto ha un tetto: lunghezza dell'espressione, profondità, lunghezza dei testi.

_PEZZO = re.compile(r"\s*(?:(\d+(?:[.,]\d+)?)|'((?:[^'\\]|\\.)*)'|\"((?:[^\"\\]|\\.)*)\"|([A-Za-zÀ-ÿ_][\wÀ-ÿ.]*)|(==|!=|<=|>=|&&|\|\||[-+*/%()<>,!=]))")
_PAROLE = {"e": "&&", "o": "||", "non": "!", "and": "&&", "or": "||", "not": "!"}
_COSTANTI = {"vero": True, "falso": False, "nullo": None, "true": True, "false": False}


def _numero(v):
    if isinstance(v, bool):
        return 1.0 if v else 0.0
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).strip().replace(",", "."))
    except (TypeError, ValueError):
        return None


def _vero(v):
    if isinstance(v, str):
        return v.strip().lower() not in ("", "0", "no", "falso", "false")
    return bool(v)


def _f_giorni_tra(a, b):
    da, db_ = _data_ora_ts(str(a)[:10]), _data_ora_ts(str(b)[:10])
    if da is None or db_ is None:
        raise Fallito("giorni_tra vuole due date scritte come 2026-12-31")
    return round((db_ - da) / 86400)


def _f_arrotonda(x, cifre=0):
    n = _numero(x)
    if n is None:
        raise Fallito("arrotonda vuole un numero")
    return round(n, int(max(0, min(6, _numero(cifre) or 0))))


def _num_obbl(x, chi):
    n = _numero(x)
    if n is None:
        raise Fallito(f"{chi} vuole numeri, ma ha trovato «{_corto(_in_testo(x), 30)}»")
    return n


FUNZIONI = {
    "min": lambda *a: min(_num_obbl(x, "min") for x in a), "max": lambda *a: max(_num_obbl(x, "max") for x in a),
    "abs": lambda x: abs(_num_obbl(x, "abs")), "arrotonda": _f_arrotonda, "intero": lambda x: int(_num_obbl(x, "intero")),
    "numero": lambda x: _num_obbl(x, "numero"), "testo": lambda x: _in_testo(x), "lunghezza": lambda x: len(x) if isinstance(x, list) else len(_in_testo(x)),
    "maiuscolo": lambda x: _in_testo(x).upper(), "minuscolo": lambda x: _in_testo(x).lower(), "pulisci": lambda x: " ".join(_in_testo(x).split()),
    "contiene": lambda a, b: (_in_testo(b) in [_in_testo(x) for x in a]) if isinstance(a, list) else _in_testo(b).lower() in _in_testo(a).lower(),
    "se": lambda c, a, b: a if _vero(c) else b, "oggi": lambda: _dt().date().isoformat(), "adesso": lambda: _ora(),
    "giorni_tra": _f_giorni_tra, "vuoto": lambda x: _in_testo(x).strip() == "" or x == [],
}
_ARITA = {"min": (1, 20), "max": (1, 20), "abs": (1, 1), "arrotonda": (1, 2), "intero": (1, 1), "numero": (1, 1), "testo": (1, 1), "lunghezza": (1, 1),
          "maiuscolo": (1, 1), "minuscolo": (1, 1), "pulisci": (1, 1), "contiene": (2, 2), "se": (3, 3), "oggi": (0, 0), "adesso": (0, 0),
          "giorni_tra": (2, 2), "vuoto": (1, 1)}


class _Calcolo:
    def __init__(self, espr, ctx):
        espr = str(espr or "")
        if len(espr) > 500:
            raise Fallito("espressione troppo lunga (al massimo 500 caratteri)")
        self.t, pos = [], 0
        while pos < len(espr):
            if espr[pos:].strip() == "":
                break
            m = _PEZZO.match(espr, pos)
            if not m:
                raise Fallito(f"non capisco l'espressione vicino a «{_corto(espr[pos:].strip(), 20)}»")
            pos = m.end()
            if m.group(1) is not None:
                self.t.append(("n", float(m.group(1).replace(",", "."))))
            elif m.group(2) is not None or m.group(3) is not None:
                self.t.append(("s", re.sub(r"\\(.)", r"\1", m.group(2) if m.group(2) is not None else m.group(3))))
            elif m.group(4) is not None:
                p = m.group(4)
                self.t.append(("o", _PAROLE[p.lower()]) if p.lower() in _PAROLE else ("i", p))
            else:
                self.t.append(("o", m.group(5)))
        if len(self.t) > 300:
            raise Fallito("espressione troppo complicata")
        self.i, self.ctx, self.fondo = 0, ctx, 0

    def _guarda(self, *ops):
        return self.i < len(self.t) and self.t[self.i][0] == "o" and self.t[self.i][1] in ops

    def _prendi(self, *ops):
        if self._guarda(*ops):
            self.i += 1
            return self.t[self.i - 1][1]
        return None

    def tutto(self):
        if not self.t:
            raise Fallito("l'espressione è vuota")
        v = self._o()
        if self.i != len(self.t):
            raise Fallito(f"c'è qualcosa di troppo nell'espressione: «{_corto(_in_testo(self.t[self.i][1]), 20)}»")
        return v

    def _giu(self):
        self.fondo += 1
        if self.fondo > 40:
            raise Fallito("espressione con troppe parentesi una dentro l'altra")

    def _o(self):
        self._giu()
        v = self._e()
        while self._prendi("||"):
            d = self._e()
            v = _vero(v) or _vero(d)
        self.fondo -= 1
        return v

    def _e(self):
        v = self._non()
        while self._prendi("&&"):
            d = self._non()
            v = _vero(v) and _vero(d)
        return v

    def _non(self):
        if self._prendi("!"):
            self._giu()
            v = not _vero(self._non())
            self.fondo -= 1
            return v
        return self._confronto()

    def _confronto(self):
        a = self._somma()
        op = self._prendi("==", "!=", "<", "<=", ">", ">=", "=")
        if not op:
            return a
        return confronta(a, {"=": "==" }.get(op, op), self._somma())

    def _somma(self):
        v = self._prodotto()
        while True:
            op = self._prendi("+", "-")
            if not op:
                return v
            d = self._prodotto()
            a, b = _numero(v), _numero(d)
            if op == "+" and (a is None or b is None):   # con un testo di mezzo il più attacca
                v = (_in_testo(v) + _in_testo(d))[:20000]
            elif a is None or b is None:
                raise Fallito("il meno funziona solo con i numeri")
            else:
                v = a + b if op == "+" else a - b

    def _prodotto(self):
        v = self._segno()
        while True:
            op = self._prendi("*", "/", "%")
            if not op:
                return v
            d = self._segno()
            a, b = _numero(v), _numero(d)
            if a is None or b is None:
                raise Fallito("per, diviso e resto funzionano solo con i numeri")
            if op != "*" and b == 0:
                raise Fallito("divisione per zero")
            v = a * b if op == "*" else a / b if op == "/" else a % b
            if abs(v) > 1e15:
                raise Fallito("il numero è diventato troppo grande")

    def _segno(self):
        if self._prendi("-"):
            self._giu()
            n = _numero(self._segno())
            self.fondo -= 1
            if n is None:
                raise Fallito("il meno davanti funziona solo con i numeri")
            return -n
        return self._atomo()

    def _atomo(self):
        if self.i >= len(self.t):
            raise Fallito("l'espressione finisce a metà")
        tipo, v = self.t[self.i]
        self.i += 1
        if tipo in ("n", "s"):
            return v
        if tipo == "o" and v == "(":
            self._giu()
            r = self._o()
            self.fondo -= 1
            if not self._prendi(")"):
                raise Fallito("manca una parentesi chiusa")
            return r
        if tipo == "i":
            if self._prendi("("):
                f = FUNZIONI.get(v.lower())
                if not f:
                    raise Fallito(f"la funzione «{_corto(v, 30)}» non esiste. Ci sono: {', '.join(sorted(FUNZIONI))}")
                arg = []
                if not self._prendi(")"):
                    while True:
                        arg.append(self._o())
                        if self._prendi(")"):
                            break
                        if not self._prendi(","):
                            raise Fallito(f"in {v}(…) manca una virgola o la parentesi chiusa")
                lo, hi = _ARITA[v.lower()]
                if not lo <= len(arg) <= hi:
                    raise Fallito(f"{v}(…) vuole {lo if lo == hi else f'da {lo} a {hi}'} valori")
                return f(*arg)
            if v.lower() in _COSTANTI:
                return _COSTANTI[v.lower()]
            return self.ctx.valore(v)
        raise Fallito(f"non mi aspettavo «{_corto(_in_testo(v), 10)}» in questo punto")


def confronta(a, op, b):
    na, nb = _numero(a), _numero(b)
    if na is not None and nb is not None and not (isinstance(a, str) and isinstance(b, str) and (a.strip() == "" or b.strip() == "")):
        a, b = na, nb
    else:
        a, b = _in_testo(a).strip().lower(), _in_testo(b).strip().lower()
    return {"==": a == b, "!=": a != b, "<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b}[op]


def calcola(espr, ctx=None):
    """Valuta una piccola espressione. Solleva Fallito con una frase che dice che cosa non va."""
    try:
        return _Calcolo(espr, ctx or Ctx()).tutto()
    except RecursionError:
        raise Fallito("espressione troppo complicata")


# ---------------------------------------------------------------- condizioni (E/O, anche a gruppi)

OPERATORI = {"uguale": "è uguale a", "diverso": "è diverso da", "contiene": "contiene", "non_contiene": "non contiene",
             "inizia": "comincia con", "finisce": "finisce con", "vuoto": "è vuoto", "non_vuoto": "non è vuoto",
             "maggiore": "è maggiore di", "minore": "è minore di", "maggiore_uguale": "è almeno", "minore_uguale": "è al massimo",
             "ha": "ha (in un elenco, es. etichette)", "non_ha": "non ha"}
SENZA_VALORE = ("vuoto", "non_vuoto")


def _regola(r, ctx):
    campo, op = str(r.get("campo") or ""), r.get("op") or "uguale"
    v = ctx.valore(campo)
    atteso = riempi(r.get("valore"), ctx)
    if op in ("vuoto", "non_vuoto"):
        vuoto = v is None or v == [] or _in_testo(v).strip() == ""
        return vuoto if op == "vuoto" else not vuoto
    if op in ("ha", "non_ha"):
        elenco = [_in_testo(x).strip().lower() for x in v] if isinstance(v, list) else [x.strip().lower() for x in re.split(r"[,\n]", _in_testo(v)) if x.strip()]
        c = atteso.strip().lower() in elenco
        return c if op == "ha" else not c
    if isinstance(v, list):
        v = ", ".join(_in_testo(x) for x in v)
    a, b = _in_testo(v).strip().lower(), atteso.strip().lower()
    if op == "uguale":
        return confronta(v, "==", atteso)
    if op == "diverso":
        return confronta(v, "!=", atteso)
    if op == "contiene":
        return b in a
    if op == "non_contiene":
        return b not in a
    if op == "inizia":
        return a.startswith(b)
    if op == "finisce":
        return a.endswith(b)
    simbolo = {"maggiore": ">", "minore": "<", "maggiore_uguale": ">=", "minore_uguale": "<="}.get(op)
    if simbolo:
        if a == "" or b == "":
            return False
        return confronta(v, simbolo, atteso)
    return False


def vale(cond, ctx):
    """cond = {tutte: True|False, regole: [regola | cond]}. Senza regole è vera."""
    regole = (cond or {}).get("regole") or []
    if not regole:
        return True
    esiti = (vale(r, ctx) if "regole" in r else _regola(r, ctx) for r in regole)
    return all(esiti) if (cond or {}).get("tutte", True) else any(esiti)


# ---------------------------------------------------------------- il grafo di un flusso: tipi di nodo e controlli
#
# grafo = {"nodi": [{id, tipo, nome, par, opz, x, y}], "archi": [{da, uscita, a}]}
# Ogni uscita di un nodo porta al massimo a un nodo: l'esecuzione segue sempre una strada sola.

TIPI = {"innesco": "Innesco", "azione": "Azione", "se": "Se / Altrimenti", "scelta": "Scelta a più rami", "ab": "Divisione A/B",
        "attendi": "Attendi", "obiettivo": "Obiettivo", "variabile": "Imposta variabile", "calcola": "Calcola",
        "testo": "Componi un testo", "http": "Richiesta HTTP", "webhook_out": "Webhook in uscita",
        "per_ogni": "Per ogni elemento", "unisci": "Unisci rami", "vai_flusso": "Vai a un altro flusso", "fine": "Fine",
        "fine_errore": "Fine con errore", "notifica_team": "Notifica al team", "nota": "Nota interna sul contatto"}
GENERI = {"evento": "Quando succede un evento", "orario": "A un orario", "data": "Una data del contatto",
          "webhook": "Webhook in entrata", "manuale": "Avvio a mano", "da_flusso": "Chiamata da un altro flusso"}
ESTERNI = ("azione", "http", "webhook_out", "notifica_team", "nota", "vai_flusso")   # mandano o scrivono qualcosa fuori dal flusso
SENZA_ERRORE = ("innesco", "fine", "fine_errore", "unisci", "se", "scelta", "ab", "attendi", "obiettivo")
METODI = ("GET", "POST", "PUT", "PATCH", "DELETE")
_NOME = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,39}")
_PERCORSO = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z0-9_]+){0,6}")
_CHIAVI_NODO = {"id", "tipo", "nome", "par", "opz", "x", "y"}


def _t(d, k, n=300, lungo=False):
    v = d.get(k)
    if v is None:
        return ""
    if isinstance(v, (dict, list)):
        raise Errato(f"«{k}» deve essere un testo.")
    v = str(v)
    return v.strip()[:n] if lungo else " ".join(v.split())[:n]


def _i(d, k, minimo, massimo, pred):
    v = d.get(k, pred)
    try:
        v = int(float(str(v).replace(",", "."))) if v not in ("", None) else pred
    except (TypeError, ValueError):
        raise Errato(f"«{k}» deve essere un numero.")
    return max(minimo, min(massimo, v))


def _solo(d, ammesse, dove):
    if not isinstance(d, dict):
        raise Errato(f"{dove}: mi aspettavo un insieme di campi.")
    extra = set(d) - set(ammesse)
    if extra:
        raise Errato(f"{dove}: campo non previsto «{_corto(sorted(map(str, extra))[0], 40)}».")
    return d


def _lista(d, k, massimo, dove):
    v = d.get(k, [])
    if not isinstance(v, list):
        raise Errato(f"{dove}: «{k}» deve essere un elenco.")
    if len(v) > massimo:
        raise Errato(f"{dove}: troppi elementi in «{k}» (al massimo {massimo}).")
    return v


def _pulisci_cond(c, dove, livello=0):
    c = _solo(c if c is not None else {}, {"tutte", "regole"}, dove)
    out = {"tutte": bool(c.get("tutte", True)), "regole": []}
    for r in _lista(c, "regole", 12, dove):
        if isinstance(r, dict) and "regole" in r:
            if livello >= 2:
                raise Errato(f"{dove}: troppi gruppi uno dentro l'altro.")
            out["regole"].append(_pulisci_cond(r, dove, livello + 1))
            continue
        r = _solo(r, {"campo", "op", "valore"}, dove)
        campo, op = _t(r, "campo", 80), _t(r, "op", 20) or "uguale"
        if not campo and not _t(r, "valore"):
            continue
        if not _PERCORSO.fullmatch(campo):
            raise Errato(f"{dove}: «{_corto(campo, 40)}» non è un campo valido per una condizione.")
        if op not in OPERATORI:
            raise Errato(f"{dove}: confronto «{_corto(op, 20)}» non previsto.")
        out["regole"].append({"campo": campo, "op": op, "valore": "" if op in SENZA_VALORE else _t(r, "valore", 300)})
    return out


def _pulisci_filtri(p, dove):
    out = []
    for r in _lista(p, "filtri", 10, dove):
        r = _solo(r, {"campo", "op", "valore"}, dove)
        campo, op, v = _t(r, "campo", 40), _t(r, "op", 20) or "uguale", _t(r, "valore", 120)
        if not campo or (v == "" and op not in SENZA_VALORE):
            continue
        if not re.fullmatch(r"[A-Za-z0-9_]{1,40}", campo) or op not in OPERATORI:
            raise Errato(f"{dove}: filtro non valido su «{_corto(campo, 40)}».")
        out.append({"campo": campo, "op": op, "valore": v})
    return out


def _pulisci_coppie(p, k, chiavi, massimo, dove, lunghi=()):
    out = []
    for r in _lista(p, k, massimo, dove):
        r = _solo(r, chiavi, dove)
        riga = {c: (_t(r, c, 8000, True) if c in lunghi else _t(r, c, 300)) for c in chiavi}
        if any(riga.values()):
            out.append(riga)
    return out


def _giorni(p, dove):
    out = []
    for x in _lista(p, "giorni", 7, dove):
        if str(x) not in "0123456" or len(str(x)) != 1:
            raise Errato(f"{dove}: giorno della settimana non valido.")
        if int(x) not in out:
            out.append(int(x))
    return sorted(out)


def _ora_ok(p, k, dove, pred="09:00"):
    v = _t(p, k, 5) or pred
    if not re.fullmatch(r"([01]?\d|2[0-3]):[0-5]\d", v):
        raise Errato(f"{dove}: scrivi l'ora come 09:30.")
    return v.zfill(5)


def _par_innesco(p, dove):
    genere = _t(p, "genere", 20)
    if genere not in GENERI:
        raise Errato(f"{dove}: tipo di innesco non previsto.")
    if genere == "evento":
        _solo(p, {"genere", "evento", "filtri"}, dove)
        return {"genere": genere, "evento": _t(p, "evento", 60), "filtri": _pulisci_filtri(p, dove)}
    if genere == "orario":
        _solo(p, {"genere", "ogni", "ora", "giorni", "giorno_mese", "per", "etichetta", "elenco"}, dove)
        ogni, per = _t(p, "ogni", 12) or "giorno", _t(p, "per", 12) or "nessuno"
        if ogni not in ("giorno", "settimana", "mese") or per not in ("nessuno", "etichetta", "elenco", "tutti"):
            raise Errato(f"{dove}: orario non valido.")
        return {"genere": genere, "ogni": ogni, "ora": _ora_ok(p, "ora", dove), "giorni": _giorni(p, dove) or [0],
                "giorno_mese": _i(p, "giorno_mese", 1, 31, 1), "per": per, "etichetta": _t(p, "etichetta", 40), "elenco": _t(p, "elenco", 12)}
    if genere == "data":
        _solo(p, {"genere", "sorgente", "giorni", "ora", "annuale"}, dove)
        return {"genere": genere, "sorgente": _t(p, "sorgente", 80), "giorni": _i(p, "giorni", -366, 366, 0),
                "ora": _ora_ok(p, "ora", dove), "annuale": bool(p.get("annuale"))}
    if genere == "webhook":
        _solo(p, {"genere", "mappa", "variabili", "crea"}, dove)
        mappa = _solo(p.get("mappa") or {}, {"email", "nome", "cognome", "telefono"}, dove)
        return {"genere": genere, "mappa": {k: _t(mappa, k, 80) for k in ("email", "nome", "cognome", "telefono") if _t(mappa, k, 80)},
                "variabili": _pulisci_variabili(p, "variabili", dove), "crea": bool(p.get("crea", True))}
    _solo(p, {"genere"}, dove)
    return {"genere": genere}


def _pulisci_variabili(p, k, dove, chiave="nome"):
    out = []
    for r in _pulisci_coppie(p, k, (chiave, "percorso"), 20, dove):
        if not _NOME.fullmatch(r[chiave]):
            raise Errato(f"{dove}: «{_corto(r[chiave], 40)}» non è un nome di variabile valido (lettere, numeri e _, senza spazi).")
        out.append(r)
    return out


def _pulisci_par(tipo, p, dove):
    p = p if p is not None else {}
    if not isinstance(p, dict):
        raise Errato(f"{dove}: impostazioni non valide.")
    if tipo == "innesco":
        return _par_innesco(p, dove)
    if tipo == "azione":
        _solo(p, {"azione", "parametri"}, dove)
        par = p.get("parametri") or {}
        if not isinstance(par, dict) or len(par) > 30:
            raise Errato(f"{dove}: parametri dell'azione non validi.")
        puliti = {}
        for k, v in par.items():
            if not isinstance(k, str) or not re.fullmatch(r"[A-Za-z0-9_]{1,40}", k) or isinstance(v, (dict, list)):
                raise Errato(f"{dove}: parametro dell'azione non valido.")
            puliti[k] = str(v if v is not None else "").strip()[:4000]
        return {"azione": _t(p, "azione", 60), "parametri": puliti}
    if tipo == "se":
        _solo(p, {"condizioni"}, dove)
        return {"condizioni": _pulisci_cond(p.get("condizioni"), dove)}
    if tipo == "scelta":
        _solo(p, {"rami"}, dove)
        rami = [{"nome": _t(_solo(r, {"nome", "condizioni"}, dove), "nome", 40) or f"Ramo {i + 1}", "condizioni": _pulisci_cond(r.get("condizioni"), dove)}
                for i, r in enumerate(_lista(p, "rami", 8, dove))]
        if not rami:
            raise Errato(f"{dove}: aggiungi almeno un ramo alla scelta.")
        return {"rami": rami}
    if tipo == "ab":
        _solo(p, {"rami"}, dove)
        rami = [{"nome": _t(_solo(r, {"nome", "percento"}, dove), "nome", 40) or "AB"[i:i + 1] or f"Ramo {i + 1}", "percento": _i(r, "percento", 0, 100, 0)}
                for i, r in enumerate(_lista(p, "rami", 5, dove))]
        if len(rami) < 2 or sum(r["percento"] for r in rami) != 100:
            raise Errato(f"{dove}: la divisione vuole almeno due rami e le percentuali devono fare 100 in tutto.")
        return {"rami": rami}
    if tipo == "attendi":
        _solo(p, {"modo", "quanto", "unita", "quando", "giorni", "dalle", "alle", "evento", "filtri", "scad_quanto", "scad_unita"}, dove)
        modo = _t(p, "modo", 12) or "durata"
        if modo not in ("durata", "fino_a", "fascia", "evento"):
            raise Errato(f"{dove}: tipo di attesa non previsto.")
        if modo == "durata":
            unita = _t(p, "unita", 8) or "ore"
            if unita not in SECONDI:
                raise Errato(f"{dove}: scegli minuti, ore o giorni.")
            return {"modo": modo, "quanto": _i(p, "quanto", 0, 3660, 1), "unita": unita}
        if modo == "fino_a":
            return {"modo": modo, "quando": _t(p, "quando", 120)}
        if modo == "fascia":
            return {"modo": modo, "giorni": _giorni(p, dove) or [0, 1, 2, 3, 4], "dalle": _ora_ok(p, "dalle", dove, "09:00"), "alle": _ora_ok(p, "alle", dove, "18:00")}
        unita = _t(p, "scad_unita", 8) or "giorni"
        if unita not in SECONDI:
            raise Errato(f"{dove}: scegli minuti, ore o giorni.")
        return {"modo": modo, "evento": _t(p, "evento", 60), "filtri": _pulisci_filtri(p, dove), "scad_quanto": _i(p, "scad_quanto", 1, 3660, 7), "scad_unita": unita}
    if tipo == "obiettivo":
        _solo(p, {"evento", "filtri", "poi"}, dove)
        return {"evento": _t(p, "evento", 60), "filtri": _pulisci_filtri(p, dove), "poi": "esci" if p.get("poi") == "esci" else "continua"}
    if tipo in ("variabile", "calcola", "testo"):
        campo = {"variabile": "valore", "calcola": "espressione", "testo": "modello"}[tipo]
        _solo(p, {"nome", campo}, dove)
        nome = _t(p, "nome", 40)
        if nome and not _NOME.fullmatch(nome):
            raise Errato(f"{dove}: «{_corto(nome, 40)}» non è un nome di variabile valido (lettere, numeri e _, senza spazi).")
        return {"nome": nome, campo: _t(p, campo, 500 if tipo == "calcola" else 8000, True)}
    if tipo == "http":
        _solo(p, {"metodo", "url", "intestazioni", "corpo", "tipo_corpo", "timeout", "salva", "errore_stato"}, dove)
        metodo = (_t(p, "metodo", 8) or "GET").upper()
        if metodo not in METODI:
            raise Errato(f"{dove}: metodo non previsto (GET, POST, PUT, PATCH o DELETE).")
        intest = _pulisci_coppie(p, "intestazioni", ("nome", "valore"), 20, dove)
        for h in intest:
            if not re.fullmatch(r"[A-Za-z0-9!#$%&'*+.^_`|~-]{1,60}", h["nome"]) or h["nome"].lower() in ("host", "content-length", "transfer-encoding", "connection"):
                raise Errato(f"{dove}: l'intestazione «{_corto(h['nome'], 40)}» non si può impostare.")
        corpo, tipo_corpo = _t(p, "corpo", 20000, True), "testo" if p.get("tipo_corpo") == "testo" else "json"
        if corpo and tipo_corpo == "json" and metodo != "GET":
            try:
                json.loads(corpo)
            except ValueError:
                raise Errato(f"{dove}: il corpo non è un JSON valido. Controlla virgole e virgolette (i segnaposto vanno dentro le virgolette).")
        return {"metodo": metodo, "url": _t(p, "url", 2000), "intestazioni": intest, "corpo": corpo, "tipo_corpo": tipo_corpo,
                "timeout": _i(p, "timeout", 1, 30, 10), "salva": _pulisci_variabili(p, "salva", dove, "variabile"), "errore_stato": bool(p.get("errore_stato", True))}
    if tipo == "webhook_out":
        _solo(p, {"url", "campi", "segreto"}, dove)
        campi = _pulisci_coppie(p, "campi", ("nome", "valore"), 30, dove, lunghi=("valore",))
        if any(not re.fullmatch(r"[A-Za-z0-9_.-]{1,60}", c["nome"]) for c in campi):
            raise Errato(f"{dove}: i nomi dei campi da mandare possono avere solo lettere, numeri, punto, trattino e _.")
        return {"url": _t(p, "url", 2000), "campi": campi, "segreto": _t(p, "segreto", 40)}
    if tipo == "per_ogni":
        _solo(p, {"lista", "variabile", "tetto"}, dove)
        var = _t(p, "variabile", 40) or "elemento"
        if not _NOME.fullmatch(var):
            raise Errato(f"{dove}: nome di variabile non valido per l'elemento.")
        return {"lista": _t(p, "lista", 2000, True), "variabile": var, "tetto": _i(p, "tetto", 1, 500, 50)}
    if tipo == "vai_flusso":
        _solo(p, {"flusso", "passa"}, dove)
        return {"flusso": _i(p, "flusso", 0, 10 ** 9, 0), "passa": bool(p.get("passa", True))}
    if tipo == "fine_errore":
        _solo(p, {"messaggio"}, dove)
        return {"messaggio": _t(p, "messaggio", 300)}
    if tipo == "notifica_team":
        _solo(p, {"titolo", "testo"}, dove)
        return {"titolo": _t(p, "titolo", 120), "testo": _t(p, "testo", 300, True)}
    if tipo == "nota":
        _solo(p, {"testo"}, dove)
        return {"testo": _t(p, "testo", 4000, True)}
    _solo(p, set(), dove)   # unisci, fine
    return {}


def uscite(n):
    """Le uscite di un nodo: da ognuna parte al massimo una freccia."""
    t, p = n["tipo"], n.get("par") or {}
    if t == "se":
        u = ["si", "no"]
    elif t == "scelta":
        u = [f"r{i}" for i in range(len(p.get("rami") or []))] + ["altrimenti"]
    elif t == "ab":
        u = [f"r{i}" for i in range(len(p.get("rami") or []))]
    elif t == "attendi" and p.get("modo") == "evento":
        u = ["successo", "scaduto"]
    elif t == "per_ogni":
        u = ["ogni", "fine"]
    elif t in ("fine", "fine_errore"):
        u = []
    else:
        u = ["ok"]
    if t not in SENZA_ERRORE and (n.get("opz") or {}).get("se_errore") == "ramo":
        u.append("errore")
    return u


def pulisci_grafo(grafo):
    """Controllo stretto di un grafo arrivato da fuori (editor o file importato): tipi, chiavi, lunghezze, frecce.
    Non esegue niente. -> grafo pulito, oppure solleva Errato con la frase da mostrare."""
    grafo = _solo(grafo, {"nodi", "archi"}, "Il flusso")
    nodi_in, archi_in = _lista(grafo, "nodi", MAX_NODI, "Il flusso"), _lista(grafo, "archi", MAX_NODI * 4, "Il flusso")
    nodi, per_id = [], {}
    for k, n in enumerate(nodi_in, 1):
        dove = f"Passo {k}"
        n = _solo(n, _CHIAVI_NODO, dove)
        nid, tipo = n.get("id"), n.get("tipo")
        if isinstance(nid, bool) or not isinstance(nid, int) or not 1 <= nid <= 99999:
            raise Errato(f"{dove}: numero del passo non valido.")
        if nid in per_id:
            raise Errato(f"{dove}: due passi hanno lo stesso numero ({nid}).")
        if tipo not in TIPI:
            raise Errato(f"{dove}: tipo di passo sconosciuto «{_corto(_in_testo(tipo), 30)}».")
        dove = f"Passo {nid} ({TIPI[tipo]})"
        opz_in = _solo(n.get("opz") or {}, {"ritenta", "attesa", "se_errore", "tempo_max"}, dove)
        opz = {}
        if tipo not in SENZA_ERRORE:
            opz = {"ritenta": _i(opz_in, "ritenta", 0, 5, 0), "attesa": _i(opz_in, "attesa", 5, 86400, 60),
                   "se_errore": opz_in.get("se_errore") if opz_in.get("se_errore") in ("ferma", "continua", "ramo") else "ferma",
                   "tempo_max": _i(opz_in, "tempo_max", 0, 604800, 0)}
        coord = []
        for asse in ("x", "y"):
            v = n.get(asse, 0)
            if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v or abs(v) > 100000:
                raise Errato(f"{dove}: posizione non valida.")
            coord.append(round(v))
        pulito = {"id": nid, "tipo": tipo, "nome": _t(n, "nome", 80), "par": _pulisci_par(tipo, n.get("par"), dove), "opz": opz, "x": coord[0], "y": coord[1]}
        per_id[nid] = pulito
        nodi.append(pulito)
    archi, visti = [], set()
    for a in archi_in:
        a = _solo(a, {"da", "uscita", "a"}, "Una freccia")
        da, verso, u = a.get("da"), a.get("a"), a.get("uscita")
        if da not in per_id or verso not in per_id or isinstance(da, bool) or isinstance(verso, bool):
            raise Errato("Una freccia parte o arriva a un passo che non c'è.")
        if not isinstance(u, str) or u not in uscite(per_id[da]):
            raise Errato(f"Passo {da}: l'uscita «{_corto(_in_testo(u), 20)}» non esiste per questo tipo di passo.")
        if (da, u) in visti:
            raise Errato(f"Passo {da}: dalla stessa uscita partono due frecce. Ogni uscita porta a un solo passo.")
        if per_id[verso]["tipo"] == "innesco":
            raise Errato("Una freccia non può arrivare a un innesco: gli inneschi stanno solo all'inizio.")
        if da == verso:
            raise Errato(f"Passo {da}: una freccia non può tornare sullo stesso passo.")
        visti.add((da, u))
        archi.append({"da": da, "uscita": u, "a": verso})
    # niente cerchi: si visita in profondità
    figli, stato = {}, {}
    for a in archi:
        figli.setdefault(a["da"], []).append(a["a"])
    for partenza in per_id:
        if stato.get(partenza):
            continue
        pila = [(partenza, iter(figli.get(partenza, [])))]
        stato[partenza] = 1
        while pila:
            nodo, it = pila[-1]
            f = next(it, None)
            if f is None:
                stato[nodo] = 2
                pila.pop()
            elif stato.get(f) == 1:
                raise Errato(f"I passi {f} e {nodo} si rincorrono in cerchio. Un flusso va solo in avanti: per ripetere usa «Per ogni elemento» o richiama il flusso.")
            elif not stato.get(f):
                stato[f] = 1
                pila.append((f, iter(figli.get(f, []))))
    return {"nodi": nodi, "archi": archi}


def _mappa(grafo):
    return {n["id"]: n for n in grafo.get("nodi") or []}


def _seguente(grafo, nid, uscita):
    return next((a["a"] for a in grafo.get("archi") or [] if a["da"] == nid and a["uscita"] == uscita), None)


def _riservati(grafo):
    """I nodi che solo un amministratore può creare o cambiare: richieste HTTP, webhook in uscita, webhook in entrata."""
    return sorted(_js({"id": n["id"], "tipo": n["tipo"], "par": n["par"], "opz": n.get("opz") or {}}) for n in grafo.get("nodi") or []
                  if n["tipo"] in ("http", "webhook_out") or (n["tipo"] == "innesco" and n["par"].get("genere") == "webhook"))


def _problemi_azione(par, completa=True):
    """Controllo dei parametri di un'azione dichiarata da un modulo. -> frase d'errore o None."""
    az = nucleo.AZIONI.get(str(par.get("azione") or ""))
    if not az:
        return f"l'azione «{_corto(par.get('azione') or '', 40)}» non esiste più: scegline un'altra" if par.get("azione") else "scegli che cosa fare"
    valori = par.get("parametri") or {}
    for d in az["parametri"]:
        v = str(valori.get(d["nome"]) or "").strip()
        if not v:
            vuoto_ammesso = d.get("facoltativo") or (d.get("tipo") == "scelta" and "" in [x[0] for x in _scelte(d)])
            if completa and not vuoto_ammesso:
                return f"manca «{d.get('etichetta') or d['nome']}»"
        elif d.get("tipo") == "scelta" and "{{" not in v:
            ammessi = [x[0] for x in _scelte(d)]
            if ammessi and v not in ammessi:
                return f"il valore di «{d.get('etichetta') or d['nome']}» non è più tra quelli possibili"
    return None


def problemi(grafo, flusso_id=None):
    """Che cosa impedisce a un flusso di girare bene. -> [dict(nodo, testo)]. Lista vuota = pronto."""
    out, nodi = [], _mappa(grafo)
    inneschi = [n for n in nodi.values() if n["tipo"] == "innesco"]
    if not inneschi:
        out.append(dict(nodo=None, testo="Manca l'innesco: aggiungi che cosa fa partire il flusso."))
    if not [n for n in nodi.values() if n["tipo"] != "innesco"]:
        out.append(dict(nodo=None, testo="Il flusso non ha ancora nessun passo: aggiungine uno sotto l'innesco."))
    segreti = {r["nome"] for r in righe("select nome from automazioni_segreti")}

    def nota(n, t):
        out.append(dict(nodo=n["id"], testo=f"Passo {n['id']} ({n['nome'] or TIPI[n['tipo']]}): {t}."))
    for n in nodi.values():
        p, t = n["par"], n["tipo"]
        if t == "innesco":
            gen = p["genere"]
            if gen == "evento" and p.get("evento") not in nucleo.INNESCHI:
                nota(n, f"l'evento «{p.get('evento')}» non esiste più: scegline un altro" if p.get("evento") else "scegli quale evento fa partire il flusso")
            if gen == "data" and p.get("sorgente") not in {s["chiave"] for s in sorgenti_data()}:
                nota(n, "scegli la data da guardare (quella indicata non è disponibile)")
            if gen == "orario" and p.get("per") == "etichetta" and not p.get("etichetta"):
                nota(n, "scrivi l'etichetta dei contatti su cui farlo partire")
            if gen == "orario" and p.get("per") == "elenco" and not any(str(e["id"]) == str(p.get("elenco")) for e in elenchi_salvati()):
                nota(n, "l'elenco salvato scelto non c'è più")
            if _seguente(grafo, n["id"], "ok") is None and len(nodi) > len(inneschi):
                nota(n, "non è collegato a nessun passo")
        elif t == "azione":
            e = _problemi_azione(p)
            if e:
                nota(n, e)
        elif t in ("attendi", "obiettivo") and (t == "obiettivo" or p.get("modo") == "evento"):
            if p.get("evento") not in nucleo.INNESCHI:
                nota(n, f"l'evento «{p.get('evento')}» non esiste più" if p.get("evento") else "scegli quale evento aspettare")
        elif t == "attendi" and p.get("modo") == "fino_a" and not p.get("quando"):
            nota(n, "scrivi fino a quando aspettare")
        elif t in ("variabile", "calcola", "testo"):
            if not p.get("nome"):
                nota(n, "dai un nome alla variabile")
            if t == "calcola":
                try:
                    _Calcolo(p.get("espressione"), Ctx())
                    if not str(p.get("espressione") or "").strip():
                        raise Fallito("l'espressione è vuota")
                except Fallito as e:
                    nota(n, str(e))
        elif t in ("http", "webhook_out"):
            if not p.get("url"):
                nota(n, "manca l'indirizzo a cui mandare la richiesta")
            elif "{{" not in p["url"].split("?")[0]:
                try:
                    controlla_url(p["url"], risolvi=False)
                except Vietato as e:
                    nota(n, str(e))
            usati = set(re.findall(r"\{\{\s*segreto\.([A-Za-z0-9_]+)", _js(p))) | ({p["segreto"]} if p.get("segreto") else set())
            for s in sorted(usati - segreti):
                nota(n, f"la credenziale «{s}» non è nella cassaforte")
        elif t == "per_ogni" and not p.get("lista"):
            nota(n, "indica l'elenco da scorrere")
        elif t == "vai_flusso":
            altro = una("select id, grafo from automazioni_flussi where id=?", (p.get("flusso"),))
            if not altro:
                nota(n, "il flusso da chiamare non c'è più: scegline un altro")
            elif altro["id"] == flusso_id:
                nota(n, "un flusso non può chiamare se stesso")
            elif not any(x["tipo"] == "innesco" and x["par"].get("genere") == "da_flusso" for x in _json(altro["grafo"], {}).get("nodi") or []):
                nota(n, "il flusso chiamato non ha l'innesco «Chiamata da un altro flusso»")
        elif t == "notifica_team" and not p.get("titolo"):
            nota(n, "scrivi il titolo della notifica")
        elif t == "nota" and not p.get("testo"):
            nota(n, "scrivi il testo della nota")
    return out


def _semplice(grafo):
    """Se il flusso è ancora un'automazione semplice (un evento con filtri «uguale», azioni in fila) -> il suo
    equivalente per la tabella del nucleo; altrimenti None."""
    nodi = _mappa(grafo)
    inn = [n for n in nodi.values() if n["tipo"] == "innesco"]
    if len(inn) != 1 or inn[0]["par"].get("genere") != "evento" or any(f["op"] != "uguale" for f in inn[0]["par"].get("filtri") or []):
        return None
    passi, nid = [], _seguente(grafo, inn[0]["id"], "ok")
    while nid is not None:
        n = nodi[nid]
        if n["tipo"] != "azione" or (n.get("opz") or {}).get("se_errore") != "continua" or (n.get("opz") or {}).get("ritenta"):
            return None
        passi.append({"azione": n["par"].get("azione"), "parametri": dict(n["par"].get("parametri") or {})})
        nid = _seguente(grafo, nid, "ok")
    if not passi or len(passi) != len(nodi) - 1 or len(passi) > MAX_AZIONI:
        return None
    return dict(innesco=inn[0]["par"].get("evento") or "", condizione={f["campo"]: f["valore"] for f in inn[0]["par"].get("filtri") or []}, azioni=passi)


def _da_semplice(innesco, condizione, azioni):
    """Un'automazione della tabella del nucleo -> grafo equivalente: l'innesco e le azioni in fila. Un'azione che
    sbaglia non ferma le successive, come è sempre stato."""
    nodi = [{"id": 1, "tipo": "innesco", "nome": "", "x": 0, "y": 0, "opz": {},
             "par": {"genere": "evento", "evento": str(innesco or ""), "filtri": [{"campo": str(k), "op": "uguale", "valore": str(v)}
                                                                                   for k, v in (condizione or {}).items() if v not in ("", None)]}}]
    archi = []
    for k, p in enumerate(azioni or [], 2):
        p = p if isinstance(p, dict) else {}
        nodi.append({"id": k, "tipo": "azione", "nome": "", "x": 0, "y": 0, "opz": {"ritenta": 0, "attesa": 60, "se_errore": "continua", "tempo_max": 0},
                     "par": {"azione": str(p.get("azione") or ""), "parametri": {str(a): str(b if b is not None else "") for a, b in (p.get("parametri") or {}).items()}
                             if isinstance(p.get("parametri"), dict) else {}}})
        archi.append({"da": k - 1, "uscita": "ok", "a": k})
    return {"nodi": nodi, "archi": archi}


# ---------------------------------------------------------------- richieste HTTP in uscita, senza porte sul retro
#
# Solo http/https; porta 80/443 oppure esplicita e non riservata; l'indirizzo viene risolto qui, controllato, e la
# connessione va all'IP controllato (non si risolve una seconda volta). I reindirizzamenti si seguono a mano, al
# massimo 3, rifacendo ogni volta lo stesso controllo. Risposta: al massimo 1 MB.

PORTE_VIETATE = {1080, 1433, 1521, 2049, 2375, 2376, 2379, 2380, 3000, 3306, 3389, 4369, 5000, 5432, 5672, 5900, 5984, 6379, 6443,
                 8500, 9000, 9090, 9092, 9200, 9300, 10250, 11211, 15672, 27017, 27018}


class Vietato(Fallito):
    """Indirizzo a cui la piattaforma non si collega."""


def ip_pubblico(ip):
    """True solo per un indirizzo davvero pubblico. Fuori: privati, loopback, link-local (compreso 169.254.169.254),
    CGNAT, multicast, riservati, IPv6 locali e gli IPv6 che contengono un IPv4 (mappati, 6to4, NAT64, Teredo)."""
    try:
        a = ipaddress.ip_address(str(ip).split("%")[0])
    except ValueError:
        return False
    if a.version == 6:
        if a.ipv4_mapped is not None:
            return ip_pubblico(a.ipv4_mapped)
        if a.sixtofour is not None:
            return ip_pubblico(a.sixtofour)
        if a.teredo is not None:
            return False
        if a in ipaddress.ip_network("64:ff9b::/96") or a in ipaddress.ip_network("64:ff9b:1::/48"):
            return False
        if int(a) >> 32 == 0:      # ::a.b.c.d, vecchi «IPv4 compatibili»
            return False
    if a.is_private or a.is_loopback or a.is_link_local or a.is_multicast or a.is_reserved or a.is_unspecified or not a.is_global:
        return False
    if a.version == 6 and getattr(a, "is_site_local", False):
        return False
    return True


def _risolvi(host, porta):
    """-> lista di IP (testo). Le prove la sostituiscono per non toccare la rete."""
    return sorted({x[4][0] for x in socket.getaddrinfo(host, porta, type=socket.SOCK_STREAM)})


def controlla_url(url, risolvi=True):
    """-> (schema, host, porta, percorso con query, [ip controllati]). Solleva Vietato con una frase chiara."""
    url = str(url or "").strip()
    if len(url) > 2000 or any(ord(c) < 33 or ord(c) == 127 for c in url):
        raise Vietato("indirizzo non valido (spazi o caratteri strani)")
    try:
        u = urlsplit(url)
        porta = u.port
    except ValueError:
        raise Vietato("indirizzo non valido")
    schema_ = (u.scheme or "").lower()
    if schema_ not in ("http", "https"):
        raise Vietato("si possono chiamare solo indirizzi http o https")
    if u.username is not None or u.password is not None or "@" in u.netloc:
        raise Vietato("l'indirizzo non può contenere nome utente e password: usa un'intestazione con una credenziale")
    host = (u.hostname or "").rstrip(".").lower()
    if not host or "\\" in u.netloc:
        raise Vietato("nell'indirizzo manca il nome del server")
    if porta is None:
        porta = 443 if schema_ == "https" else 80
    elif porta not in (80, 443) and (porta < 1024 or porta in PORTE_VIETATE):
        raise Vietato(f"la porta {porta} è riservata: si usano 80, 443 o una porta alta non di servizio")
    if host == "localhost" or host.endswith((".localhost", ".local", ".internal", ".lan", ".home.arpa")):
        raise Vietato("questo indirizzo è interno alla rete: la piattaforma chiama solo indirizzi pubblici")
    ips = []
    letterale = None
    try:
        letterale = ipaddress.ip_address(host.strip("[]"))
    except ValueError:
        pass
    if letterale is not None:
        ips = [str(letterale)]
    elif re.fullmatch(r"(0x[0-9a-f]*|\d+)(\.(0x[0-9a-f]*|\d+))*", host):   # 2130706433, 0x7f.1, 127.1…: il sistema le leggerebbe come IP
        raise Vietato("scrivi il nome del server, non un numero")
    elif risolvi:
        try:
            host.encode("idna")
            ips = _risolvi(host, porta)
        except (OSError, UnicodeError):
            raise Vietato(f"non trovo il server «{_corto(host, 60)}»")
        if not ips:
            raise Vietato(f"non trovo il server «{_corto(host, 60)}»")
    for ip in ips:
        if not ip_pubblico(ip):
            raise Vietato("questo indirizzo porta dentro la rete interna o a un indirizzo riservato: la piattaforma chiama solo indirizzi pubblici")
    percorso = (u.path or "/") + ("?" + u.query if u.query else "")
    return schema_, host, porta, percorso, ips


class _HTTPFisso(http.client.HTTPConnection):
    """Si collega all'IP già controllato, non al nome."""
    def __init__(self, ip, porta, timeout):
        super().__init__(ip, porta, timeout=timeout)


class _HTTPSFisso(http.client.HTTPSConnection):
    """Come sopra, ma il certificato viene controllato sul nome del server."""
    def __init__(self, ip, porta, timeout, nome):
        super().__init__(ip, porta, timeout=timeout, context=ssl.create_default_context())
        self._nome = nome

    def connect(self):
        s = socket.create_connection((self.host, self.port), self.timeout)
        self.sock = self._context.wrap_socket(s, server_hostname=self._nome)


def _trasporto(schema_, host, ip, porta, metodo, percorso, intestazioni, corpo, timeout):
    """Una richiesta sola, senza seguire niente. -> (stato, {intestazioni minuscole}, corpo in byte, troncato).
    Le prove la sostituiscono con un finto server."""
    fine = time.monotonic() + timeout
    c = _HTTPSFisso(ip, porta, timeout, host) if schema_ == "https" else _HTTPFisso(ip, porta, timeout)
    try:
        h = {"Host": host if porta in (80, 443) else f"{host}:{porta}", "User-Agent": "SedeDigitale-Flussi/1", "Accept": "*/*", "Connection": "close"}
        h.update(intestazioni)
        c.request(metodo, percorso, body=corpo, headers=h)
        r = c.getresponse()
        pezzi, letti = [], 0
        while letti <= MAX_RISPOSTA:
            if time.monotonic() > fine:
                raise TimeoutError("tempo scaduto")
            b = r.read(min(65536, MAX_RISPOSTA + 1 - letti))
            if not b:
                break
            pezzi.append(b)
            letti += len(b)
        dati = b"".join(pezzi)
        return r.status, {k.lower(): v for k, v in r.getheaders()}, dati[:MAX_RISPOSTA], len(dati) > MAX_RISPOSTA
    finally:
        c.close()


def chiama_http(metodo, url, intestazioni=None, corpo=None, timeout=10):
    """Richiesta in uscita con tutti i controlli, reindirizzamenti compresi (al massimo 3, ricontrollati uno per uno).
    -> dict(stato, intestazioni, corpo (testo), troncato, url). Solleva Vietato o Fallito."""
    intestazioni, primo_host = dict(intestazioni or {}), None
    fine = time.monotonic() + timeout
    for salto in range(4):
        schema_, host, porta, percorso, ips = controlla_url(url)
        if primo_host is None:
            primo_host = (schema_, host, porta)
        elif (schema_, host, porta) != primo_host:   # verso un altro server non si portano dietro intestazioni (possono contenere credenziali)
            intestazioni = {k: v for k, v in intestazioni.items() if k.lower() in ("content-type", "accept")}
        resto = fine - time.monotonic()
        if resto <= 0:
            raise Fallito("tempo scaduto: il server non ha risposto in tempo")
        try:
            stato, h, dati, troncato = _trasporto(schema_, host, ips[0], porta, metodo, percorso, intestazioni, corpo, max(1, resto))
        except Vietato:
            raise
        except (TimeoutError, socket.timeout):
            raise Fallito("tempo scaduto: il server non ha risposto in tempo")
        except ssl.SSLError:
            raise Fallito("il certificato del server non è valido: collegamento rifiutato")
        except (OSError, http.client.HTTPException) as e:
            raise Fallito(f"collegamento non riuscito ({type(e).__name__})")
        if stato in (301, 302, 303, 307, 308) and h.get("location"):
            if salto == 3:
                raise Fallito("troppi reindirizzamenti (al massimo 3)")
            url = urljoin(url, h["location"])
            if stato == 303 or (stato in (301, 302) and metodo not in ("GET", "HEAD")):
                metodo, corpo = "GET", None
                intestazioni = {k: v for k, v in intestazioni.items() if k.lower() != "content-type"}
            continue
        codifica = (re.search(r"charset=([\w-]+)", h.get("content-type", "")) or [None, "utf-8"])[1]
        try:
            testo_ = dati.decode(codifica, "replace")
        except LookupError:
            testo_ = dati.decode("utf-8", "replace")
        return dict(stato=stato, intestazioni=h, corpo=testo_, troncato=troncato, url=url)
    raise Fallito("troppi reindirizzamenti (al massimo 3)")


# ---------------------------------------------------------------- date dei contatti ed elenchi (dipendono dai moduli presenti)

def sorgenti_data():
    """Le date che un innesco «data del contatto» può guardare. Dipendono dai moduli installati."""
    out = [dict(chiave="contatto.creato", etichetta="Giorno in cui il contatto è stato creato", annuale=True),
           dict(chiave="accesso.ultimo", etichetta="Ultimo accesso alla piattaforma", annuale=False)]
    if _tabella("pratiche"):
        out.append(dict(chiave="pratica.in_fase_dal", etichetta="Pratica aperta: giorno in cui è entrata nella fase attuale", annuale=False))
    if _tabella("assemblee_eventi"):
        out.append(dict(chiave="assemblea.data", etichetta="Assemblea a cui la persona ha detto che partecipa", annuale=False))
    for c in _campi_personali():
        if c["tipo"] == "data":
            out.append(dict(chiave="campo." + c["chiave"], etichetta=f"Campo «{c['nome']}»", annuale=True))
    return out


def _righe_data(sorgente, giorno, annuale):
    """Chi ha quella data nel giorno indicato. -> [(contatto_id | None, chiave per non ripetere, dati per il flusso)]"""
    iso, md = giorno.isoformat(), giorno.isoformat()[5:]
    altri = ["02-29"] if annuale and md == "02-28" and not calendar.isleap(giorno.year) else []   # chi è nato il 29 febbraio

    def dove(col):
        if not annuale:
            return f"substr({col},1,10)=?", [iso]
        return f"substr({col},6,5) in ({','.join('?' * (1 + len(altri)))}) and substr({col},1,10)<?", [md] + altri + [iso]
    if sorgente == "contatto.creato":
        s, p = dove("creato")
        return [(r["id"], "", {"data": r["d"]}) for r in righe(f"select id, substr(creato,1,10) d from contatti where {s}", p)]
    if sorgente == "accesso.ultimo":
        s, p = dove("ultimo")
        return [(r["contatto_id"], "", {"data": r["d"]}) for r in righe(
            f"select contatto_id, substr(ultimo,1,10) d from utenti where contatto_id is not null and attivo=1 and {s}", p)]
    if sorgente == "pratica.in_fase_dal" and _tabella("pratiche"):
        s, p = dove("in_fase_dal")
        return [(r["contatto_id"], f"p{r['id']}", {"data": r["d"], "pratica_id": r["id"], "pratica": r["titolo"]}) for r in righe(
            f"select id, contatto_id, titolo, substr(in_fase_dal,1,10) d from pratiche where esito='aperta' and {s}", p)]
    if sorgente == "assemblea.data" and _tabella("assemblee_eventi"):
        return [(r["contatto_id"], f"a{r['id']}", {"data": r["data"], "evento_id": r["id"], "titolo": r["titolo"], "ora": r["ora_inizio"], "luogo": r["luogo"]})
                for r in righe("select a.contatto_id, e.id, e.titolo, e.data, e.ora_inizio, e.luogo from assemblee_adesioni a join assemblee_eventi e on e.id=a.evento_id "
                               "where e.stato='pubblicata' and a.risposta='si' and e.data=?", (iso,))]
    if sorgente.startswith("campo."):
        c = next((x for x in _campi_personali() if x["chiave"] == sorgente[6:] and x["tipo"] == "data"), None)
        if not c:
            return []
        s, p = dove("valore")
        return [(r["contatto_id"], "", {"data": r["valore"]}) for r in righe(f"select contatto_id, valore from campi_valori where campo_id=? and {s}", [c["id"]] + p)]
    return []


def elenchi_salvati():
    """Gli elenchi salvati dei contatti (se il modulo contatti li offre). -> [dict(id, nome)]"""
    if not _tabella("contatti_viste"):
        return []
    try:
        return righe("select id, nome from contatti_viste order by posizione, id")
    except Exception:
        return []


def _ids_elenco(vid):
    m = _modulo("contatti")
    r = m and str(vid).isdigit() and una("select * from contatti_viste where id=?", (int(vid),))
    if not r:
        raise Fallito("l'elenco salvato non c'è più")
    try:
        cat = m._catalogo()
        v = m._vista_fuori(r, cat)
        dove, par = m._dove_tutto({"filtro": v["filtro"]}, cat)
        return [x["id"] for x in righe(f"select c.id from contatti c{dove} order by c.id limit ?", list(par) + [MAX_AVVII + 1])]
    except Fallito:
        raise
    except Exception:
        raise Fallito("non riesco a leggere questo elenco salvato")


def _ids_etichetta(nome):
    return [r["contatto_id"] for r in righe("select ce.contatto_id from contatti_etichette ce join etichette e on e.id=ce.etichetta_id "
                                            "where e.nome=? collate nocase order by ce.contatto_id limit ?", (str(nome or "").strip(), MAX_AVVII + 1))]


# ---------------------------------------------------------------- il motore

CASO = [random.random]     # le prove lo sostituiscono per rendere prevedibile la divisione A/B
_GRAFI_PROVA = {}          # esecuzione di prova -> grafo non ancora salvato
STATI_VIVI = ("coda", "in_corso", "attesa")
TOLLERANZA_ORARIO = 6 * 3600


class Incerto(Fallito):
    """Qualcosa è partito verso l'esterno ma non si sa com'è finita: non si riprova da soli."""


def _presa():
    return f"{BOOT[0]}:{secrets.token_hex(5)}"


def _flusso(fid):
    f = fid and una("select * from automazioni_flussi where id=?", (fid,))
    if not f:
        return None
    f["grafo"] = _json(f["grafo"], {}) or {"nodi": [], "archi": []}
    f["grafo"].setdefault("nodi", [])
    f["grafo"].setdefault("archi", [])
    imp_ = _json(f["impostazioni"], {})
    f["impostazioni"] = {"rientro": "sempre" if imp_.get("rientro") == "sempre" else "uno",
                         "limite_minuto": max(0, min(10000, int(imp_.get("limite_minuto", 300) or 0))),
                         "max_passi": max(5, min(1000, int(imp_.get("max_passi", MAX_PASSI) or MAX_PASSI))),
                         "durata_giorni": max(1, min(730, int(imp_.get("durata_giorni", 120) or 120)))}
    return f


def _conta(fid, nodo, chiave, n=1):
    db().execute("insert into automazioni_conti(flusso_id, nodo, chiave, n) values(?,?,?,?) "
                 "on conflict(flusso_id, nodo, chiave) do update set n=n+excluded.n", (fid, nodo, chiave, n))


def _pota(v, n=4000):
    """Tiene un dato così com'è se è piccolo, altrimenti ne tiene l'inizio come testo."""
    try:
        t = _js(v)
    except (TypeError, ValueError):
        t = str(v)
    return json.loads(t) if len(t) <= n else t[:n] + "…"


def _filtri_ok(filtri, dati):
    """I filtri di un innesco sui dati dell'evento. «uguale» è il confronto esatto di sempre."""
    for f in filtri or []:
        v = (dati or {}).get(f["campo"], "")
        if f["op"] == "uguale":
            if str(v) != str(f["valore"]):
                return False
        elif f["op"] == "diverso":
            if str(v) == str(f["valore"]):
                return False
        elif not _regola({"campo": "evento." + f["campo"], "op": f["op"], "valore": f["valore"]}, Ctx({"evento": dati or {}})):
            return False
    return True


def _etichetta_nodo(n):
    if n.get("nome"):
        return n["nome"]
    p = n.get("par") or {}
    if n["tipo"] == "azione":
        az = nucleo.AZIONI.get(p.get("azione"))
        return az["etichetta"] if az else str(p.get("azione") or "Azione")
    if n["tipo"] == "innesco":
        if p.get("genere") == "evento":
            return nucleo.INNESCHI.get(p.get("evento"), {}).get("etichetta") or str(p.get("evento") or "Evento")
        return GENERI.get(p.get("genere"), "Innesco")
    return TIPI.get(n["tipo"], n["tipo"])


def avvia(f, innesco, contatto_id, modo, evento=None, var=None, in_linea=False, secco=False, profondita=0, genitore=None,
          forza=None, grafo=None, chi=None):
    """Fa entrare un contatto (o nessuno) in un flusso. -> id dell'esecuzione, oppure None se non è entrato."""
    d, ora_ = db(), adesso()
    grafo = grafo or f["grafo"]
    imp_ = f["impostazioni"]
    scadenza = ora_
    if not secco:
        if f["stato"] != "attivo" or _fermo():
            return None
        if contatto_id and imp_["rientro"] == "uno" and una(
                "select 1 from automazioni_esecuzioni where flusso_id=? and contatto_id=? and secco=0 and stato in ('coda','in_corso','attesa') limit 1",
                (f["id"], contatto_id)):
            _conta(f["id"], innesco or 0, "gia_dentro")
            d.commit()
            return None
        if imp_["limite_minuto"]:
            n = una("select count(*) n from automazioni_esecuzioni where flusso_id=? and secco=0 and creata_ts>?", (f["id"], ora_ - 60))["n"]
            if n >= imp_["limite_minuto"]:   # troppe in un minuto: non si perde niente, si mettono in fila più avanti
                scadenza, in_linea = ora_ + 60 * (1 + (n - imp_["limite_minuto"]) // imp_["limite_minuto"]), False
                _conta(f["id"], innesco or 0, "rimandate")
    try:
        ev = json.loads(_js(evento or {}))
    except (TypeError, ValueError):
        ev = {}
    ev = _pota(ev, 32000)
    ctx = Ctx({"evento": ev if isinstance(ev, dict) else {"dati": ev}, "var": dict(var or {}), "forza": forza or {}}, contatto_id, secco, f)
    primo = _seguente(grafo, innesco, "ok") if innesco is not None else None
    presa = _presa() if in_linea else None
    eid = d.execute(
        "insert into automazioni_esecuzioni(flusso_id, versione, contatto_id, modo, innesco, stato, nodo, scadenza, contesto, profondita, genitore_id, "
        "secco, presa, presa_il, creata, creata_ts, aggiornata, chi) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (f["id"], f["versione"], contatto_id, modo, innesco, "in_corso" if in_linea else "coda", primo, None if in_linea else scadenza, ctx.fuori(),
         profondita, genitore, 1 if secco else 0, presa, ora_ if in_linea else None, _ora(ora_), ora_, _ora(ora_), chi or _chi())).lastrowid
    nodo = _mappa(grafo).get(innesco)
    if nodo:
        d.execute("insert into automazioni_passi(esecuzione_id, flusso_id, nodo, tipo, nome, n, stato, uscita, ingresso, risultato, inizio, fine, ms) "
                  "values(?,?,?,?,?,0,'ok','ok',?,?,?,?,0)",
                  (eid, f["id"], innesco, "innesco", _etichetta_nodo(nodo), _js(_pota(ctx.evento)), _js({"testo": {"evento": "è successo", "orario": "è l'ora", "data": "è il giorno",
                   "webhook": "dati ricevuti", "mano": "avviato a mano", "flusso": "chiamato da un altro flusso", "prova": "prova"}.get(modo, modo)}), _ora(ora_), _ora(ora_)))
        if not secco:
            _conta(f["id"], innesco, "entrati")
            _conta(f["id"], innesco, "completati")
    d.commit()
    if secco and grafo is not f["grafo"]:
        _GRAFI_PROVA[eid] = grafo
    if in_linea:
        _guida(eid, presa, in_linea=True)
    else:
        SVEGLIA.set()
    return eid


def _chiudi(e, stato, testo_=None):
    """Chiude un'esecuzione (finita, errore, da_rivedere) e aggiorna la riga dell'automazione nel nucleo."""
    ora_ = adesso()
    db().execute("update automazioni_esecuzioni set stato=?, finita=?, errore=?, presa=null, scadenza=null, attende=null, aggiornata=? where id=?",
                 (stato, _ora(ora_), _corto(testo_, 500) if testo_ else None, _ora(ora_), e["id"]))
    db().commit()
    _GRAFI_PROVA.pop(e["id"], None)
    _fine_tratto(e["id"])


def _riassunto(eid):
    out = []
    for p in righe("select tipo, nome, stato, risultato, errore from automazioni_passi where esecuzione_id=? and tipo<>'innesco' order by id", (eid,)):
        if p["stato"] in ("errore", "incerto"):
            out.append(f"{p['nome']}: {p['errore']}" if "non più disponibile" in (p["errore"] or "") else f"{p['nome']}: errore – {p['errore']}")
        elif p["stato"] == "attesa":
            out.append(f"{p['nome']}: in attesa")
        elif p["stato"] == "ok":
            out.append(f"{p['nome']}: {_json(p['risultato'], {}).get('testo') or 'fatto'}")
    return " | ".join(out)


def _fine_tratto(eid):
    """Alla fine di ogni tratto (fino a un'attesa o alla fine): contatore ed «ultimo esito» nella tabella del nucleo,
    così cruscotto, statistiche e vecchie rotte continuano a leggere quello che hanno sempre letto."""
    e = una("select e.id, e.secco, e.contata, f.origine_id from automazioni_esecuzioni e join automazioni_flussi f on f.id=e.flusso_id where e.id=?", (eid,))
    if not e or e["secco"] or not e["origine_id"]:
        return
    db().execute("update automazioni set eseguite=eseguite+?, ultimo_esito=? where id=?",
                 (0 if e["contata"] else 1, f"{nucleo.ora()} · " + _riassunto(eid)[:900], e["origine_id"]))
    db().execute("update automazioni_esecuzioni set contata=1 where id=?", (eid,))
    db().commit()


def _guida(eid, presa, in_linea=False):
    """Porta avanti un'esecuzione già presa (stato in_corso, con questa presa) finché si ferma: fine, errore o attesa."""
    prima = g.get("_in_automazione", 0)
    try:
        while True:
            e = una("select * from automazioni_esecuzioni where id=? and presa=? and stato='in_corso'", (eid, presa))
            if not e:
                return
            f = _flusso(e["flusso_id"])
            if not f:
                return _chiudi(e, "errore", "Il flusso è stato eliminato.")
            ora_ = adesso()
            if not e["secco"] and (_fermo() or f["stato"] != "attivo"):   # fermati tutti, o flusso tornato in bozza: resta in fila
                db().execute("update automazioni_esecuzioni set stato='coda', scadenza=?, presa=null where id=? and presa=?", (ora_, eid, presa))
                db().commit()
                return
            if not e["secco"] and ora_ - e["creata_ts"] > f["impostazioni"]["durata_giorni"] * 86400:
                return _chiudi(e, "errore", f"Tempo massimo superato: l'esecuzione era aperta da più di {f['impostazioni']['durata_giorni']} giorni.")
            grafo = _GRAFI_PROVA.get(eid) or f["grafo"]
            ctx = Ctx(_json(e["contesto"], {}), e["contatto_id"], bool(e["secco"]), f, eid)
            nid = e["nodo"]
            if nid is None and ctx.pila:        # finito il giro dentro «Per ogni elemento»: si torna al nodo del ciclo
                nid = ctx.pila[-1]["nodo"]
            if nid is None:
                return _chiudi(e, "finita")
            nodo = _mappa(grafo).get(nid)
            if not nodo:
                return _chiudi(e, "errore", f"Il passo {nid} non c'è più nel flusso: è stato tolto mentre questa esecuzione aspettava.")
            if in_linea and not e["secco"] and nodo["tipo"] in ("http", "webhook_out"):
                # chi ha generato l'evento non deve aspettare la rete: il resto lo fa lo schedulatore
                db().execute("update automazioni_esecuzioni set stato='coda', scadenza=?, presa=null, nodo=? where id=? and presa=?", (ora_, nid, eid, presa))
                db().commit()
                SVEGLIA.set()
                return _fine_tratto(eid)
            g._in_automazione = max(prima, e["profondita"] + 1)
            if not _passo(e, f, grafo, nodo, ctx, presa):
                return
    finally:
        g._in_automazione = prima


def _passo(e, f, grafo, nodo, ctx, presa):
    """Esegue un nodo e scrive com'è andata. -> True se l'esecuzione prosegue subito, False se si è fermata."""
    d, nid, tipo, eid, fid = db(), nodo["id"], nodo["tipo"], e["id"], f["id"]
    opz, secco, ora_ = nodo.get("opz") or {}, bool(e["secco"]), adesso()
    valori = list(segreti_tutti().values())
    att = _json(e["attende"], {})
    vecchio = e["passo_id"] and una("select id, stato, nodo, tentativo from automazioni_passi where id=? and esecuzione_id=?", (e["passo_id"], eid))
    ripresa = bool(vecchio and vecchio["stato"] == "attesa" and vecchio["nodo"] == nid)
    tentativo = int(ctx.tent.get(str(nid), 0)) + 1
    if ripresa:
        pid = vecchio["id"]
    else:
        ctx.n += 1
        if ctx.n > f["impostazioni"]["max_passi"]:
            _chiudi(e, "errore", f"Troppi passi in una sola esecuzione (più di {f['impostazioni']['max_passi']}): il flusso è stato fermato. "
                                 "Di solito vuol dire che un ciclo gira troppo: controlla «Per ogni elemento» e i flussi che si richiamano.")
            return False
        pid = d.execute("insert into automazioni_passi(esecuzione_id, flusso_id, nodo, tipo, nome, n, tentativo, stato, ingresso, inizio) values(?,?,?,?,?,?,?,?,?,?)",
                        (eid, fid, nid, tipo, _etichetta_nodo(nodo), ctx.n, tentativo, "in_partenza" if tipo in ESTERNI and not secco else "in_corso",
                         _js(_maschera_tutto(_pota(nodo.get("par") or {}), valori)), _ora(ora_))).lastrowid
        if not secco and tentativo == 1:
            _conta(fid, nid, "entrati")
        d.execute("update automazioni_esecuzioni set passo_id=?, nodo=?, aggiornata=? where id=? and presa=?", (pid, nid, _ora(ora_), eid, presa))
        d.commit()
    t0 = time.monotonic()

    def scrivi_passo(stato, uscita=None, ris=None, err=None, ingresso=None):
        campi, par = "stato=?, uscita=?, risultato=?, errore=?, fine=?, ms=?", [stato, uscita, _js(_maschera_tutto(ris, valori)) if ris is not None else None,
                                                                                   maschera(_corto(err, 500), valori) if err else None, _ora(), int((time.monotonic() - t0) * 1000)]
        if ingresso is not None:
            campi, par = campi + ", ingresso=?", par + [_js(_maschera_tutto(_pota(ingresso), valori))]
        d.execute(f"update automazioni_passi set {campi} where id=?", par + [pid])

    def avanti(prossimo):
        try:
            contesto = ctx.fuori()
        except Fallito as ex:
            _chiudi(e, "errore", str(ex))
            return False
        n = d.execute("update automazioni_esecuzioni set nodo=?, contesto=?, passo_id=null, attende=null, aggiornata=? where id=? and presa=?",
                      (prossimo, contesto, _ora(), eid, presa)).rowcount
        d.commit()
        return n == 1

    try:
        r = ESECUTORI[tipo](nodo, ctx, e, f, grafo, ripresa, att)
    except Exception as ex:
        incerto = isinstance(ex, Incerto)
        msg = maschera(str(ex) or type(ex).__name__, valori) if isinstance(ex, Fallito) else maschera(f"{ex}" or type(ex).__name__, valori)
        ingresso = getattr(ex, "ingresso", None)
        primo = ctx.tent.get(f"{nid}_da") or ora_
        if not secco and not incerto and not isinstance(ex, Vietato) and tentativo <= int(opz.get("ritenta") or 0) and \
                (not opz.get("tempo_max") or adesso() - primo < opz["tempo_max"]):
            pausa = int(opz.get("attesa") or 60) * 2 ** (tentativo - 1)     # attesa crescente: 1×, 2×, 4×…
            ctx.tent[str(nid)], ctx.tent[f"{nid}_da"] = tentativo, primo
            scrivi_passo("errore", None, None, f"{msg} — tentativo {tentativo}: riprovo fra {_in_parole(pausa)}", ingresso)
            _conta(fid, nid, "ritentativi")
            d.execute("update automazioni_esecuzioni set stato='attesa', scadenza=?, attende=?, contesto=?, presa=null, passo_id=null, aggiornata=? where id=? and presa=?",
                      (adesso() + pausa, _js({"ritenta": nid}), ctx.fuori(), _ora(), eid, presa))
            d.commit()
            _fine_tratto(eid)
            return False
        scrivi_passo("incerto" if incerto else "errore", None, None, msg, ingresso)
        if not secco:
            _conta(fid, nid, "errori")
        ctx.passi[str(nid)] = {"esito": "errore", "errore": _corto(msg, 300)}
        ctx.ultimo = nid
        ctx.tent.pop(str(nid), None)
        ctx.tent.pop(f"{nid}_da", None)
        politica = opz.get("se_errore") or "ferma"
        if politica == "continua":
            return avanti(_seguente(grafo, nid, "ok"))
        if politica == "ramo" and _seguente(grafo, nid, "errore") is not None:
            if not secco:
                _conta(fid, nid, "uscita:errore")
            return avanti(_seguente(grafo, nid, "errore"))
        d.execute("update automazioni_esecuzioni set contesto=?, passo_id=null where id=?", (ctx.fuori(), eid))
        _chiudi(e, "da_rivedere" if incerto else "errore", f"{_etichetta_nodo(nodo)}: {msg}")
        return False

    testo_ = _corto(r.get("testo") or "", 400)
    if "attesa" in r:       # il nodo chiede di aspettare: l'esecuzione va a dormire nel database, nessun thread resta fermo
        scrivi_passo("attesa", None, {"testo": testo_, "fino_a": _ora(r["attesa"])}, None, r.get("ingresso"))
        d.execute("update automazioni_esecuzioni set stato='attesa', scadenza=?, attende=?, contesto=?, presa=null, aggiornata=? where id=? and presa=?",
                  (r["attesa"], _js(r.get("attende") or {}), ctx.fuori(), _ora(), eid, presa))
        if not secco:
            _conta(fid, nid, "attese")
        d.commit()
        _fine_tratto(eid)
        return False
    dati = _pota(r.get("dati") or {}, 6000)
    ctx.passi[str(nid)] = {"esito": "ok", "testo": testo_, **(dati if isinstance(dati, dict) else {"dati": dati})}
    ctx.ultimo = nid
    ctx.tent.pop(str(nid), None)
    ctx.tent.pop(f"{nid}_da", None)
    if "fine" in r:
        scrivi_passo("ok", None, {"testo": testo_}, None, r.get("ingresso"))
        if not secco:
            _conta(fid, nid, "completati")
        d.execute("update automazioni_esecuzioni set contesto=?, passo_id=null where id=?", (ctx.fuori(), eid))
        _chiudi(e, r["fine"], testo_ if r["fine"] != "finita" else None)
        return False
    uscita = r.get("uscita") or "ok"
    scrivi_passo("ok", uscita, {"testo": testo_, "dati": dati}, None, r.get("ingresso"))
    if not secco:
        _conta(fid, nid, "completati")
        if uscita != "ok":
            _conta(fid, nid, "uscita:" + uscita)
    return avanti(_seguente(grafo, nid, uscita))


def _in_parole(secondi):
    secondi = int(secondi)
    if secondi < 120:
        return f"{secondi} secondi"
    if secondi < 7200:
        return f"{round(secondi / 60)} minuti"
    if secondi < 172800:
        return f"{round(secondi / 3600)} ore"
    return f"{round(secondi / 86400)} giorni"


def _quando(ts):
    d = _dt(ts)
    return f"{d.day:02d}/{d.month:02d}/{d.year} alle {d.hour:02d}:{d.minute:02d}"


# ---- gli esecutori dei nodi: f(nodo, ctx, esecuzione, flusso, grafo, ripresa, attende) -> dict(uscita|attesa|fine, testo, dati, ingresso)

def _x_azione(nodo, ctx, e, f, grafo, ripresa, att):
    p = nodo["par"]
    az = nucleo.AZIONI.get(p.get("azione"))
    if not az:
        raise Fallito("azione non più disponibile")
    par = {k: riempi(v, ctx) for k, v in (p.get("parametri") or {}).items()}
    if ctx.secco:
        dett = "; ".join(f"{d.get('etichetta') or d['nome']}: {_corto(par.get(d['nome'], ''), 80)}" for d in az["parametri"] if par.get(d["nome"]))
        prob = _problemi_azione(p)
        return dict(uscita="ok", testo=f"farebbe: {az['etichetta']}" + (f" ({dett})" if dett else "") + (f" — attenzione: {prob}" if prob else ""), ingresso=par)
    r = az["f"](ctx.contatto_id, par, dict(ctx.evento))
    ctx._c = None
    return dict(uscita="ok", testo=str(r or "fatto")[:300], ingresso=par)


def _x_se(nodo, ctx, e, f, grafo, ripresa, att):
    si = vale(nodo["par"].get("condizioni"), ctx)
    return dict(uscita="si" if si else "no", testo="sì: la condizione è vera" if si else "no: la condizione non è vera", ingresso=_cosa_guarda(nodo["par"].get("condizioni"), ctx))


def _cosa_guarda(cond, ctx):
    out = {}
    for r in (cond or {}).get("regole") or []:
        if "regole" in r:
            out.update(_cosa_guarda(r, ctx))
        else:
            out[r["campo"]] = _pota(ctx.valore(r["campo"]), 300)
    return out


def _x_scelta(nodo, ctx, e, f, grafo, ripresa, att):
    for i, r in enumerate(nodo["par"].get("rami") or []):
        if vale(r.get("condizioni"), ctx):
            return dict(uscita=f"r{i}", testo=f"ramo «{r['nome']}»")
    return dict(uscita="altrimenti", testo="nessun ramo corrisponde: altrimenti")


def _x_ab(nodo, ctx, e, f, grafo, ripresa, att):
    rami = nodo["par"].get("rami") or []
    forzato = ctx.forza.get(str(nodo["id"]))
    if forzato in [f"r{i}" for i in range(len(rami))]:
        return dict(uscita=forzato, testo=f"ramo «{rami[int(forzato[1:])]['nome']}» (scelto per la prova)")
    x, somma = CASO[0]() * 100, 0
    for i, r in enumerate(rami):
        somma += r["percento"]
        if x < somma:
            return dict(uscita=f"r{i}", testo=f"ramo «{r['nome']}» ({r['percento']}%)")
    return dict(uscita=f"r{max(0, len(rami) - 1)}", testo="ultimo ramo")


def _x_attendi(nodo, ctx, e, f, grafo, ripresa, att):
    p, ora_ = nodo["par"], adesso()
    modo = p.get("modo") or "durata"
    if modo == "evento":
        nome_ev = nucleo.INNESCHI.get(p.get("evento"), {}).get("etichetta") or p.get("evento")
        if ripresa:
            if att.get("arrivato"):
                return dict(uscita="successo", testo=f"è successo: {nome_ev}", dati={"evento": att.get("dati") or {}})
            return dict(uscita="scaduto", testo="tempo scaduto: non è successo")
        scad = ora_ + _durata(p.get("scad_quanto"), p.get("scad_unita"))
        if ctx.secco:
            u = ctx.forza.get(str(nodo["id"])) or ctx.forza.get("attese") or "successo"
            u = u if u in ("successo", "scaduto") else "successo"
            return dict(uscita=u, testo=f"aspetterebbe «{nome_ev}» fino al {_quando(scad)}; in prova si prosegue dal ramo «{'è successo' if u == 'successo' else 'tempo scaduto'}»")
        if not ctx.contatto_id:
            raise Fallito("per aspettare un evento serve un contatto, e questa esecuzione non ne ha")
        filtri = [{**x, "valore": riempi(x["valore"], ctx)} for x in p.get("filtri") or []]   # i segnaposto si fissano adesso
        return dict(attesa=scad, attende={"evento": p.get("evento"), "filtri": filtri, "nodo": nodo["id"]},
                    testo=f"aspetta «{nome_ev}» fino al {_quando(scad)}")
    if ripresa:
        return dict(uscita="ok", testo="attesa finita")
    if modo == "durata":
        ts = ora_ + _durata(p.get("quanto"), p.get("unita"))
    elif modo == "fino_a":
        ts = _data_ora_ts(riempi(p.get("quando"), ctx))
        if ts is None:
            raise Fallito(f"«{_corto(riempi(p.get('quando'), ctx), 40)}» non è una data: scrivila come 2026-12-31 oppure 2026-12-31T09:00")
    else:
        ts = prossima_fascia(p, ora_)
    if ts <= ora_:
        return dict(uscita="ok", testo="nessuna attesa: il momento è già arrivato")
    if ctx.secco:
        return dict(uscita="ok", testo=f"aspetterebbe fino al {_quando(ts)} ({_in_parole(ts - ora_)}); in prova si prosegue subito")
    return dict(attesa=ts, attende={"fino": ts}, testo=f"in attesa fino al {_quando(ts)}")


def _x_obiettivo(nodo, ctx, e, f, grafo, ripresa, att):
    if att.get("obiettivo") == nodo["id"]:
        if nodo["par"].get("poi") == "esci":
            return dict(fine="finita", testo="obiettivo raggiunto: la persona esce dal flusso")
        return dict(uscita="ok", testo="obiettivo raggiunto: si riparte da qui", dati={"evento": att.get("dati") or {}})
    return dict(uscita="ok", testo="obiettivo non ancora raggiunto: si prosegue")


def _x_variabile(nodo, ctx, e, f, grafo, ripresa, att):
    v = riempi(nodo["par"].get("valore"), ctx)
    ctx.metti(nodo["par"].get("nome"), v)
    return dict(uscita="ok", testo=f"{nodo['par'].get('nome')} = {_corto(v, 120)}", dati={"valore": _corto(v, 2000)})


def _x_calcola(nodo, ctx, e, f, grafo, ripresa, att):
    v = calcola(nodo["par"].get("espressione"), ctx)
    if isinstance(v, float) and v == int(v) and abs(v) < 1e15:
        v = int(v)
    ctx.metti(nodo["par"].get("nome"), v)
    return dict(uscita="ok", testo=f"{nodo['par'].get('nome')} = {_corto(_in_testo(v), 120)}", dati={"valore": _pota(v, 2000)})


def _x_testo(nodo, ctx, e, f, grafo, ripresa, att):
    v = riempi(nodo["par"].get("modello"), ctx)
    ctx.metti(nodo["par"].get("nome"), v)
    return dict(uscita="ok", testo=f"{nodo['par'].get('nome')} = {_corto(v, 120)}", dati={"valore": _corto(v, 2000)})


def _riempi_json(v, ctx, seg, usati):
    if isinstance(v, str):
        return riempi(v, ctx, seg, usati)
    if isinstance(v, dict):
        return {str(k): _riempi_json(x, ctx, seg, usati) for k, x in v.items()}
    if isinstance(v, list):
        return [_riempi_json(x, ctx, seg, usati) for x in v]
    return v


def _manda(metodo, url, intest, corpo, timeout, valori, visibile):
    """La chiamata vera, con gli errori divisi in «non è partita» (si può ritentare) e «non si sa» (non si ritenta da soli)."""
    try:
        r = chiama_http(metodo, url, intest, corpo, timeout)
    except Vietato as ex:
        ex.ingresso = visibile
        raise
    except Fallito as ex:
        nuovo = Incerto(str(ex) + ": non si sa se la richiesta è arrivata, quindi non viene ripetuta da sola") if "tempo scaduto" in str(ex) else Fallito(str(ex))
        nuovo.ingresso = visibile
        raise nuovo
    r["corpo"] = maschera(r["corpo"], valori)
    return r


def _x_http(nodo, ctx, e, f, grafo, ripresa, att):
    p, seg, usati = nodo["par"], segreti_tutti(), set()
    metodo = p.get("metodo") or "GET"
    url = riempi(p.get("url"), ctx, seg, usati)
    intest = {h["nome"]: re.sub(r"[\r\n]+", " ", riempi(h["valore"], ctx, seg, usati)) for h in p.get("intestazioni") or []}
    corpo = None
    if metodo != "GET" and p.get("corpo"):
        if p.get("tipo_corpo") == "testo":
            corpo = riempi(p["corpo"], ctx, seg, usati)
            intest.setdefault("Content-Type", "text/plain; charset=utf-8")
        else:
            corpo = _js(_riempi_json(json.loads(p["corpo"]), ctx, seg, usati))
            intest.setdefault("Content-Type", "application/json; charset=utf-8")
    valori = [seg[k] for k in usati]
    visibile = {"metodo": metodo, "url": maschera(url, valori), "intestazioni": {k: maschera(v, valori) for k, v in intest.items()},
                "corpo": maschera(_corto(corpo or "", 4000), valori)}
    if ctx.secco and not ctx.forza.get("http_vero"):
        nota = ""
        try:
            controlla_url(url, risolvi=False)
        except Vietato as ex:
            nota = f" — attenzione: {ex}"
        return dict(uscita="ok", testo=f"farebbe: {metodo} {_corto(visibile['url'], 120)} (in prova la richiesta non parte){nota}", ingresso=visibile)
    r = _manda(metodo, url, intest, corpo.encode("utf-8") if corpo is not None else None, int(p.get("timeout") or 10), valori, visibile)
    dati = {"stato": r["stato"], "corpo": _corto(r["corpo"], 4000), "troncato": bool(r["troncato"])}
    js = None
    try:
        js = json.loads(r["corpo"])
        dati["json"] = _pota(js, 4000)
    except ValueError:
        pass
    for s in p.get("salva") or []:
        perc = s["percorso"].strip()
        dentro = perc[5:] if perc.startswith("json.") else "" if perc == "json" else perc     # «json.id» e «id» sono la stessa cosa
        v = r["stato"] if perc == "stato" else r["corpo"][:20000] if perc in ("", "corpo") else _scendi(js, [x for x in dentro.split(".") if x]) if js is not None else None
        # se il server rimanda indietro una credenziale, nelle variabili (e quindi nella cronologia) non ci finisce
        ctx.metti(s["variabile"], _maschera_tutto(_pota(v, 8000) if isinstance(v, (dict, list)) else v, valori))
    if p.get("errore_stato", True) and r["stato"] >= 400:
        ex = Fallito(f"il server ha risposto {r['stato']}")
        ex.ingresso = visibile
        raise ex
    return dict(uscita="ok", testo=f"risposta {r['stato']}" + (" (tagliata a 1 MB)" if r["troncato"] else ""), dati=dati, ingresso=visibile)


def _x_webhook_out(nodo, ctx, e, f, grafo, ripresa, att):
    p, seg, usati = nodo["par"], segreti_tutti(), set()
    url = riempi(p.get("url"), ctx, seg, usati)
    corpo = _js({c["nome"]: riempi(c["valore"], ctx, seg, usati) for c in p.get("campi") or []})
    intest = {"Content-Type": "application/json; charset=utf-8"}
    valori = [seg[k] for k in usati]
    if p.get("segreto"):
        if p["segreto"] not in seg:
            raise Fallito(f"la credenziale «{p['segreto']}» non è nella cassaforte")
        intest["X-Sede-Firma"] = "sha256=" + hmac.new(seg[p["segreto"]].encode(), corpo.encode("utf-8"), hashlib.sha256).hexdigest()
        valori.append(seg[p["segreto"]])
    visibile = {"metodo": "POST", "url": maschera(url, valori), "corpo": maschera(_corto(corpo, 4000), valori), "firmato": bool(p.get("segreto"))}
    if ctx.secco and not ctx.forza.get("http_vero"):
        nota = ""
        try:
            controlla_url(url, risolvi=False)
        except Vietato as ex:
            nota = f" — attenzione: {ex}"
        return dict(uscita="ok", testo=f"farebbe: POST {_corto(visibile['url'], 120)} con {len(p.get('campi') or [])} campi (in prova non parte){nota}", ingresso=visibile)
    r = _manda("POST", url, intest, corpo.encode("utf-8"), 10, valori, visibile)
    if r["stato"] >= 400:
        ex = Fallito(f"il server ha risposto {r['stato']}")
        ex.ingresso = visibile
        raise ex
    return dict(uscita="ok", testo=f"consegnato (risposta {r['stato']})", dati={"stato": r["stato"]}, ingresso=visibile)


def _x_per_ogni(nodo, ctx, e, f, grafo, ripresa, att):
    p, nid = nodo["par"], nodo["id"]
    var = p.get("variabile") or "elemento"
    cima = ctx.pila[-1] if ctx.pila and ctx.pila[-1].get("nodo") == nid else None
    if cima is None:
        sorgente = (p.get("lista") or "").strip()
        v = ctx.valore(sorgente) if _PERCORSO.fullmatch(sorgente) else None
        if v is None:
            t = riempi(sorgente, ctx).strip()
            try:
                v = json.loads(t) if t[:1] == "[" else None
            except ValueError:
                v = None
            if v is None:
                v = [x.strip() for x in re.split(r"[\n,;]", t) if x.strip()]
        if isinstance(v, dict):
            v = list(v.values())
        if not isinstance(v, list):
            v = [v]
        tetto = int(p.get("tetto") or 50)
        elementi = [_pota(x, 2000) for x in v[:tetto]]
        if len(ctx.pila) >= 3:
            raise Fallito("troppi cicli uno dentro l'altro (al massimo 3)")
        if not elementi:
            return dict(uscita="fine", testo="elenco vuoto: niente da ripetere")
        ctx.pila.append({"nodo": nid, "i": 0, "el": elementi, "tot": len(v)})
        ctx.metti(var, elementi[0])
        ctx.metti(var + "_n", 1)
        return dict(uscita="ogni", testo=f"elemento 1 di {len(elementi)}" + (f" (erano {len(v)}: tetto a {tetto})" if len(v) > tetto else ""), dati={"elemento": elementi[0]})
    cima["i"] += 1
    if cima["i"] < len(cima["el"]):
        ctx.metti(var, cima["el"][cima["i"]])
        ctx.metti(var + "_n", cima["i"] + 1)
        return dict(uscita="ogni", testo=f"elemento {cima['i'] + 1} di {len(cima['el'])}", dati={"elemento": cima["el"][cima["i"]]})
    ctx.pila.pop()
    return dict(uscita="fine", testo=f"finito: {len(cima['el'])} elementi" + (f" su {cima['tot']} (tetto raggiunto)" if cima.get("tot", 0) > len(cima["el"]) else ""))


def _x_vai_flusso(nodo, ctx, e, f, grafo, ripresa, att):
    altro = _flusso(nodo["par"].get("flusso"))
    if not altro:
        raise Fallito("il flusso da chiamare non c'è più")
    inn = next((n for n in altro["grafo"]["nodi"] if n["tipo"] == "innesco" and n["par"].get("genere") == "da_flusso"), None)
    if not inn:
        raise Fallito(f"il flusso «{altro['nome']}» non ha l'innesco «Chiamata da un altro flusso»")
    if e["profondita"] + 1 > MAX_PROFONDITA:
        raise Fallito(f"troppi flussi uno dentro l'altro (più di {MAX_PROFONDITA}): c'è un giro di flussi che si richiamano")
    if ctx.secco:
        return dict(uscita="ok", testo=f"farebbe partire il flusso «{altro['nome']}»" + ("" if altro["stato"] == "attivo" else " (che ora è in bozza: non partirebbe)"))
    if altro["stato"] != "attivo":
        raise Fallito(f"il flusso «{altro['nome']}» è in bozza: attivalo perché possa essere chiamato")
    nuovo = avvia(altro, inn["id"], ctx.contatto_id, "flusso", evento=dict(ctx.evento), var=dict(ctx.var) if nodo["par"].get("passa", True) else None,
                  profondita=e["profondita"] + 1, genitore=e["id"])
    return dict(uscita="ok", testo=f"avviato «{altro['nome']}»" if nuovo else f"«{altro['nome']}» non è partito: la persona è già dentro",
                dati={"esecuzione": nuovo})


def _x_fine_errore(nodo, ctx, e, f, grafo, ripresa, att):
    return dict(fine="errore", testo=riempi(nodo["par"].get("messaggio"), ctx) or "Fine con errore")


def _x_notifica_team(nodo, ctx, e, f, grafo, ripresa, att):
    titolo, corpo = riempi(nodo["par"].get("titolo"), ctx), riempi(nodo["par"].get("testo"), ctx)
    if ctx.secco:
        return dict(uscita="ok", testo=f"farebbe: notifica al team «{_corto(titolo, 80)}»", ingresso={"titolo": titolo, "testo": corpo})
    m = _modulo("notifiche")
    if not m or not hasattr(m, "notifica"):
        raise Fallito("le notifiche non sono disponibili su questa piattaforma")
    vista = f"contatti/{ctx.contatto_id}" if ctx.contatto_id else "automazioni"
    n = sum(1 for u in righe("select id from utenti where attivo=1 and ruolo in ('admin','team') order by id limit 200")
            if m.notifica(u["id"], titolo, corpo, vista, "avviso"))
    return dict(uscita="ok", testo=f"notifica mandata a {n} {'persona' if n == 1 else 'persone'} del team", ingresso={"titolo": titolo, "testo": corpo}, dati={"quanti": n})


def _x_nota(nodo, ctx, e, f, grafo, ripresa, att):
    t = riempi(nodo["par"].get("testo"), ctx).strip()[:4000]
    if ctx.secco:
        return dict(uscita="ok", testo=f"farebbe: nota sul contatto «{_corto(t, 80)}»", ingresso={"testo": t})
    if not ctx.contatto_id or not una("select 1 from contatti where id=?", (ctx.contatto_id,)):
        raise Fallito("non c'è un contatto su cui scrivere la nota")
    if not _tabella("contatti_note"):
        raise Fallito("le note dei contatti non sono disponibili su questa piattaforma")
    if not t:
        raise Fallito("la nota è vuota")
    db().execute("insert into contatti_note(contatto_id, autore_id, autore, testo, creata) values(?,?,?,?,?)",
                 (ctx.contatto_id, None, f"Automazione «{_corto(f['nome'], 60)}»", t, nucleo.ora()))
    db().commit()
    return dict(uscita="ok", testo="nota scritta", ingresso={"testo": t})


ESECUTORI = {"azione": _x_azione, "se": _x_se, "scelta": _x_scelta, "ab": _x_ab, "attendi": _x_attendi, "obiettivo": _x_obiettivo,
             "variabile": _x_variabile, "calcola": _x_calcola, "testo": _x_testo, "http": _x_http, "webhook_out": _x_webhook_out,
             "per_ogni": _x_per_ogni, "unisci": lambda *a: dict(uscita="ok", testo="i rami si riuniscono qui"),
             "vai_flusso": _x_vai_flusso, "fine": lambda *a: dict(fine="finita", testo="fine del flusso"), "fine_errore": _x_fine_errore,
             "notifica_team": _x_notifica_team, "nota": _x_nota,
             "innesco": lambda *a: dict(uscita="ok", testo="innesco")}


# ---- chi fa partire i flussi: eventi dei moduli, orari, date

def _motore(nome, contatto_id, dati):
    """Chiamato dal nucleo dopo ogni evento (al posto del vecchio giro sulla tabella `automazioni`)."""
    try:
        _allinea()
        if _fermo():
            return
        for r in righe("select i.flusso_id, i.nodo from automazioni_inneschi i join automazioni_flussi f on f.id=i.flusso_id "
                       "where f.stato='attivo' and i.genere='evento' and i.chiave=? order by i.flusso_id, i.nodo", (nome,)):
            f = _flusso(r["flusso_id"])
            nodo = f and _mappa(f["grafo"]).get(r["nodo"])
            if not nodo or not _filtri_ok(nodo["par"].get("filtri"), dati):
                continue
            try:
                avvia(f, nodo["id"], contatto_id, "evento", evento=dati, in_linea=True, profondita=g.get("_in_automazione", 0))
            except Exception as ex:   # un flusso che si rompe non deve fermare chi ha generato l'evento, né gli altri flussi
                _nota_errore(f"flusso «{f['nome']}»", ex)
    except Exception as ex:
        _nota_errore("motore dei flussi", ex)


def _nota_errore(dove, ex):
    try:
        db().rollback()
        registro("automazioni: errore imprevisto", maschera(f"{dove}: {type(ex).__name__}: {ex}", segreti_tutti().values())[:400], "sistema")
    except Exception:
        pass


nucleo.MOTORE[:] = [_motore]


@nucleo.ascolta
def _ascolto(nome, contatto_id, dati):
    """Dopo ogni evento: sveglia chi aspettava proprio questo evento e fa saltare all'obiettivo chi l'ha raggiunto.
    Qui si segna soltanto; il passo successivo lo fa lo schedulatore."""
    if not contatto_id:
        return
    rr = righe("select id, flusso_id, attende, contesto, passo_id, nodo from automazioni_esecuzioni where contatto_id=? and stato='attesa' and secco=0", (contatto_id,))
    if not rr:
        return
    d, ora_, flussi, mosso = db(), adesso(), {}, False
    for e in rr:
        att = _json(e["attende"], {})
        if att.get("evento") == nome and not att.get("arrivato") and _filtri_ok(att.get("filtri"), dati):
            att.update(arrivato=True, dati=_pota(json.loads(_js(dati or {})), 2000))
            mosso = d.execute("update automazioni_esecuzioni set scadenza=?, attende=? where id=? and stato='attesa'", (ora_, _js(att), e["id"])).rowcount or mosso
            continue
        if e["flusso_id"] not in flussi:
            flussi[e["flusso_id"]] = _flusso(e["flusso_id"])
        f = flussi[e["flusso_id"]]
        fatti = _json(e["contesto"], {}).get("passi") or {}
        for n in (f or {}).get("grafo", {}).get("nodi", []):
            if n["tipo"] == "obiettivo" and n["par"].get("evento") == nome and n["id"] != e["nodo"] and str(n["id"]) not in fatti \
                    and _filtri_ok(n["par"].get("filtri"), dati):
                if d.execute("update automazioni_esecuzioni set scadenza=?, nodo=?, passo_id=null, attende=? where id=? and stato='attesa'",
                             (ora_, n["id"], _js({"obiettivo": n["id"], "dati": _pota(json.loads(_js(dati or {})), 2000)}), e["id"])).rowcount:
                    if e["passo_id"]:
                        d.execute("update automazioni_passi set stato='saltato', fine=?, errore=? where id=? and stato='attesa'",
                                  (_ora(ora_), "attesa interrotta: la persona ha raggiunto l'obiettivo", e["passo_id"]))
                    _conta(f["id"], n["id"], "raggiunti")
                    mosso = True
                break
    d.commit()
    if mosso:
        SVEGLIA.set()


def _scatta(f, nodo, previsto):
    """Un innesco a orario o a data è scattato: fa entrare chi deve entrare."""
    p = nodo["par"]
    quando = _ora(previsto)
    if p["genere"] == "orario":
        if p.get("per") == "nessuno":
            avvia(f, nodo["id"], None, "orario", evento={"orario": quando}, chi="orario")
            return 1
        try:
            ids = _ids_etichetta(p.get("etichetta")) if p.get("per") == "etichetta" else _ids_elenco(p.get("elenco")) if p.get("per") == "elenco" else \
                [r["id"] for r in righe("select id from contatti order by id limit ?", (MAX_AVVII + 1,))]
        except Fallito as ex:
            registro("automazioni: orario non partito", f"{f['nome']}: {ex}", "sistema")
            return 0
        for cid in ids[:MAX_AVVII]:
            avvia(f, nodo["id"], cid, "orario", evento={"orario": quando}, chi="orario")
        if len(ids) > MAX_AVVII:
            registro("automazioni: troppi contatti", f"{f['nome']}: partiti i primi {MAX_AVVII}", "sistema")
        return min(len(ids), MAX_AVVII)
    giorno = _dt(previsto).date()
    partiti = 0
    for cid, extra, dati in _righe_data(p.get("sorgente") or "", giorno - timedelta(days=int(p.get("giorni") or 0)), bool(p.get("annuale")))[:MAX_AVVII]:
        chiave = f"{cid or 0}|{extra}|{giorno.isoformat()}"
        if db().execute("insert or ignore into automazioni_fatte(flusso_id, nodo, chiave, quando) values(?,?,?,?)", (f["id"], nodo["id"], chiave, quando)).rowcount != 1:
            continue    # già fatto per questa persona in questo giorno: mai due volte
        db().commit()
        avvia(f, nodo["id"], cid, "data", evento={**dati, "giorni": int(p.get("giorni") or 0)}, chi="data")
        partiti += 1
    db().commit()
    return partiti


def _recupera():
    """Dopo un riavvio: le esecuzioni rimaste «in corso» da un processo che non c'è più. Un passo già scritto come fatto
    non si rifà (il puntatore era già avanti); un passo che stava mandando qualcosa fuori resta «incerto» e aspetta una persona."""
    if SCHEDULATORE["recuperato"] == BOOT[0]:
        return 0
    with _L:
        if SCHEDULATORE["recuperato"] == BOOT[0]:
            return 0
        SCHEDULATORE["recuperato"] = BOOT[0]
    d, ora_, n = db(), adesso(), 0
    for e in righe("select id, passo_id from automazioni_esecuzioni where stato='in_corso' and (presa is null or presa not like ?)", (BOOT[0] + ":%",)):
        p = e["passo_id"] and una("select id, stato from automazioni_passi where id=?", (e["passo_id"],))
        if p and p["stato"] == "in_partenza":
            msg = "Il server si è fermato proprio mentre questo passo partiva: non si sa se è stato fatto, quindi non viene ripetuto da solo."
            d.execute("update automazioni_passi set stato='incerto', errore=?, fine=? where id=?", (msg, _ora(ora_), p["id"]))
            d.execute("update automazioni_esecuzioni set stato='da_rivedere', errore=?, presa=null, scadenza=null, aggiornata=? where id=? and stato='in_corso'",
                      (msg, _ora(ora_), e["id"]))
        else:
            if p and p["stato"] == "in_corso":
                d.execute("update automazioni_passi set stato='interrotto', errore='interrotto da un riavvio: viene rifatto', fine=? where id=?", (_ora(ora_), p["id"]))
            d.execute("update automazioni_esecuzioni set stato='coda', scadenza=?, presa=null, passo_id=null, aggiornata=? where id=? and stato='in_corso'",
                      (ora_, _ora(ora_), e["id"]))
        n += 1
    d.commit()
    return n


def giro(massimo=300):
    """Un passaggio dello schedulatore: inneschi a orario scaduti, poi le esecuzioni in fila o in attesa arrivate a scadenza.
    Sicuro con più thread: ogni cosa viene «presa» con un update condizionato, e solo chi la prende la esegue."""
    d = db()
    recuperate = _recupera()
    if _fermo():
        return dict(fermo=True, eseguite=0, scattati=0, recuperate=recuperate)
    ora_, scattati, eseguite, visti = adesso(), 0, 0, set()
    for r in righe("select i.flusso_id, i.nodo, i.prossimo from automazioni_inneschi i join automazioni_flussi f on f.id=i.flusso_id "
                   "where f.stato='attivo' and i.genere in ('orario','data') and i.prossimo is not null and i.prossimo<=? order by i.prossimo", (ora_,)):
        f = _flusso(r["flusso_id"])
        nodo = f and _mappa(f["grafo"]).get(r["nodo"])
        if not nodo:
            continue
        par = nodo["par"] if nodo["par"]["genere"] == "orario" else {"ogni": "giorno", "ora": nodo["par"].get("ora")}
        preso = d.execute("update automazioni_inneschi set prossimo=? where flusso_id=? and nodo=? and prossimo=?",
                          (prossimo_orario(par, ora_), r["flusso_id"], r["nodo"], r["prossimo"])).rowcount
        d.commit()
        if preso != 1:
            continue
        if ora_ - r["prossimo"] > TOLLERANZA_ORARIO:
            registro("automazioni: orario saltato", f"{f['nome']}: il server era spento all'ora prevista ({_ora(r['prossimo'])})", "sistema")
            continue
        try:
            scattati += _scatta(f, nodo, r["prossimo"])
        except Exception as ex:
            _nota_errore(f"orario di «{f['nome']}»", ex)
    while eseguite < massimo:
        rr = [r for r in righe("select e.id, e.stato, e.scadenza from automazioni_esecuzioni e join automazioni_flussi f on f.id=e.flusso_id "
                               "where e.stato in ('coda','attesa') and e.scadenza is not null and e.scadenza<=? and f.stato='attivo' "
                               "order by e.scadenza, e.id limit 60", (adesso(),)) if r["id"] not in visti]
        if not rr:
            break
        for r in rr:
            visti.add(r["id"])
            presa = _presa()
            preso = d.execute("update automazioni_esecuzioni set stato='in_corso', presa=?, presa_il=? where id=? and stato=? and scadenza=?",
                              (presa, adesso(), r["id"], r["stato"], r["scadenza"])).rowcount
            d.commit()
            if preso != 1:
                continue        # l'ha presa un altro thread
            try:
                _guida(r["id"], presa)
            except Exception as ex:
                _nota_errore(f"esecuzione {r['id']}", ex)
                d.execute("update automazioni_esecuzioni set stato='errore', errore=?, presa=null, finita=? where id=? and presa=?",
                          ("Errore imprevisto del motore: guarda il registro delle impostazioni.", _ora(), r["id"], presa))
                d.commit()
            eseguite += 1
    if time.time() - SCHEDULATORE["pulizia"] > 3600:
        SCHEDULATORE["pulizia"] = time.time()
        _pulizia()
    return dict(fermo=False, eseguite=eseguite, scattati=scattati, recuperate=recuperate)


def _pulizia():
    """La cronologia non cresce all'infinito: le esecuzioni chiuse da più di 120 giorni se ne vanno (i numeri per nodo restano)."""
    d, limite = db(), adesso() - 120 * 86400
    d.execute("delete from automazioni_passi where esecuzione_id in (select id from automazioni_esecuzioni where stato not in ('coda','in_corso','attesa') and creata_ts<?)", (limite,))
    d.execute("delete from automazioni_esecuzioni where stato not in ('coda','in_corso','attesa') and creata_ts<?", (limite,))
    d.execute("delete from automazioni_passi where esecuzione_id in (select id from automazioni_esecuzioni where secco=1 and creata_ts<?)", (adesso() - 7 * 86400,))
    d.execute("delete from automazioni_esecuzioni where secco=1 and creata_ts<?", (adesso() - 7 * 86400,))
    d.execute("delete from automazioni_fatte where quando<?", (_ora(adesso() - 400 * 86400),))
    d.commit()


def _ciclo():
    while True:
        SVEGLIA.wait(30)
        SVEGLIA.clear()
        if not SCHEDULATORE["acceso"]:
            continue
        try:
            with app.app_context():
                giro()
        except Exception:
            time.sleep(5)


@bp.before_app_request
def _accendi_schedulatore():
    if SCHEDULATORE["partito"] or not SCHEDULATORE["acceso"]:
        return
    with _L:
        if SCHEDULATORE["partito"]:
            return
        SCHEDULATORE["partito"] = True
    threading.Thread(target=_ciclo, daemon=True, name="automazioni-schedulatore").start()
    SVEGLIA.set()


# ---------------------------------------------------------------- flussi: scrittura, indice degli inneschi, riga gemella nel nucleo
#
# Ogni flusso ha una riga gemella nella tabella `automazioni` del nucleo (origine_id): è quella che leggono il cruscotto,
# le statistiche, la guida e le vecchie rotte. Vale anche al contrario: una riga scritta lì da un altro modulo o dalle
# vecchie rotte diventa un flusso equivalente (_allinea), una volta sola, senza perdere contatore, esito e accensione.

def _impronta(a):
    return hashlib.sha1(_js([a["nome"], a["innesco"], a["condizione"] or "", a["azioni"], int(a["attiva"] or 0)]).encode()).hexdigest()


def _indicizza(fid):
    """Riscrive l'indice degli inneschi del flusso: serve a trovare in fretta chi parte con un evento o a un'ora."""
    d = db()
    vecchi = {r["nodo"]: r for r in righe("select * from automazioni_inneschi where flusso_id=?", (fid,))}
    d.execute("delete from automazioni_inneschi where flusso_id=?", (fid,))
    f = _flusso(fid)
    if not f or f["stato"] != "attivo":
        return
    for n in f["grafo"]["nodi"]:
        if n["tipo"] != "innesco":
            continue
        p, chiave, prossimo = n["par"], "", None
        if p["genere"] == "evento":
            chiave = p.get("evento") or ""
        elif p["genere"] in ("orario", "data"):
            chiave = hashlib.sha1(_js(p).encode()).hexdigest()[:16]
            v = vecchi.get(n["id"])
            prossimo = v["prossimo"] if v and v["chiave"] == chiave and v["prossimo"] else \
                prossimo_orario(p if p["genere"] == "orario" else {"ogni": "giorno", "ora": p.get("ora")}, adesso())
        d.execute("insert into automazioni_inneschi(flusso_id, nodo, genere, chiave, prossimo) values(?,?,?,?,?)", (fid, n["id"], p["genere"], chiave, prossimo))


def _allinea_ganci(fid):
    d = db()
    f = _flusso(fid)
    vivi = [n["id"] for n in (f["grafo"]["nodi"] if f else []) if n["tipo"] == "innesco" and n["par"].get("genere") == "webhook"]
    for r in righe("select id, nodo from automazioni_ganci where flusso_id=?", (fid,)):
        if r["nodo"] not in vivi:
            d.execute("delete from automazioni_ganci where id=?", (r["id"],))
    for nid in vivi:
        d.execute("insert or ignore into automazioni_ganci(flusso_id, nodo, token, creato) values(?,?,?,?)", (fid, nid, secrets.token_urlsafe(32), _ora()))


def _ombra(fid):
    """Scrive (o aggiorna) la riga gemella del flusso nella tabella del nucleo."""
    d = db()
    f = _flusso(fid)
    if not f:
        return
    s = _semplice(f["grafo"])
    primo = next((n["par"].get("evento") for n in f["grafo"]["nodi"] if n["tipo"] == "innesco" and n["par"].get("genere") == "evento"), None)
    valori = (f["nome"], s["innesco"] if s else (primo or "flusso"), _js(s["condizione"]) if s else "{}", _js(s["azioni"]) if s else "[]",
              1 if f["stato"] == "attivo" else 0)
    oid = f["origine_id"]
    if oid and una("select 1 from automazioni where id=?", (oid,)):
        d.execute("update automazioni set nome=?, innesco=?, condizione=?, azioni=?, attiva=? where id=?", valori + (oid,))
    else:
        oid = d.execute("insert into automazioni(nome, innesco, condizione, azioni, attiva, creata) values(?,?,?,?,?,?)", valori + (nucleo.ora(),)).lastrowid
    a = una("select * from automazioni where id=?", (oid,))
    d.execute("update automazioni_flussi set origine_id=?, impronta=?, semplice=? where id=?", (oid, _impronta(a), 1 if s else 0, fid))


def _scrivi_flusso(fid, nome, grafo, imp_=None, note=None, cartella=None, stato=None, nota_versione="", origine=None, chi=None):
    """Crea o aggiorna un flusso, tiene la cronologia delle versioni, l'indice degli inneschi e la riga gemella. -> id"""
    d, ora_, chi = db(), _ora(), chi or _chi()
    gj = _js(grafo)
    if fid is None:
        fid = d.execute("insert into automazioni_flussi(nome, stato, cartella, note, grafo, impostazioni, versione, origine_id, creato, aggiornato, creato_da, aggiornato_da) "
                        "values(?,?,?,?,?,?,1,?,?,?,?,?)", (nome, stato or "bozza", cartella or "", note or "", gj, _js(imp_ or {}), origine, ora_, ora_, chi, chi)).lastrowid
        d.execute("insert into automazioni_versioni(flusso_id, n, nome, grafo, impostazioni, quando, chi, nota) values(?,1,?,?,?,?,?,?)",
                  (fid, nome, gj, _js(imp_ or {}), ora_, chi, nota_versione or "Prima versione"))
    else:
        v = una("select * from automazioni_flussi where id=?", (fid,))
        ij = _js(imp_) if imp_ is not None else v["impostazioni"]
        cambiato = v["grafo"] != gj or ij != v["impostazioni"] or nome != v["nome"]
        n = v["versione"] + (1 if cambiato else 0)
        d.execute("update automazioni_flussi set nome=?, grafo=?, impostazioni=?, note=?, cartella=?, stato=?, versione=?, aggiornato=?, aggiornato_da=? where id=?",
                  (nome, gj, ij, v["note"] if note is None else note, v["cartella"] if cartella is None else cartella, stato or v["stato"], n, ora_, chi, fid))
        if cambiato:
            d.execute("insert into automazioni_versioni(flusso_id, n, nome, grafo, impostazioni, quando, chi, nota) values(?,?,?,?,?,?,?,?)",
                      (fid, n, nome, gj, ij, ora_, chi, _corto(nota_versione, 120)))
            d.execute("delete from automazioni_versioni where flusso_id=? and n<=?", (fid, n - MAX_VERSIONI))
    _ombra(fid)
    _indicizza(fid)
    _allinea_ganci(fid)
    d.commit()
    return fid


def _allinea():
    """Tiene insieme la tabella del nucleo e i flussi. Idempotente: si può chiamare quante volte si vuole.
    - una riga nuova nella tabella del nucleo diventa un flusso equivalente (stesso stato acceso/spento);
    - una riga cambiata da fuori (vecchie rotte, un altro modulo) aggiorna il suo flusso;
    - un flusso rimasto senza riga la riottiene."""
    d, toccati = db(), 0
    for a in righe("select a.*, f.id fid, f.impronta, f.semplice, f.grafo, f.stato fstato, f.nome fnome from automazioni a "
                   "left join automazioni_flussi f on f.origine_id=a.id order by a.id"):
        imp_ = _impronta(a)
        if a["fid"] is not None and a["impronta"] == imp_:
            continue
        toccati += 1
        stato = "attivo" if a["attiva"] else "bozza"
        grafo = _da_semplice(a["innesco"], _json(a["condizione"], {}), _json(a["azioni"], []))
        if a["fid"] is None:
            fid = d.execute("insert into automazioni_flussi(nome, stato, grafo, impostazioni, versione, origine_id, impronta, semplice, creato, aggiornato, creato_da, aggiornato_da) "
                            "values(?,?,?,?,1,?,?,1,?,?,?,?)", (a["nome"], stato, _js(grafo), _js({"rientro": "sempre", "limite_minuto": 0}), a["id"], imp_,
                                                               _ora(), _ora(), "automazione di prima", "automazione di prima")).lastrowid
            d.execute("insert into automazioni_versioni(flusso_id, n, nome, grafo, impostazioni, quando, chi, nota) values(?,1,?,?,?,?,?,?)",
                      (fid, a["nome"], _js(grafo), "{}", _ora(), "sistema", "Nata come automazione semplice"))
            _indicizza(fid)
            continue
        fid = a["fid"]
        if a["semplice"]:
            ora_s = _semplice(_json(a["grafo"], {}))
            if not ora_s or ora_s != _semplice(grafo):
                v = una("select versione from automazioni_flussi where id=?", (fid,))["versione"] + 1
                d.execute("update automazioni_flussi set grafo=?, versione=? where id=?", (_js(grafo), v, fid))
                d.execute("insert into automazioni_versioni(flusso_id, n, nome, grafo, impostazioni, quando, chi, nota) values(?,?,?,?,?,?,?,?)",
                          (fid, v, a["nome"], _js(grafo), "{}", _ora(), _chi(), "Modificata come automazione semplice"))
            d.execute("update automazioni_flussi set nome=?, stato=?, impronta=?, aggiornato=? where id=?", (a["nome"], stato, imp_, _ora(), fid))
        else:   # un flusso vero: da fuori si rispettano solo il nome e l'interruttore, il resto della riga torna com'era
            d.execute("update automazioni_flussi set nome=?, stato=?, aggiornato=? where id=?", (a["nome"], stato, _ora(), fid))
            _ombra(fid)
        _indicizza(fid)
    for f in righe("select f.id from automazioni_flussi f left join automazioni a on a.id=f.origine_id where a.id is null"):
        _ombra(f["id"])
        toccati += 1
    if toccati:
        d.commit()
    return toccati


def _elimina_flusso(fid):
    d = db()
    f = una("select origine_id from automazioni_flussi where id=?", (fid,))
    if not f:
        return
    d.execute("update automazioni_esecuzioni set stato='annullata', errore='Il flusso è stato eliminato.', scadenza=null, presa=null, finita=? "
              "where flusso_id=? and stato in ('coda','attesa')", (_ora(), fid))
    for t in ("automazioni_inneschi", "automazioni_ganci", "automazioni_versioni", "automazioni_conti", "automazioni_fatte"):
        d.execute(f"delete from {t} where flusso_id=?", (fid,))
    d.execute("delete from automazioni_flussi where id=?", (fid,))
    if f["origine_id"]:
        d.execute("delete from automazioni where id=?", (f["origine_id"],))
    d.commit()


# ---------------------------------------------------------------- le automazioni semplici di prima: le vecchie rotte rispondono ancora

def _controlla(j, completa=True):
    """Ripulisce un'automazione semplice arrivata dal browser. -> (dict pulito, None) oppure (None, frase d'errore).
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
        for d_ in az["parametri"]:
            v = str(par_in.get(d_["nome"]) if par_in.get(d_["nome"]) is not None else "")
            v = v.strip()[:4000] if d_.get("tipo") == "lungo" else " ".join(v.split())[:300]
            if not v:
                vuoto_ammesso = d_.get("facoltativo") or (d_.get("tipo") == "scelta" and "" in [x[0] for x in _scelte(d_)])
                if completa and not vuoto_ammesso:
                    return None, f"Azione {n} ({az['etichetta']}): manca «{d_.get('etichetta') or d_['nome']}»."
                par[d_["nome"]] = ""
                continue
            if d_.get("tipo") == "scelta":
                ammessi = [x[0] for x in _scelte(d_)]
                if ammessi and v not in ammessi:
                    return None, f"Azione {n} ({az['etichetta']}): il valore di «{d_.get('etichetta') or d_['nome']}» non è tra quelli possibili."
            par[d_["nome"]] = v
        passi.append({"azione": az["nome"], "parametri": par})
    return dict(nome=nome, innesco=inn["nome"], condizione=cond, azioni=passi), None


def _fuori(a):
    """Una riga della tabella -> quello che serve al browser, con l'eventuale motivo per cui non può girare."""
    cond, passi = _json(a["condizione"], {}), _json(a["azioni"], [])
    _, problema = _controlla(dict(nome=a["nome"], innesco=a["innesco"], condizione=cond, azioni=passi))
    quando, _, esito = (a["ultimo_esito"] or "").partition(" · ")
    return dict(id=a["id"], nome=a["nome"], innesco=a["innesco"], condizione=cond, azioni=passi, attiva=bool(a["attiva"]),
                creata=a["creata"], eseguite=a["eseguite"], ultimo_quando=quando if esito else "", ultimo_esito=esito or quando,
                problema=problema, flusso_id=a.get("fid"))


def _spezza_esito(t):
    """«Etichetta: esito | Etichetta: esito» -> lista di passi."""
    out = []
    for pezzo in [x.strip() for x in t.split(" | ") if x.strip()]:
        et, sep, es = pezzo.partition(": ")
        out.append(dict(etichetta=et if sep else "", esito=es if sep else pezzo,
                        ok=not (es.startswith("errore") or "non più disponibile" in pezzo)))
    return out


def _raccogli():
    """A ogni lettura l'ultimo esito di ogni automazione semplice viene copiato nel registro delle esecuzioni di prima,
    così le vecchie rotte mostrano la stessa storia di sempre."""
    d, nuove = db(), 0
    for a in righe("select a.* from automazioni a join automazioni_flussi f on f.origine_id=a.id where f.semplice=1 and a.eseguite>0"):
        u = una("select conteggio from automazioni_log where automazione_id=? and modo='automatica' order by id desc limit 1", (a["id"],))
        visti = u["conteggio"] if u else 0
        if a["eseguite"] <= visti:
            continue
        quando, _, esito = (a["ultimo_esito"] or "").partition(" · ")
        d.execute("insert into automazioni_log(automazione_id, nome, quando, modo, esiti, conteggio, saltate) values(?,?,?,?,?,?,?)",
                  (a["id"], a["nome"], quando if esito else nucleo.ora(), "automatica",
                   json.dumps(_spezza_esito(esito or quando), ensure_ascii=False), a["eseguite"], a["eseguite"] - visti - 1))
        nuove += 1
    if nuove:
        d.execute("delete from automazioni_log where id not in (select id from automazioni_log order by id desc limit 300)")
        d.commit()


def _elenco():
    _allinea()
    _raccogli()
    log = righe("select * from automazioni_log order by id desc limit 40")
    for x in log:
        x["esiti"] = _json(x["esiti"], [])
    return dict(automazioni=[_fuori(a) for a in righe("select a.*, f.id fid from automazioni a join automazioni_flussi f on f.origine_id=a.id "
                                                      "where f.semplice=1 order by a.attiva desc, a.id desc")],
                log=log, ricette=_ricette_possibili())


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
        for d_ in az["parametri"]:
            v = p["valori"].get(d_["nome"])
            if v is None and d_.get("tipo") != "scelta":
                gruppo = next((k for k, nn in SINONIMI.items() if d_["nome"] in nn), "testo" if d_.get("tipo") == "lungo" else None)
                v = p["valori"].get(gruppo) if gruppo else None
            par[d_["nome"]] = v or ""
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


def _scrivi(a, attiva, aid=None):
    par = (a["nome"], a["innesco"], json.dumps(a["condizione"], ensure_ascii=False), json.dumps(a["azioni"], ensure_ascii=False))
    if aid:
        db().execute("update automazioni set nome=?, innesco=?, condizione=?, azioni=? where id=?", par + (aid,))
    else:
        aid = db().execute("insert into automazioni(nome, innesco, condizione, azioni, attiva, creata) values(?,?,?,?,?,?)",
                           par + (1 if attiva else 0, nucleo.ora())).lastrowid
    db().commit()
    return aid


def _semplice_di(aid):
    """La riga del nucleo, solo se è ancora un'automazione semplice (non un flusso costruito nell'editor)."""
    _allinea()
    return una("select a.*, f.id fid from automazioni a join automazioni_flussi f on f.origine_id=a.id where a.id=? and f.semplice=1", (aid,))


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
    v = _semplice_di(aid)
    if not v:
        if una("select 1 from automazioni where id=?", (aid,)):
            return errore("Questa automazione ora è un flusso con più passi: aprila dall'editor dei flussi.", 409)
        return errore("Questa automazione non c'è più: ricarica l'elenco.", 404)
    if request.method == "DELETE":
        _elimina_flusso(v["fid"])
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
    v = _semplice_di(aid)
    if not v:
        return errore("Questa automazione non c'è più: ricarica l'elenco.", 404)
    nome = (v["nome"][:72] + " (copia)")
    nid = db().execute("insert into automazioni(nome, innesco, condizione, azioni, attiva, creata) values(?,?,?,?,0,?)",
                       (nome, v["innesco"], v["condizione"], v["azioni"], nucleo.ora())).lastrowid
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
    fuori = _elenco()
    fid = next((x["flusso_id"] for x in fuori["automazioni"] if x["id"] == aid), None)
    return jsonify(id=aid, flusso_id=fid, **fuori)


@bp.route("/api/automazioni/contatti")
@solo_team
def api_cerca_contatti():
    """Ricerca veloce di un contatto, per le prove e per l'avvio a mano."""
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
    """Vecchia prova a mano di un'automazione semplice: le azioni sono vere, fanno quello che dicono.
    (La prova «a secco», che non fa niente davvero, è quella dei flussi.)"""
    v = _semplice_di(aid)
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
                 (aid, v["nome"], nucleo.ora(), "a mano", c["id"], chi, g.utente["nome"], json.dumps(esiti, ensure_ascii=False)))
    db().commit()
    registro("automazione provata a mano", f"{v['nome']} su {chi}")
    return jsonify(esiti=esiti, contatto=chi, scatterebbe=scatterebbe, **_elenco())


@riquadro
def _riquadri():
    _allinea()
    r = una("select count(*) tutte, coalesce(sum(attiva),0) attive, coalesce(sum(eseguite),0) eseguite from automazioni")
    mano = una("select count(*) n from automazioni_log where modo='a mano'")["n"]
    dentro = una("select count(*) n from automazioni_esecuzioni where secco=0 and stato in ('coda','in_corso','attesa')")["n"]
    guai = una("select count(*) n from automazioni_esecuzioni where secco=0 and stato in ('errore','da_rivedere') and creata_ts>?", (adesso() - 7 * 86400,))["n"]
    out = [dict(titolo="Automazioni attive", valore=r["attive"], vista="automazioni", tono="bene" if r["attive"] else "",
                nota=f"su {r['tutte']} in elenco" if r["tutte"] else "nessuna ancora: parti da un modello"),
           dict(titolo="Esecuzioni delle automazioni", valore=r["eseguite"], vista="automazioni",
                nota=f"più {mano} prove a mano" if mano else "partite da sole")]
    if dentro or guai:
        out.append(dict(titolo="Persone dentro un flusso", valore=dentro, vista="automazioni", tono="attenzione" if guai else "",
                        nota=f"{guai} esecuzioni con errori negli ultimi 7 giorni" if guai else "in attesa del passo successivo"))
    return out


# ---------------------------------------------------------------- modelli pronti di flusso
#
# Si creano solo se la persona li sceglie, in bozza. Usano soltanto azioni ed eventi che esistono davvero nel registro:
# se manca un modulo, il modello non viene offerto.

def _n(i, tipo, par=None, nome="", **opz):
    return {"id": i, "tipo": tipo, "nome": nome, "par": par or {}, "opz": opz, "x": 0, "y": 0}


def _az(i, nome, valori, etichetta=""):
    """Nodo azione con i parametri dell'azione vera: quelli che il modello non conosce restano vuoti."""
    az = nucleo.AZIONI[nome]
    return _n(i, "azione", {"azione": nome, "parametri": {d_["nome"]: str(valori.get(d_["nome"], "")) for d_ in az["parametri"]}}, etichetta)


def _fila(*ids):
    return [{"da": a, "uscita": "ok", "a": b} for a, b in zip(ids, ids[1:])]


SALUTO = "\n\nUn saluto dalla sede"


def _m_benvenuto():
    nodi = [_n(1, "innesco", {"genere": "evento", "evento": "socio_registrato", "filtri": []}),
            _az(2, "etichetta", {"etichetta": "Nuovo socio"}),
            _az(3, "manda_mail", {"oggetto": "Benvenuto, {{contatto.nome}}", "testo": "Ciao {{contatto.nome}},\n\ngrazie per esserti registrato: da oggi la sede è anche qui.\n"
                                  "Nella piattaforma trovi corsi, documenti e la community: se ti serve una mano, scrivici." + SALUTO}, "Mail di benvenuto")]
    if "attivita" in nucleo.AZIONI:
        nodi.append(_az(4, "attivita", {"titolo": "Telefonata di benvenuto a {nome}", "giorni": "3"}, "Telefonata di benvenuto"))
    else:
        nodi.append(_n(4, "notifica_team", {"titolo": "Nuovo socio: {{contatto.nome_completo}}", "testo": "Si è appena registrato: vale una telefonata di benvenuto."}))
    return {"nodi": nodi, "archi": _fila(1, 2, 3, 4)}


def _m_assemblea():
    return {"nodi": [_n(1, "innesco", {"genere": "data", "sorgente": "assemblea.data", "giorni": -1, "ora": "09:00", "annuale": False}, "Il giorno prima dell'assemblea"),
                     _az(2, "manda_mail", {"oggetto": "Domani: {{evento.titolo}}", "testo": "Ciao {{contatto.nome}},\n\nti ricordiamo che domani alle {{evento.ora}} c'è «{{evento.titolo}}»"
                                           " ({{evento.luogo | luogo nell'invito}}).\nTi aspettiamo." + SALUTO}, "Promemoria")],
            "archi": _fila(1, 2)}


def _m_inattivi():
    return {"nodi": [_n(1, "innesco", {"genere": "data", "sorgente": "accesso.ultimo", "giorni": 30, "ora": "10:00", "annuale": False}, "30 giorni dopo l'ultimo accesso"),
                     _az(2, "manda_mail", {"oggetto": "{{contatto.nome}}, è un po' che non ci vediamo", "testo": "Ciao {{contatto.nome}},\n\nè da un mese che non entri nella piattaforma: "
                                           "nel frattempo sono arrivate novità. Quando hai cinque minuti, dai un'occhiata." + SALUTO}, "Mail «ci manchi»"),
                     _n(3, "nota", {"testo": "Non entrava da 30 giorni: mandata la mail di richiamo."})],
            "archi": _fila(1, 2, 3)}


def _m_corso():
    return {"nodi": [_n(1, "innesco", {"genere": "evento", "evento": "corso_iscritto", "filtri": []}),
                     _az(2, "manda_mail", {"oggetto": "Sei iscritto al corso", "testo": "Ciao {{contatto.nome}},\n\nl'iscrizione al corso è andata a buon fine: puoi cominciare quando vuoi "
                                           "dalla sezione Corsi." + SALUTO}, "Mail di conferma"),
                     _n(3, "attendi", {"modo": "evento", "evento": "corso_completato", "filtri": [{"campo": "corso_id", "op": "uguale", "valore": "{{evento.corso_id}}"}],
                                       "scad_quanto": 30, "scad_unita": "giorni"}, "Aspetta che finisca il corso"),
                     _az(4, "etichetta", {"etichetta": "Corso completato"}),
                     _az(5, "manda_mail", {"oggetto": "Il corso ti aspetta", "testo": "Ciao {{contatto.nome}},\n\nti sei iscritto un mese fa e il corso è ancora lì: "
                                           "bastano pochi minuti alla volta per finirlo." + SALUTO}, "Promemoria dopo 30 giorni")],
            "archi": _fila(1, 2, 3) + [{"da": 3, "uscita": "successo", "a": 4}, {"da": 3, "uscita": "scaduto", "a": 5}]}


def _m_webhook():
    return {"nodi": [_n(1, "innesco", {"genere": "webhook", "mappa": {"email": "email", "nome": "nome", "cognome": "cognome"}, "variabili": [], "crea": True}),
                     _az(2, "etichetta", {"etichetta": "Da modulo esterno"}),
                     _az(3, "manda_mail", {"oggetto": "Abbiamo ricevuto i tuoi dati", "testo": "Ciao {{contatto.nome}},\n\ngrazie: abbiamo ricevuto la tua richiesta e ti ricontattiamo presto." + SALUTO},
                         "Mail di conferma"),
                     _n(4, "attendi", {"modo": "durata", "quanto": 1, "unita": "giorni"}, "Aspetta 1 giorno"),
                     _az(5, "manda_mail", {"oggetto": "Possiamo aiutarti?", "testo": "Ciao {{contatto.nome}},\n\nieri ci hai scritto: se nel frattempo hai altre domande, rispondi pure a questa mail." + SALUTO},
                         "Promemoria")],
            "archi": _fila(1, 2, 3, 4, 5)}


def _m_ricorrenza():
    nascita = next((s for s in sorgenti_data() if s["chiave"].startswith("campo.") and "nasc" in s["etichetta"].lower()), None)
    if nascita:
        inn = _n(1, "innesco", {"genere": "data", "sorgente": nascita["chiave"], "giorni": 0, "ora": "09:00", "annuale": True}, "Il giorno del compleanno")
        mail = {"oggetto": "Auguri, {{contatto.nome}}!", "testo": "Ciao {{contatto.nome}},\n\ntanti auguri di buon compleanno da tutta la sede." + SALUTO}
    else:
        inn = _n(1, "innesco", {"genere": "data", "sorgente": "contatto.creato", "giorni": 0, "ora": "09:00", "annuale": True}, "Ogni anno, nel giorno in cui è arrivato")
        mail = {"oggetto": "Un altro anno insieme", "testo": "Ciao {{contatto.nome}},\n\noggi è l'anniversario del giorno in cui ci siamo conosciuti: grazie per essere con noi." + SALUTO}
    return {"nodi": [inn, _az(2, "manda_mail", mail, "Mail di auguri")], "archi": _fila(1, 2)}


def _m_pratica():
    nodi = [_n(1, "innesco", {"genere": "data", "sorgente": "pratica.in_fase_dal", "giorni": 14, "ora": "08:30", "annuale": False}, "Pratica ferma da 14 giorni"),
            _n(2, "notifica_team", {"titolo": "Pratica ferma da 14 giorni: {{evento.pratica}}", "testo": "È nella stessa fase da due settimane: serve una spinta."})]
    archi = _fila(1, 2)
    if "attivita" in nucleo.AZIONI:
        nodi.append(_az(3, "attivita", {"titolo": "Sbloccare la pratica di {nome}", "giorni": "2"}, "Attività per il team"))
        archi = _fila(1, 2, 3)
    return {"nodi": nodi, "archi": archi}


MODELLI = [
    dict(chiave="benvenuto", titolo="Benvenuto al nuovo socio in tre passi", descrizione="Quando una persona si registra: etichetta, mail di benvenuto e una telefonata da fare per il team.",
         azioni=["etichetta", "manda_mail"], eventi=["socio_registrato"], f=_m_benvenuto),
    dict(chiave="assemblea", titolo="Promemoria dell'assemblea", descrizione="Il giorno prima di un'assemblea, una mail a chi ha detto che partecipa.",
         azioni=["manda_mail"], tabelle=["assemblee_eventi"], f=_m_assemblea),
    dict(chiave="inattivi", titolo="Chi non entra da 30 giorni", descrizione="Trenta giorni dopo l'ultimo accesso: una mail di richiamo e una nota sul contatto.",
         azioni=["manda_mail"], tabelle=["contatti_note"], f=_m_inattivi),
    dict(chiave="corso", titolo="Nuovo iscritto a un corso", descrizione="Mail di conferma, poi si aspetta: se finisce il corso entro 30 giorni prende l'etichetta, altrimenti riceve un promemoria.",
         azioni=["manda_mail", "etichetta"], eventi=["corso_iscritto", "corso_completato"], f=_m_corso),
    dict(chiave="webhook", titolo="Da un webhook a un contatto seguito", descrizione="Una riga ricevuta da un altro servizio diventa un contatto: etichetta, mail, un giorno di attesa e un promemoria.",
         azioni=["manda_mail", "etichetta"], admin=True, f=_m_webhook),
    dict(chiave="ricorrenza", titolo="Compleanno o anniversario", descrizione="Ogni anno una mail: per il compleanno se c'è un campo con la data di nascita, altrimenti per l'anniversario del giorno in cui il contatto è arrivato.",
         azioni=["manda_mail"], f=_m_ricorrenza),
    dict(chiave="pratica", titolo="Pratica ferma da 14 giorni", descrizione="Quando una pratica resta due settimane nella stessa fase: notifica al team e un'attività.",
         tabelle=["pratiche"], moduli=["notifiche"], f=_m_pratica),
]


def modelli_possibili():
    out = []
    for m in MODELLI:
        if any(a not in nucleo.AZIONI for a in m.get("azioni", [])) or any(e not in nucleo.INNESCHI for e in m.get("eventi", [])) \
                or any(not _tabella(t) for t in m.get("tabelle", [])) or any(not _modulo(x) for x in m.get("moduli", [])):
            continue
        out.append(dict(chiave=m["chiave"], titolo=m["titolo"], descrizione=m["descrizione"], admin=bool(m.get("admin"))))
    return out


# ---------------------------------------------------------------- rotte dei flussi (tutte riservate al team)

NO_ADMIN = "Le richieste HTTP e i webhook li può creare o cambiare solo un amministratore: escono dati dalla piattaforma. Chiedi a un amministratore di farlo."


def _corpo():
    j = request.get_json(silent=True)
    return j if isinstance(j, dict) else {}


def _pulisci_imp(j):
    j = j if isinstance(j, dict) else {}
    try:
        return {"rientro": "sempre" if j.get("rientro") == "sempre" else "uno", "limite_minuto": max(0, min(10000, int(j.get("limite_minuto", 300) or 0))),
                "max_passi": max(5, min(1000, int(j.get("max_passi", MAX_PASSI) or MAX_PASSI))), "durata_giorni": max(1, min(730, int(j.get("durata_giorni", 120) or 120)))}
    except (TypeError, ValueError):
        raise Errato("Le impostazioni del flusso devono essere numeri.")


def _in_frase(grafo):
    """Come parte il flusso, in poche parole, per l'elenco."""
    out = []
    for n in grafo.get("nodi") or []:
        if n["tipo"] != "innesco":
            continue
        p = n["par"]
        gen = p.get("genere")
        if gen == "evento":
            out.append(nucleo.INNESCHI.get(p.get("evento"), {}).get("etichetta") or f"«{p.get('evento') or '?'}» (non più disponibile)")
        elif gen == "orario":
            out.append({"giorno": "Ogni giorno", "settimana": "Ogni settimana", "mese": "Ogni mese"}[p.get("ogni") or "giorno"] + f" alle {p.get('ora')}")
        elif gen == "data":
            g_ = int(p.get("giorni") or 0)
            out.append((f"{abs(g_)} giorni {'prima di' if g_ < 0 else 'dopo'} " if g_ else "Il giorno di ") + "una data del contatto")
        else:
            out.append(GENERI.get(gen, "Innesco"))
    return out


def _riassunto_flusso(f, conti=None):
    pr = problemi(f["grafo"], f["id"])
    c = (conti or {}).get(f["id"], {})
    return dict(id=f["id"], nome=f["nome"], stato=f["stato"], cartella=f["cartella"], note=_corto(f["note"], 200), aggiornato=f["aggiornato"],
                aggiornato_da=f["aggiornato_da"], versione=f["versione"], inneschi=_in_frase(f["grafo"]),
                passi=sum(1 for n in f["grafo"]["nodi"] if n["tipo"] != "innesco"), problemi=[p["testo"] for p in pr][:5],
                riservato=bool(_riservati(f["grafo"])), semplice=bool(f["semplice"]), dentro=c.get("dentro", 0), partite=c.get("partite", 0),
                errori=c.get("errori", 0), manuale=any(n["tipo"] == "innesco" and n["par"].get("genere") == "manuale" for n in f["grafo"]["nodi"]))


def _conti_flussi():
    out = {}
    for r in righe("select flusso_id, sum(stato in ('coda','in_corso','attesa')) dentro, count(*) partite, "
                   "sum(stato in ('errore','da_rivedere') and creata_ts>?) errori from automazioni_esecuzioni where secco=0 group by flusso_id", (adesso() - 14 * 86400,)):
        out[r["flusso_id"]] = dict(dentro=r["dentro"] or 0, partite=r["partite"] or 0, errori=r["errori"] or 0)
    return out


def _tutti_i_flussi():
    _allinea()
    conti = _conti_flussi()
    ff = [_riassunto_flusso(_flusso(r["id"]), conti) for r in righe("select id from automazioni_flussi order by stato='attivo' desc, aggiornato desc, id desc")]
    return dict(flussi=ff, cartelle=sorted({f["cartella"] for f in ff if f["cartella"]}, key=str.lower), fermo=_fermo(), admin=_admin(),
                modelli=modelli_possibili(), ricette=_ricette_possibili(),
                da_rivedere=sum(1 for f in ff if f["problemi"] or f["errori"]))


@bp.route("/api/automazioni/flussi", methods=["GET", "POST"])
@solo_team
def api_flussi():
    if request.method == "GET":
        return jsonify(_tutti_i_flussi())
    j = _corpo()
    nome, modello = testo(j, "nome", 80), str(j.get("modello") or "")
    try:
        if modello:
            m = next((x for x in MODELLI if x["chiave"] == modello), None)
            if not m or modello not in [x["chiave"] for x in modelli_possibili()]:
                return errore("Questo modello ora non si può usare: manca una delle sezioni che gli servono.", 404)
            if m.get("admin") and not _admin():
                return errore(NO_ADMIN, 403)
            grafo, nome = pulisci_grafo(m["f"]()), nome or m["titolo"]
        else:
            grafo = pulisci_grafo(j["grafo"]) if "grafo" in j else {"nodi": [_n(1, "innesco", {"genere": "manuale"})], "archi": []}
            grafo = pulisci_grafo(grafo)
    except Errato as e:
        return errore(str(e))
    if len(nome) < 3:
        return errore("Dai un nome al flusso (almeno 3 lettere), così lo riconosci nell'elenco.")
    if _riservati(grafo) and not _admin():
        return errore(NO_ADMIN, 403)
    fid = _scrivi_flusso(None, nome, grafo, _pulisci_imp({}), "", testo(j, "cartella", 40), "bozza", "Creato da un modello" if modello else "")
    registro("flusso creato", nome)
    return jsonify(id=fid, **_tutti_i_flussi())


def _dettaglio(f):
    ganci = {r["nodo"]: dict(attivo=bool(r["attivo"]), ricevute=r["ricevute"]) for r in righe("select nodo, attivo, ricevute from automazioni_ganci where flusso_id=?", (f["id"],))}
    return dict(id=f["id"], nome=f["nome"], stato=f["stato"], cartella=f["cartella"], note=f["note"], grafo=f["grafo"], impostazioni=f["impostazioni"],
                versione=f["versione"], aggiornato=f["aggiornato"], aggiornato_da=f["aggiornato_da"], problemi=problemi(f["grafo"], f["id"]),
                semplice=bool(f["semplice"]), ganci=ganci, admin=_admin(), fermo=_fermo(), numeri=_numeri(f["id"]),
                versioni=righe("select n, nome, quando, chi, nota from automazioni_versioni where flusso_id=? order by n desc limit ?", (f["id"], MAX_VERSIONI)))


def _numeri(fid):
    """Per flusso e per nodo: entrati, completati, errori, in attesa, e quanti da ogni uscita."""
    nodi = {}
    for r in righe("select nodo, chiave, n from automazioni_conti where flusso_id=?", (fid,)):
        nodi.setdefault(str(r["nodo"]), {})[r["chiave"]] = r["n"]
    for r in righe("select nodo, count(*) n from automazioni_esecuzioni where flusso_id=? and secco=0 and stato in ('attesa','coda') and nodo is not null group by nodo", (fid,)):
        nodi.setdefault(str(r["nodo"]), {})["in_attesa"] = r["n"]
    stati = {r["stato"]: r["n"] for r in righe("select stato, count(*) n from automazioni_esecuzioni where flusso_id=? and secco=0 group by stato", (fid,))}
    return dict(nodi=nodi, stati=stati, partite=sum(stati.values()), dentro=sum(stati.get(s, 0) for s in STATI_VIVI))


@bp.route("/api/automazioni/flussi/<int:fid>", methods=["GET", "POST", "DELETE"])
@solo_team
def api_flusso(fid):
    _allinea()
    f = _flusso(fid)
    if not f:
        return errore("Questo flusso non c'è più: torna all'elenco.", 404)
    if request.method == "GET":
        return jsonify(_dettaglio(f))
    if request.method == "DELETE":
        if _riservati(f["grafo"]) and not _admin():
            return errore(NO_ADMIN, 403)
        _elimina_flusso(fid)
        registro("flusso eliminato", f["nome"])
        return jsonify(_tutti_i_flussi())
    j = _corpo()
    try:
        grafo = pulisci_grafo(j["grafo"]) if "grafo" in j else f["grafo"]
        imp_ = _pulisci_imp(j["impostazioni"]) if "impostazioni" in j else f["impostazioni"]
    except Errato as e:
        return errore(str(e))
    nome = testo(j, "nome", 80) if "nome" in j else f["nome"]
    if len(nome) < 3:
        return errore("Dai un nome al flusso (almeno 3 lettere), così lo riconosci nell'elenco.")
    if not _admin() and _riservati(grafo) != _riservati(f["grafo"]):
        return errore(NO_ADMIN, 403)
    if f["stato"] == "attivo":
        pr = problemi(grafo, fid)
        if pr:
            return errore("Il flusso è attivo e così non potrebbe girare: " + pr[0]["testo"] + " Sistemalo, oppure rimettilo in bozza e poi salva.")
    _scrivi_flusso(fid, nome, grafo, imp_, str(j["note"]).strip()[:4000] if "note" in j else None, testo(j, "cartella", 40) if "cartella" in j else None,
                   None, testo(j, "nota", 120))
    registro("flusso salvato", nome)
    return jsonify(_dettaglio(_flusso(fid)))


@bp.route("/api/automazioni/flussi/<int:fid>/stato", methods=["POST"])
@solo_team
def api_flusso_stato(fid):
    _allinea()
    f = _flusso(fid)
    if not f:
        return errore("Questo flusso non c'è più: torna all'elenco.", 404)
    attivo = _corpo().get("stato") == "attivo"
    if attivo:
        pr = problemi(f["grafo"], fid)
        if pr:
            return errore("Non si può attivare finché non è completo. " + pr[0]["testo"] + (f" (e altri {len(pr) - 1})" if len(pr) > 1 else ""))
    db().execute("update automazioni_flussi set stato=?, aggiornato=?, aggiornato_da=? where id=?", ("attivo" if attivo else "bozza", _ora(), _chi(), fid))
    _ombra(fid)
    _indicizza(fid)
    db().commit()
    registro("flusso attivato" if attivo else "flusso messo in bozza", f["nome"])
    SVEGLIA.set()
    return jsonify(_dettaglio(_flusso(fid)))


@bp.route("/api/automazioni/flussi/<int:fid>/duplica", methods=["POST"])
@solo_team
def api_flusso_duplica(fid):
    f = _flusso(fid)
    if not f:
        return errore("Questo flusso non c'è più: torna all'elenco.", 404)
    if _riservati(f["grafo"]) and not _admin():
        return errore(NO_ADMIN, 403)
    nome = f["nome"][:72] + " (copia)"
    nid = _scrivi_flusso(None, nome, f["grafo"], f["impostazioni"], f["note"], f["cartella"], "bozza", f"Copia di «{_corto(f['nome'], 60)}»")
    registro("flusso duplicato", nome)
    return jsonify(id=nid, **_tutti_i_flussi())


@bp.route("/api/automazioni/flussi/<int:fid>/versioni/<int:n>", methods=["GET", "POST"])
@solo_team
def api_flusso_versione(fid, n):
    f = _flusso(fid)
    v = f and una("select * from automazioni_versioni where flusso_id=? and n=?", (fid, n))
    if not v:
        return errore("Questa versione non c'è più.", 404)
    try:
        grafo = pulisci_grafo(_json(v["grafo"], {}))
    except Errato as e:
        return errore("Questa versione non si può più leggere: " + str(e))
    if request.method == "GET":
        return jsonify(n=v["n"], nome=v["nome"], quando=v["quando"], chi=v["chi"], nota=v["nota"], grafo=grafo)
    if not _admin() and _riservati(grafo) != _riservati(f["grafo"]):
        return errore(NO_ADMIN, 403)
    if f["stato"] == "attivo" and problemi(grafo, fid):
        return errore("Quella versione ha dei passi che oggi non potrebbero girare: metti il flusso in bozza prima di ripristinarla.")
    _scrivi_flusso(fid, f["nome"], grafo, _pulisci_imp(_json(v["impostazioni"], {})) if _json(v["impostazioni"], {}) else f["impostazioni"], None, None, None,
                   f"Ripristinata la versione {n}")
    registro("flusso: versione ripristinata", f"{f['nome']}: versione {n}")
    return jsonify(_dettaglio(_flusso(fid)))


FORMATO = "sede-digitale/flusso"


@bp.route("/api/automazioni/flussi/<int:fid>/esporta")
@solo_team
def api_flusso_esporta(fid):
    f = _flusso(fid)
    if not f:
        return errore("Questo flusso non c'è più: torna all'elenco.", 404)
    # nel file non finiscono mai token dei webhook né valori delle credenziali: solo i loro nomi ({{segreto.nome}})
    dati = dict(formato=FORMATO, v=1, nome=f["nome"], note=f["note"], cartella=f["cartella"], impostazioni=f["impostazioni"], grafo=f["grafo"])
    nome_file = re.sub(r"[^a-z0-9]+", "-", f["nome"].lower()).strip("-")[:40] or "flusso"
    return Response(json.dumps(dati, ensure_ascii=False, indent=1), mimetype="application/json",
                    headers={"Content-Disposition": f'attachment; filename="flusso-{nome_file}.json"'})


@bp.route("/api/automazioni/flussi/importa", methods=["POST"])
@solo_team
def api_flusso_importa():
    """Importa un flusso da un file JSON esportato. Controllo stretto di ogni campo; il flusso nasce in bozza e non viene eseguito niente."""
    if (request.content_length or 0) > 600_000:
        return errore("Il file è troppo grande per essere un flusso (al massimo 600 KB).", 413)
    dati = _corpo().get("dati")
    try:
        dati = _solo(dati, {"formato", "v", "nome", "note", "cartella", "impostazioni", "grafo"}, "Il file")
        if dati.get("formato") != FORMATO or dati.get("v") != 1:
            raise Errato("Questo file non è un flusso esportato da Sede digitale (o è di una versione che non conosco).")
        for k in ("nome", "note", "cartella"):
            if not isinstance(dati.get(k, ""), str):
                raise Errato(f"Il file: «{k}» deve essere un testo.")
        grafo = pulisci_grafo(dati.get("grafo"))
        imp_ = _pulisci_imp(dati.get("impostazioni") or {})
        if not isinstance(dati.get("impostazioni") or {}, dict):
            raise Errato("Il file: impostazioni non valide.")
    except Errato as e:
        return errore("Importazione rifiutata. " + str(e))
    if _riservati(grafo) and not _admin():
        return errore("Questo flusso contiene richieste HTTP o webhook: lo può importare solo un amministratore.", 403)
    nome = (" ".join(dati.get("nome", "").split())[:70] or "Flusso importato") + " (importato)"
    fid = _scrivi_flusso(None, nome, grafo, imp_, dati.get("note", "").strip()[:4000], " ".join(dati.get("cartella", "").split())[:40], "bozza", "Importato da un file")
    registro("flusso importato", nome)
    return jsonify(id=fid, problemi=[p["testo"] for p in problemi(grafo, fid)], **_tutti_i_flussi())


# ---- prove: a secco (nessuna azione vera) e di un solo passo

def _dati_prova(j):
    cid = j.get("contatto_id")
    c = una("select id, nome, cognome from contatti where id=?", (cid,)) if str(cid or "").isdigit() else None
    ev = j.get("evento") if isinstance(j.get("evento"), dict) else {}
    ev = {str(k)[:40]: (v if isinstance(v, (int, float, bool)) else _corto(_in_testo(v), 2000)) for k, v in list(ev.items())[:40]}
    return c, ev


def _dettaglio_esecuzione(eid):
    e = una("select e.*, f.nome flusso, trim(c.nome || ' ' || c.cognome) contatto, c.email from automazioni_esecuzioni e "
            "left join automazioni_flussi f on f.id=e.flusso_id left join contatti c on c.id=e.contatto_id where e.id=?", (eid,))
    if not e:
        return None
    valori = list(segreti_tutti().values())
    passi = righe("select id, nodo, tipo, nome, n, tentativo, stato, uscita, ingresso, risultato, errore, inizio, fine, ms from automazioni_passi where esecuzione_id=? order by id", (eid,))
    for p in passi:
        p["ingresso"], p["risultato"] = _maschera_tutto(_json(p["ingresso"], {}), valori), _maschera_tutto(_json(p["risultato"], {}), valori)
        p["errore"] = maschera(p["errore"], valori) if p["errore"] else None
    ctx = _json(e["contesto"], {})
    return dict(id=e["id"], flusso_id=e["flusso_id"], flusso=e["flusso"] or "(flusso eliminato)", contatto_id=e["contatto_id"], contatto=e["contatto"] or "", email=e["email"] or "",
                modo=e["modo"], stato=e["stato"], secco=bool(e["secco"]), creata=e["creata"], finita=e["finita"], aggiornata=e["aggiornata"],
                # «guasto» e non «errore»: nelle risposte di questa piattaforma «errore» vuol dire che la richiesta non è riuscita
                guasto=maschera(e["errore"], valori) if e["errore"] else None, scadenza=_ora(e["scadenza"]) if e["scadenza"] else None, nodo=e["nodo"],
                chi=e["chi"], versione=e["versione"], genitore_id=e["genitore_id"], passi=passi,
                variabili=_maschera_tutto(_pota(ctx.get("var") or {}, 8000), valori), evento=_maschera_tutto(_pota(ctx.get("evento") or {}, 8000), valori))


@bp.route("/api/automazioni/flussi/<int:fid>/prova", methods=["POST"])
@solo_team
def api_flusso_prova(fid):
    """«Prova il flusso»: lo percorre con un contatto di prova senza fare niente davvero. Ogni passo dice che cosa farebbe."""
    f = _flusso(fid)
    if not f:
        return errore("Questo flusso non c'è più: torna all'elenco.", 404)
    j = _corpo()
    try:
        grafo = pulisci_grafo(j["grafo"]) if "grafo" in j else f["grafo"]
    except Errato as e:
        return errore(str(e))
    c, ev = _dati_prova(j)
    inneschi = [n for n in grafo["nodi"] if n["tipo"] == "innesco"]
    inn = next((n for n in inneschi if n["id"] == j.get("innesco")), inneschi[0] if inneschi else None)
    if not inn:
        return errore("Il flusso non ha un innesco da cui partire: aggiungine uno.")
    forza = {"attese": "scaduto" if j.get("attese") == "scaduto" else "successo"}
    for k, v in (j.get("rami") if isinstance(j.get("rami"), dict) else {}).items():
        if re.fullmatch(r"\d{1,5}", str(k)) and isinstance(v, str) and re.fullmatch(r"[a-z0-9]{1,12}", v):
            forza[str(k)] = v
    eid = avvia(f, inn["id"], c["id"] if c else None, "prova", evento=ev, in_linea=True, secco=True, forza=forza, grafo=grafo)
    return jsonify(_dettaglio_esecuzione(eid))


@bp.route("/api/automazioni/flussi/<int:fid>/prova-passo", methods=["POST"])
@solo_team
def api_flusso_prova_passo(fid):
    """«Prova questo passo» con un ingresso scritto a mano. Niente di vero, tranne una richiesta HTTP se un amministratore lo chiede apposta."""
    f = _flusso(fid)
    if not f:
        return errore("Questo flusso non c'è più: torna all'elenco.", 404)
    j = _corpo()
    try:
        nodo = pulisci_grafo({"nodi": [j.get("nodo")], "archi": []})["nodi"][0]
    except Errato as e:
        return errore(str(e))
    if nodo["tipo"] == "innesco":
        return errore("Un innesco non si prova da solo: usa «Prova il flusso».")
    vero = bool(j.get("vero"))
    if vero and (nodo["tipo"] not in ("http", "webhook_out") or not _admin()):
        return errore("La prova vera esiste solo per le richieste HTTP, e la può fare solo un amministratore.", 403)
    ing = j.get("ingresso") if isinstance(j.get("ingresso"), dict) else {}
    c, ev = _dati_prova(ing)
    variabili = ing.get("variabili") if isinstance(ing.get("variabili"), dict) else {}
    ctx = Ctx({"evento": ev, "var": {}, "forza": {"http_vero": vero}}, c["id"] if c else None, True, f)
    valori = list(segreti_tutti().values())
    try:
        for k, v in list(variabili.items())[:40]:
            ctx.metti(k, v if isinstance(v, (int, float, bool, list, dict)) else _in_testo(v))
        r = ESECUTORI[nodo["tipo"]](nodo, ctx, {"id": 0, "profondita": 0, "secco": 1}, f, {"nodi": [nodo], "archi": []}, False, {})
    except Exception as ex:
        if vero:
            registro("flusso: prova vera di una richiesta HTTP", f"{f['nome']}: non riuscita")
        return jsonify(ok=False, errore_passo=maschera(str(ex) or type(ex).__name__, valori), ingresso=_maschera_tutto(getattr(ex, "ingresso", None), valori),
                       variabili=_maschera_tutto(ctx.var, valori))
    if vero:
        registro("flusso: prova vera di una richiesta HTTP", f"{f['nome']}: passo {nodo['id']}")
    return jsonify(ok=True, uscita=r.get("uscita") or ("fine" if "fine" in r else "attesa" if "attesa" in r else "ok"), testo=maschera(r.get("testo") or "", valori),
                   dati=_maschera_tutto(_pota(r.get("dati") or {}, 8000), valori), ingresso=_maschera_tutto(r.get("ingresso"), valori),
                   variabili=_maschera_tutto(_pota(ctx.var, 8000), valori), vero=vero)


@bp.route("/api/automazioni/flussi/<int:fid>/avvia", methods=["POST"])
@solo_team
def api_flusso_avvia(fid):
    """Avvio a mano: su un contatto, su chi ha un'etichetta o su un elenco salvato. Parte davvero."""
    f = _flusso(fid)
    if not f:
        return errore("Questo flusso non c'è più: torna all'elenco.", 404)
    inn = next((n for n in f["grafo"]["nodi"] if n["tipo"] == "innesco" and n["par"].get("genere") == "manuale"), None)
    if not inn:
        return errore("Questo flusso non ha l'innesco «Avvio a mano»: aggiungilo nell'editor.")
    if f["stato"] != "attivo":
        return errore("Il flusso è in bozza: attivalo prima di farlo partire davvero. Per vedere che cosa farebbe usa «Prova il flusso».")
    if _fermo():
        return errore("Le automazioni sono ferme («Ferma tutto»): riaccendile per far partire qualcosa.", 409)
    j = _corpo()
    try:
        if j.get("etichetta"):
            ids = _ids_etichetta(j["etichetta"])
        elif j.get("elenco"):
            ids = _ids_elenco(j["elenco"])
        else:
            ids = [int(x) for x in (j.get("contatti") if isinstance(j.get("contatti"), list) else []) if str(x).isdigit()][:MAX_AVVII + 1]
            ids = [r["id"] for r in righe(f"select id from contatti where id in ({','.join('?' * len(ids))})", ids)] if ids else []
    except Fallito as e:
        return errore(str(e).capitalize() + ".")
    if not ids:
        return errore("Nessun contatto su cui partire: scegli una persona, un'etichetta o un elenco che ne contenga.")
    if len(ids) > MAX_AVVII:
        return errore(f"Troppi contatti in una volta (più di {MAX_AVVII}): dividi l'elenco.")
    partiti = sum(1 for cid in ids if avvia(f, inn["id"], cid, "mano", evento={"avviato_da": g.utente["nome"]}))
    registro("flusso avviato a mano", f"{f['nome']}: {partiti} su {len(ids)}")
    return jsonify(partiti=partiti, saltati=len(ids) - partiti)


# ---- cronologia

@bp.route("/api/automazioni/esecuzioni")
@solo_team
def api_esecuzioni():
    a, dove, par = request.args, ["1=1"], []
    if (a.get("flusso") or "").isdigit():
        dove.append("e.flusso_id=?")
        par.append(int(a["flusso"]))
    if a.get("esito") in ("coda", "in_corso", "attesa", "finita", "errore", "annullata", "da_rivedere"):
        dove.append("e.stato=?")
        par.append(a["esito"])
    elif a.get("esito") == "dentro":
        dove.append("e.stato in ('coda','in_corso','attesa')")
    if a.get("prove") == "solo":
        dove.append("e.secco=1")
    elif a.get("prove") != "tutte":
        dove.append("e.secco=0")
    q = " ".join((a.get("contatto") or "").split())[:60]
    if q.isdigit():
        dove.append("e.contatto_id=?")
        par.append(int(q))
    elif q:
        for parola in q.split()[:4]:
            dove.append("(c.nome like ? or c.cognome like ? or c.email like ?)")
            par += [f"%{parola}%"] * 3
    for k, op in (("dal", ">="), ("al", "<=")):
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.get(k) or ""):
            dove.append(f"substr(e.creata,1,10){op}?")
            par.append(a[k])
    pagina = max(0, int(a["pagina"])) if (a.get("pagina") or "").isdigit() else 0
    rr = righe("select e.id, e.flusso_id, f.nome flusso, e.contatto_id, trim(c.nome || ' ' || c.cognome) contatto, e.modo, e.stato, e.secco, e.creata, e.finita, "
               "e.errore, e.scadenza, e.nodo, (select count(*) from automazioni_passi p where p.esecuzione_id=e.id and p.tipo<>'innesco') passi "
               "from automazioni_esecuzioni e left join automazioni_flussi f on f.id=e.flusso_id left join contatti c on c.id=e.contatto_id "
               f"where {' and '.join(dove)} order by e.id desc limit 51 offset ?", par + [pagina * 50])
    valori = list(segreti_tutti().values())
    for r in rr:
        r["scadenza"] = _ora(r["scadenza"]) if r["scadenza"] else None
        r["errore"] = maschera(r["errore"], valori) if r["errore"] else None
        r["flusso"] = r["flusso"] or "(flusso eliminato)"
    return jsonify(esecuzioni=rr[:50], altre=len(rr) > 50, pagina=pagina)


@bp.route("/api/automazioni/esecuzioni/<int:eid>")
@solo_team
def api_esecuzione(eid):
    d = _dettaglio_esecuzione(eid)
    return jsonify(d) if d else errore("Questa esecuzione non c'è più.", 404)


@bp.route("/api/automazioni/esecuzioni/<int:eid>/annulla", methods=["POST"])
@solo_team
def api_esecuzione_annulla(eid):
    """Annulla un'esecuzione in attesa (o toglie la persona dal flusso): non farà i passi che restavano."""
    n = db().execute("update automazioni_esecuzioni set stato='annullata', errore=?, scadenza=null, attende=null, presa=null, finita=?, aggiornata=? "
                     "where id=? and stato in ('coda','attesa')", (f"Annullata da {g.utente['nome']}.", _ora(), _ora(), eid)).rowcount
    if n:
        db().execute("update automazioni_passi set stato='saltato', fine=?, errore='attesa annullata' where esecuzione_id=? and stato='attesa'", (_ora(), eid))
    db().commit()
    if not n:
        return errore("Non si può annullare: questa esecuzione non è in attesa (forse è appena finita). Ricarica la cronologia.", 409)
    registro("flusso: esecuzione annullata", f"esecuzione {eid}")
    return jsonify(_dettaglio_esecuzione(eid))


@bp.route("/api/automazioni/esecuzioni/<int:eid>/riprova", methods=["POST"])
@solo_team
def api_esecuzione_riprova(eid):
    """«Riprova da qui»: l'esecuzione riparte dal passo indicato, con le variabili che aveva."""
    e = una("select * from automazioni_esecuzioni where id=?", (eid,))
    if not e:
        return errore("Questa esecuzione non c'è più.", 404)
    if e["secco"]:
        return errore("Questa era una prova: per rifarla usa di nuovo «Prova il flusso».")
    if e["stato"] not in ("errore", "da_rivedere", "annullata"):
        return errore("Si può riprovare solo un'esecuzione finita con un errore, annullata o da rivedere.", 409)
    p = una("select nodo from automazioni_passi where id=? and esecuzione_id=? and tipo<>'innesco'", (_corpo().get("passo"), eid))
    if not p:
        return errore("Scegli da quale passo ripartire.")
    f = _flusso(e["flusso_id"])
    if not f or p["nodo"] not in _mappa(f["grafo"]):
        return errore("Quel passo non c'è più nel flusso: non si può ripartire da lì.", 409)
    if f["stato"] != "attivo":
        return errore("Il flusso è in bozza: attivalo e poi riprova.", 409)
    ctx = _json(e["contesto"], {})
    ctx["tent"], ctx["n"] = {}, 0
    n = db().execute("update automazioni_esecuzioni set stato='coda', scadenza=?, nodo=?, passo_id=null, attende=null, errore=null, finita=null, presa=null, contesto=?, aggiornata=? "
                     "where id=? and stato=?", (adesso(), p["nodo"], _js(ctx), _ora(), eid, e["stato"])).rowcount
    db().commit()
    if not n:
        return errore("L'esecuzione è cambiata nel frattempo: ricarica la cronologia.", 409)
    registro("flusso: riprova da un passo", f"esecuzione {eid}, passo {p['nodo']}")
    SVEGLIA.set()
    return jsonify(_dettaglio_esecuzione(eid))


@bp.route("/api/automazioni/dentro")
@solo_team
def api_dentro():
    """Chi è dentro un flusso in questo momento."""
    a, dove, par = request.args, "", []
    if (a.get("flusso") or "").isdigit():
        dove, par = " and e.flusso_id=?", [int(a["flusso"])]
    rr = righe("select e.id, e.flusso_id, f.nome flusso, f.grafo, e.contatto_id, trim(c.nome || ' ' || c.cognome) contatto, c.email, e.stato, e.nodo, e.scadenza, e.attende, e.creata "
               "from automazioni_esecuzioni e join automazioni_flussi f on f.id=e.flusso_id left join contatti c on c.id=e.contatto_id "
               f"where e.secco=0 and e.stato in ('coda','in_corso','attesa'){dove} order by e.id desc limit 300", par)
    for r in rr:
        nodo = _mappa(_json(r.pop("grafo"), {})).get(r["nodo"])
        att = _json(r.pop("attende"), {})
        r["passo"] = _etichetta_nodo(nodo) if nodo else ""
        r["perche"] = ("aspetta un evento" if att.get("evento") else "riprova dopo un errore" if att.get("ritenta") else "in attesa" if r["stato"] == "attesa" else "in fila")
        r["scadenza"] = _ora(r["scadenza"]) if r["scadenza"] else None
    return jsonify(dentro=rr)


@bp.route("/api/automazioni/rivedere")
@solo_team
def api_rivedere():
    """Flussi con riferimenti rotti (un'azione o un evento che non esiste più) o con esecuzioni finite male."""
    _allinea()
    out = []
    for r in righe("select id from automazioni_flussi order by nome collate nocase"):
        f = _flusso(r["id"])
        pr = [p["testo"] for p in problemi(f["grafo"], f["id"])]
        guai = righe("select id, stato, errore, creata from automazioni_esecuzioni where flusso_id=? and secco=0 and stato in ('errore','da_rivedere') and creata_ts>? "
                     "order by id desc limit 5", (f["id"], adesso() - 14 * 86400))
        if pr or guai:
            n = una("select count(*) n from automazioni_esecuzioni where flusso_id=? and secco=0 and stato in ('errore','da_rivedere') and creata_ts>?", (f["id"], adesso() - 14 * 86400))["n"]
            valori = list(segreti_tutti().values())
            for x in guai:
                x["errore"] = maschera(x["errore"], valori) if x["errore"] else None
            out.append(dict(id=f["id"], nome=f["nome"], stato=f["stato"], problemi=pr, errori=n, ultime=guai))
    return jsonify(flussi=out)


@bp.route("/api/automazioni/ferma", methods=["POST"])
@solo_team
def api_ferma():
    """L'interruttore generale: da fermo non parte niente e niente va avanti; chi era in attesa resta dov'è."""
    fermo = bool(_corpo().get("fermo"))
    nucleo.metti_imp("automazioni_ferme", "1" if fermo else "0")
    registro("automazioni: FERMA TUTTO" if fermo else "automazioni: riaccese", "")
    if not fermo:
        SVEGLIA.set()
    return jsonify(fermo=fermo)


# ---- catalogo per l'editor

@bp.route("/api/automazioni/flussi/catalogo")
@solo_team
def api_flussi_catalogo():
    _allinea()
    azioni = [dict(nome=a["nome"], etichetta=a["etichetta"], parametri=[{**{k: v for k, v in p.items() if k != "scelte"}, "scelte": _scelte(p)} for p in a["parametri"]])
              for a in nucleo.AZIONI.values()]
    campi = [dict(chiave="contatto." + k, etichetta=v, gruppo="Contatto") for k, v in CAMPI_CONTATTO.items()]
    campi += [dict(chiave="contatto." + c["chiave"], etichetta=c["nome"], gruppo=c.get("cartella") or "Campi personalizzati") for c in _campi_personali()]
    flussi = [dict(id=r["id"], nome=r["nome"], chiamabile='"da_flusso"' in r["grafo"]) for r in righe("select id, nome, grafo from automazioni_flussi order by nome collate nocase")]
    return jsonify(inneschi=sorted(nucleo.INNESCHI.values(), key=lambda i: i["etichetta"].lower()), azioni=sorted(azioni, key=lambda a: a["etichetta"].lower()),
                   tipi=TIPI, generi=GENERI, operatori=OPERATORI, campi=campi, sorgenti=sorgenti_data(), elenchi=elenchi_salvati(),
                   etichette=[r["nome"] for r in righe("select nome from etichette order by nome collate nocase limit 300")], flussi=flussi,
                   segreti=[r["nome"] for r in righe("select nome from automazioni_segreti order by nome")], funzioni=sorted(FUNZIONI),
                   stati=nucleo.STATI_CONTATTO, admin=_admin(), notifiche=bool(_modulo("notifiche")), note=_tabella("contatti_note"))


# ---------------------------------------------------------------- cassaforte delle credenziali
#
# Chiavi e token per le richieste HTTP: si scrivono, si usano con {{segreto.nome}}, non si rileggono mai.
# Le API restituiscono solo i nomi; nella cronologia e nei registri i valori sono sostituiti da •••.

@bp.route("/api/automazioni/segreti", methods=["GET", "POST"])
@solo_team
def api_segreti():
    if request.method == "POST":
        if not _admin():
            return errore("Le credenziali le può scrivere solo un amministratore.", 403)
        j = _corpo()
        nome, valore = str(j.get("nome") or "").strip(), str(j.get("valore") or "")
        if not _NOME.fullmatch(nome):
            return errore("Dai alla credenziale un nome semplice: lettere, numeri e _, senza spazi (es. chiave_crm).")
        if not 3 <= len(valore) <= 4000 or valore != valore.strip() or any(ord(c) < 32 for c in valore):
            return errore("Il valore deve avere fra 3 e 4000 caratteri, senza spazi all'inizio o alla fine e senza a capo.")
        if not una("select 1 from automazioni_segreti where nome=?", (nome,)) and una("select count(*) n from automazioni_segreti")["n"] >= 100:
            return errore("Troppe credenziali (al massimo 100): eliminane qualcuna.")
        db().execute("insert into automazioni_segreti(nome, valore, creato, aggiornato, da) values(?,?,?,?,?) "
                     "on conflict(nome) do update set valore=excluded.valore, aggiornato=excluded.aggiornato, da=excluded.da", (nome, valore, _ora(), _ora(), g.utente["nome"]))
        db().commit()
        registro("credenziale salvata", nome)      # mai il valore
    return jsonify(segreti=righe("select nome, creato, aggiornato, da from automazioni_segreti order by nome"), admin=_admin())


@bp.route("/api/automazioni/segreti/<nome>", methods=["DELETE"])
@solo_admin
def api_segreto_elimina(nome):
    n = db().execute("delete from automazioni_segreti where nome=?", (nome,)).rowcount
    db().commit()
    if not n:
        return errore("Questa credenziale non c'è più.", 404)
    registro("credenziale eliminata", nome)
    return jsonify(segreti=righe("select nome, creato, aggiornato, da from automazioni_segreti order by nome"), admin=True)


# ---------------------------------------------------------------- webhook in entrata
#
# /gancio/<token lungo casuale>: POST con JSON o con un modulo, al massimo 256 KB. La risposta è sempre la stessa,
# che il token esista o no, che la firma sia giusta o no: chi chiama non impara niente.

_GANCI_VISTI, _GANCI_IP = {}, {}


def _piatto(v, prefisso="", out=None, livello=0):
    """I percorsi dei campi di un corpo ricevuto (per aiutare la mappatura): {'persona.email': 'x@y.it', …}"""
    out = {} if out is None else out
    if len(out) >= 80 or livello > 5:
        return out
    if isinstance(v, dict):
        for k, x in list(v.items())[:60]:
            _piatto(x, f"{prefisso}.{k}" if prefisso else str(k), out, livello + 1)
    elif isinstance(v, list):
        for i, x in enumerate(v[:3]):
            _piatto(x, f"{prefisso}.{i}" if prefisso else str(i), out, livello + 1)
    else:
        out[prefisso] = _corto(_in_testo(v), 120)
    return out


def _gancio_fuori(r):
    try:
        corpo = json.loads(r["ultimo_corpo"]) if r["ultimo_corpo"] else None
    except ValueError:
        corpo = None
    return dict(indirizzo=f"{nucleo.indirizzo_base()}/gancio/{r['token']}", attivo=bool(r["attivo"]), firma=bool(r["segreto"]), intestazione=r["intestazione"],
                limite=r["limite"], ricevute=r["ricevute"], rifiutate=r["rifiutate"], ultimo_quando=r["ultimo_quando"], ultimo_corpo=corpo,
                campi=_piatto(corpo) if corpo is not None else {})


@bp.route("/api/automazioni/flussi/<int:fid>/ganci/<int:nodo>", methods=["GET", "POST"])
@solo_admin
def api_gancio(fid, nodo):
    r = una("select * from automazioni_ganci where flusso_id=? and nodo=?", (fid, nodo))
    if not r:
        return errore("Questo webhook non esiste ancora: salva il flusso con l'innesco «Webhook in entrata» e riapri.", 404)
    if request.method == "POST":
        j, d = _corpo(), db()
        az = j.get("azione")
        if az == "rigenera":      # l'indirizzo di prima smette subito di funzionare
            d.execute("update automazioni_ganci set token=? where id=?", (secrets.token_urlsafe(32), r["id"]))
        elif az in ("spegni", "accendi"):
            d.execute("update automazioni_ganci set attivo=? where id=?", (1 if az == "accendi" else 0, r["id"]))
        elif az == "firma":
            segreto, intest = str(j.get("segreto") or ""), str(j.get("intestazione") or "X-Firma").strip()
            if segreto and (len(segreto) < 16 or len(segreto) > 200 or segreto != segreto.strip()):
                return errore("Il segreto della firma deve avere fra 16 e 200 caratteri. Lascialo vuoto per togliere la firma.")
            if not re.fullmatch(r"[A-Za-z0-9-]{3,40}", intest):
                return errore("Il nome dell'intestazione può avere solo lettere, numeri e trattini (es. X-Firma).")
            d.execute("update automazioni_ganci set segreto=?, intestazione=? where id=?", (segreto, intest, r["id"]))
        elif az == "limite":
            try:
                d.execute("update automazioni_ganci set limite=? where id=?", (max(1, min(600, int(j.get("limite")))), r["id"]))
            except (TypeError, ValueError):
                return errore("Il limite è un numero di richieste al minuto, da 1 a 600.")
        elif az == "dimentica":
            d.execute("update automazioni_ganci set ultimo_corpo=null, ultimo_quando=null where id=?", (r["id"],))
        else:
            return errore("Comando non previsto.")
        d.commit()
        registro("webhook in entrata: " + str(az), f"flusso {fid}")
        r = una("select * from automazioni_ganci where id=?", (r["id"],))
    return jsonify(_gancio_fuori(r))


def _risposta_gancio(codice=200):
    return jsonify(ricevuto=True), codice


@bp.route("/gancio/<token>", methods=["POST"])
def gancio(token):
    lunghezza = request.content_length
    if lunghezza is None or lunghezza > MAX_GANCIO:
        return _risposta_gancio(413 if lunghezza else 200)
    grezzo = request.stream.read(MAX_GANCIO + 1)
    if len(grezzo) > MAX_GANCIO:
        return _risposta_gancio(413)
    ora_vera, ip = time.time(), nucleo.ip_cliente()
    _GANCI_IP[ip] = [t for t in _GANCI_IP.get(ip, []) if ora_vera - t < 60] + [ora_vera]
    if len(_GANCI_IP) > 5000:
        _GANCI_IP.clear()
    if len(_GANCI_IP[ip]) > 300 or not re.fullmatch(r"[A-Za-z0-9_-]{30,80}", token):
        return _risposta_gancio()
    r = una("select * from automazioni_ganci where token=?", (token,))
    if not r or not r["attivo"]:
        return _risposta_gancio()
    d = db()

    def rifiuta():
        d.execute("update automazioni_ganci set rifiutate=rifiutate+1 where id=?", (r["id"],))
        d.commit()
        return _risposta_gancio()
    visti = [t for t in _GANCI_VISTI.get(r["id"], []) if ora_vera - t < 60]
    _GANCI_VISTI[r["id"]] = visti + [ora_vera]
    if len(visti) >= r["limite"]:
        return rifiuta()
    if r["segreto"]:
        firma = (request.headers.get(r["intestazione"]) or "").strip()
        firma = firma[7:] if firma.lower().startswith("sha256=") else firma
        giusta = hmac.new(r["segreto"].encode(), grezzo, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(firma.lower().encode(), giusta.encode()):
            return rifiuta()
    tipo = (request.content_type or "").split(";")[0].strip().lower()
    try:
        if tipo in ("application/x-www-form-urlencoded", "multipart/form-data"):
            from urllib.parse import parse_qsl
            dati = dict(parse_qsl(grezzo.decode("utf-8", "replace"), keep_blank_values=True)[:200]) if tipo.endswith("urlencoded") else None
        else:
            dati = json.loads(grezzo.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        dati = None
    if isinstance(dati, list):
        dati = {"righe": dati}
    if not isinstance(dati, dict):
        return rifiuta()
    d.execute("update automazioni_ganci set ricevute=ricevute+1, ultimo_corpo=?, ultimo_quando=? where id=?", (_js(_pota(dati, 16000)), _ora(), r["id"]))
    d.commit()
    try:
        f = _flusso(r["flusso_id"])
        nodo = f and _mappa(f["grafo"]).get(r["nodo"])
        if nodo and f["stato"] == "attivo" and not _fermo():
            p, cid = nodo["par"], None
            mappa = p.get("mappa") or {}
            preso = {k: _corto(_in_testo(_scendi(dati, [x for x in v.split(".") if x])).strip(), 120) for k, v in mappa.items()}
            email = (preso.get("email") or "").lower()
            if email and re.fullmatch(r"[^@\s<>,;]+@[^@\s<>,;]+\.[a-z]{2,}", email):
                c = una("select id from contatti where lower(email)=?", (email,))
                if c:
                    cid = c["id"]
                elif p.get("crea", True):
                    cid = nucleo.contatto_per_email(email, preso.get("nome", ""), preso.get("cognome", ""), fonte="webhook", telefono=preso.get("telefono", ""))
            var = {}
            for v in p.get("variabili") or []:
                x = _scendi(dati, [y for y in v["percorso"].split(".") if y])
                var[v["nome"]] = _pota(x, 4000) if isinstance(x, (dict, list)) else x
            avvia(f, nodo["id"], cid, "webhook", evento=dati, var=var, chi="webhook")
    except Exception as ex:
        _nota_errore("webhook in entrata", ex)
    return _risposta_gancio()
