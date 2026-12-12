"""Campi — campi personalizzati dei contatti (in cartelle, riordinabili) e valori personalizzati (variabili della sede).

I campi li crea l'amministratore; i valori dei contatti li scrive il team dalla scheda del contatto (modulo contatti).
Ogni campo ha una chiave da usare nei testi: {{contatto.codice_fiscale}}. I valori personalizzati sono variabili
uguali per tutti: {{valore.orari_sede}}. Gli altri moduli usano sostituisci(testo, contatto_id) per riempirli.
Tutto è riservato al team: sono dati di iscrizione sindacale.
"""
import json
import math
import re
import unicodedata
from datetime import date

from flask import Blueprint, g, jsonify, request

import nucleo
from nucleo import db, errore, ora, registro, righe, schema, solo_admin, solo_team, testo, una

bp = Blueprint("campi", __name__)

schema("""
create table if not exists campi_cartelle(id integer primary key, nome text not null, ordine int not null default 0);
create table if not exists campi(id integer primary key, cartella_id int references campi_cartelle(id), nome text not null,
  chiave text unique not null, tipo text not null, opzioni text not null default '[]', ordine int not null default 0, creato text not null);
create table if not exists campi_valori(contatto_id int not null references contatti(id) on delete cascade,
  campo_id int not null references campi(id) on delete cascade, valore text not null, primary key(contatto_id, campo_id));
create index if not exists campi_valori_campo on campi_valori(campo_id, valore);
create table if not exists campi_globali(id integer primary key, nome text not null, chiave text unique not null,
  valore text not null default '', ordine int not null default 0);
""")

TIPI = {"testo": "Testo", "lungo": "Testo lungo", "numero": "Numero", "data": "Data", "sino": "Casella sì/no",
        "scelta": "Scelta singola", "multipla": "Scelta multipla", "web": "Indirizzo web"}
CON_OPZIONI = ("scelta", "multipla")
# Chiavi già usate dai dati di base del contatto: un campo personalizzato non può prenderle.
STANDARD = {"nome": "Nome", "cognome": "Cognome", "nome_completo": "Nome e cognome", "email": "Mail", "telefono": "Telefono",
            "matricola": "Matricola", "uo": "Unità operativa", "profilo": "Profilo", "stato": "Stato", "fonte": "Fonte"}
RISERVATE = set(STANDARD) | {"id", "note", "creato", "aggiornato", "etichette"}
MAX_CAMPI, MAX_OPZIONI, MAX_GLOBALI = 200, 100, 200
SI = {"1", "si", "sì", "s", "yes", "y", "true", "vero", "x", "on"}
NO = {"0", "no", "n", "false", "falso", "off"}
# I campi che una sede sindacale usa di solito: li crea il bottone «Aggiungi i campi tipici», mai da soli.
TIPICI = [
    ("Dati anagrafici", [("Codice fiscale", "testo", []), ("Residenza", "testo", [])]),
    ("Dati sindacali", [("Numero tessera", "testo", []), ("Data di iscrizione", "data", []),
                        ("Comparto", "scelta", ["Sanità pubblica", "Funzioni locali", "Funzioni centrali", "Terzo settore e sanità privata"]),
                        ("Comprensorio", "scelta", ["Padova", "Rovigo"]), ("Settore", "testo", []), ("Qualifica", "testo", [])]),
]


# ---------------------------------------------------------------- attrezzi (usati anche dal modulo contatti)

def chiave_da(nome):
    """«Codice fiscale» -> codice_fiscale"""
    s = unicodedata.normalize("NFKD", str(nome or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")[:40]


def _chiave_libera(base, tabella, riservate=()):
    base = base or "campo"
    usate = {r["chiave"] for r in righe(f"select chiave from {'campi' if tabella == 'campi' else 'campi_globali'}")} | set(riservate)
    k, n = base, 1
    while k in usate:
        n += 1
        k = f"{base[:36]}_{n}"
    return k


def _dimentica():
    g.pop("_campi", None)


def definizioni():
    """Tutti i campi personalizzati, nell'ordine delle cartelle. Ogni campo: id, nome, chiave, tipo, opzioni (lista), cartella_id, cartella."""
    if "_campi" not in g:
        cc = righe("select c.id, c.nome, c.chiave, c.tipo, c.opzioni, c.ordine, c.cartella_id, coalesce(k.nome,'Altri campi') cartella "
                   "from campi c left join campi_cartelle k on k.id=c.cartella_id order by coalesce(k.ordine, 999999), k.id, c.ordine, c.id")
        for c in cc:
            c["opzioni"] = json.loads(c["opzioni"] or "[]")
        g._campi = cc
    return g._campi


def campo(cid):
    return next((c for c in definizioni() if c["id"] == cid), None)


def pulisci(c, grezzo, largo=False):
    """Controlla e mette in forma un valore per il campo c. -> (valore come testo, errore o None). Vuoto = nessun valore.
    largo=True accetta anche le forme dei file importati: date giorno/mese/anno, sì/no scritti a parole, scelte separate da virgola."""
    tipo, nome = c["tipo"], c["nome"]
    if isinstance(grezzo, bool):
        grezzo = "1" if grezzo else "0"
    if tipo == "multipla":
        if isinstance(grezzo, list):
            voci = [str(x).strip() for x in grezzo]
        else:
            s = str(grezzo or "").strip()
            voci = [s] if s.lower() in [o.lower() for o in c["opzioni"]] else [x.strip() for x in re.split(r"[,;|\n]", s)]
        per_nome, scelte = {o.lower(): o for o in c["opzioni"]}, []
        for x in [x for x in voci if x]:
            if x.lower() not in per_nome:
                return "", f"«{x[:40]}» non è tra le scelte di «{nome}»"
            scelte.append(per_nome[x.lower()])
        return "\n".join(o for o in c["opzioni"] if o in scelte), None
    if isinstance(grezzo, (list, dict)):
        return "", f"Il valore di «{nome}» non è leggibile"
    if tipo == "lungo":
        return str(grezzo or "").strip()[:4000], None
    s = re.sub(r"\s+", " ", str("" if grezzo is None else grezzo)).strip()
    if not s:
        return "", None
    if tipo == "scelta":
        for o in c["opzioni"]:
            if o.lower() == s.lower():
                return o, None
        return "", f"«{s[:40]}» non è tra le scelte di «{nome}»"
    if tipo == "sino":
        k = s.lower()
        return ("1", None) if k in SI else ("0", None) if k in NO else ("", f"«{nome}» vuole sì oppure no")
    if tipo == "numero":
        n = s.replace(" ", "").replace("€", "")
        if "," in n:
            n = n.replace(".", "").replace(",", ".")
        try:
            x = float(n)
            if not math.isfinite(x) or abs(x) > 1e15:
                raise ValueError
        except ValueError:
            return "", f"«{nome}» vuole un numero"
        return (str(int(x)) if x == int(x) else ("%.6f" % x).rstrip("0").rstrip(".")), None
    if tipo == "data":
        m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})(?:[T ].*)?", s) if largo else re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", s)
        a = m and (m.group(1), m.group(2), m.group(3))
        if not a and largo:
            m = re.fullmatch(r"(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{4})(?:\s.*)?", s)
            a = m and (m.group(3), m.group(2), m.group(1))
        try:
            return date(int(a[0]), int(a[1]), int(a[2])).isoformat(), None
        except (TypeError, ValueError):
            return "", f"«{nome}» vuole una data" + (" (giorno/mese/anno)" if largo else "")
    if tipo == "web":
        if not re.match(r"https?://", s, re.I):
            if not re.fullmatch(r"[\w.-]+\.[a-z]{2,}(/\S*)?", s, re.I):
                return "", f"«{nome}» vuole un indirizzo web, per esempio https://www.esempio.it"
            s = "https://" + s
        if " " in s or len(s) > 500 or not re.fullmatch(r"https?://[^\s/]+\.[^\s/]+(/\S*)?", s, re.I):
            return "", f"«{nome}» vuole un indirizzo web, per esempio https://www.esempio.it"
        return s, None
    return s[:300], None


def mostra(c, v):
    """Il valore come lo legge una persona."""
    v = v or ""
    if not v:
        return ""
    if c["tipo"] == "sino":
        return "Sì" if v == "1" else "No"
    if c["tipo"] == "data" and re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
        return f"{v[8:10]}/{v[5:7]}/{v[0:4]}"
    if c["tipo"] == "multipla":
        return ", ".join(v.split("\n"))
    return v


def valori_di(contatto_id):
    """{campo_id: valore} di un contatto."""
    return {r["campo_id"]: r["valore"] for r in righe("select campo_id, valore from campi_valori where contatto_id=?", (contatto_id,))}


def metti_valori(contatto_id, valori, conferma=True):
    """valori: {campo_id: valore già pulito}. Il valore vuoto toglie la riga."""
    d = db()
    for k, v in valori.items():
        if v == "":
            d.execute("delete from campi_valori where contatto_id=? and campo_id=?", (contatto_id, k))
        else:
            d.execute("insert into campi_valori(contatto_id, campo_id, valore) values(?,?,?) "
                      "on conflict(contatto_id, campo_id) do update set valore=excluded.valore", (contatto_id, k, v))
    if conferma:
        d.commit()


def leggi_valori(j):
    """Da {id o chiave del campo: valore} a {campo_id: valore pulito}. -> (dict, errore o None)"""
    per_id = {str(c["id"]): c for c in definizioni()}
    per_chiave = {c["chiave"]: c for c in definizioni()}
    out = {}
    for k, v in (j or {}).items() if isinstance(j, dict) else []:
        c = per_id.get(str(k)) or per_chiave.get(str(k))
        if not c:
            return out, "Uno dei campi non esiste più: ricarica la pagina."
        out[c["id"]], err = pulisci(c, v)
        if err:
            return out, err + "."
    return out, None


def scheda(contatto_id):
    """Per la scheda del contatto: [{cartella, campi: [{id, nome, chiave, tipo, opzioni, valore, mostra}]}]"""
    vv, out = valori_di(contatto_id), []
    for c in definizioni():
        if not out or out[-1]["cartella_id"] != c["cartella_id"]:
            out.append(dict(cartella_id=c["cartella_id"], cartella=c["cartella"], campi=[]))
        v = vv.get(c["id"], "")
        out[-1]["campi"].append(dict(id=c["id"], nome=c["nome"], chiave=c["chiave"], tipo=c["tipo"], opzioni=c["opzioni"], valore=v, mostra=mostra(c, v)))
    return out


def crea_campo(nome, tipo="testo", cartella="", opzioni=()):
    """Crea un campo (e la cartella, se non c'è). Se un campo con lo stesso nome esiste già restituisce quello. -> dict del campo.
    Non fa commit: lo fa chi chiama."""
    nome = re.sub(r"\s+", " ", str(nome or "")).strip()[:60]
    for c in definizioni():
        if c["nome"].lower() == nome.lower():
            return c
    d, kid = db(), None
    cartella = re.sub(r"\s+", " ", str(cartella or "")).strip()[:60]
    if cartella:
        k = una("select id from campi_cartelle where nome=? collate nocase", (cartella,))
        kid = k["id"] if k else d.execute("insert into campi_cartelle(nome, ordine) values(?, (select coalesce(max(ordine),0)+1 from campi_cartelle))", (cartella,)).lastrowid
    chiave = _chiave_libera(chiave_da(nome), "campi", RISERVATE)
    cid = d.execute("insert into campi(cartella_id, nome, chiave, tipo, opzioni, ordine, creato) values(?,?,?,?,?,(select coalesce(max(ordine),0)+1 from campi),?)",
                    (kid, nome, chiave, tipo if tipo in TIPI else "testo", json.dumps(list(opzioni), ensure_ascii=False), ora())).lastrowid
    _dimentica()
    return campo(cid)


# ---------------------------------------------------------------- sostituzione nei testi

SEGNAPOSTO = re.compile(r"\{\{\s*(contatto|valore)\.([A-Za-z0-9_]+)\s*(?:\|([^{}]*))?\}\}")


def variabili():
    """Le chiavi che si possono scrivere nei testi: [dict(chiave='{{contatto.nome}}', etichetta, gruppo)]"""
    out = [dict(chiave="{{contatto.%s}}" % k, etichetta=n, gruppo="Dati del contatto") for k, n in STANDARD.items()]
    out += [dict(chiave="{{contatto.%s}}" % c["chiave"], etichetta=c["nome"], gruppo=c["cartella"]) for c in definizioni()]
    out += [dict(chiave="{{valore.%s}}" % r["chiave"], etichetta=r["nome"], gruppo="Valori personalizzati")
            for r in righe("select nome, chiave from campi_globali order by ordine, id")]
    return out


def sostituisci(testo_, contatto_id=None):
    """Riempie {{contatto.chiave}} (dati di base e campi personalizzati) e {{valore.chiave}} dentro un testo.

    - {{contatto.nome | amica}}: dopo la barra c'è il testo di riserva, usato quando il dato è vuoto o non c'è un contatto.
    - Una chiave che non esiste resta scritta com'è, così l'errore si vede.
    - Il risultato è testo semplice: chi lo mette in una pagina HTML deve passarlo dal suo filtro."""
    t = str(testo_ or "")
    if "{{" not in t:
        return t
    globali = {r["chiave"]: r["valore"] for r in righe("select chiave, valore from campi_globali")}
    personali = {c["chiave"]: c for c in definizioni()}
    dati = {}
    if contatto_id:
        c = una("select * from contatti where id=?", (contatto_id,))
        if c:
            dati = {k: c.get(k) or "" for k in STANDARD if k != "nome_completo"}
            dati["nome_completo"] = f"{c['nome'] or ''} {c['cognome'] or ''}".strip()
            dati["stato"] = nucleo.STATI_CONTATTO.get(c["stato"], c["stato"] or "")
            vv = valori_di(contatto_id)
            for k, campo_ in personali.items():
                dati[k] = mostra(campo_, vv.get(campo_["id"], ""))

    def cambia(m):
        tipo, chiave, riserva = m.group(1), m.group(2).lower(), (m.group(3) or "").strip()
        if tipo == "valore":
            return (globali[chiave] or riserva) if chiave in globali else m.group(0)
        if chiave not in STANDARD and chiave not in personali:
            return m.group(0)
        return str(dati.get(chiave) or "") or riserva
    return SEGNAPOSTO.sub(cambia, t)


# ---------------------------------------------------------------- rotte: elenco

def _json():
    j = request.get_json(silent=True)
    return j if isinstance(j, dict) else {}


def _tutto():
    _dimentica()
    usi = {r["campo_id"]: r["n"] for r in righe("select campo_id, count(*) n from campi_valori group by campo_id")}
    cartelle = [dict(k, campi=[]) for k in righe("select id, nome, ordine from campi_cartelle order by ordine, id")]
    per_id = {k["id"]: k for k in cartelle}
    sciolti = dict(id=None, nome="Altri campi", ordine=999999, campi=[])
    for c in definizioni():
        (per_id.get(c["cartella_id"]) or sciolti)["campi"].append(
            dict(id=c["id"], nome=c["nome"], chiave=c["chiave"], tipo=c["tipo"], opzioni=c["opzioni"], cartella_id=c["cartella_id"], usato=usi.get(c["id"], 0)))
    if sciolti["campi"]:
        cartelle.append(sciolti)
    return dict(cartelle=cartelle, tipi=list(TIPI.items()), standard=list(STANDARD.items()),
                valori=righe("select id, nome, chiave, valore from campi_globali order by ordine, id"),
                tipici=[n for _, cc in TIPICI for n, _, _ in cc])


@bp.route("/api/campi")
@solo_team
def elenco():
    return jsonify(_tutto())


# ---------------------------------------------------------------- rotte: cartelle

@bp.route("/api/campi/cartelle", methods=["POST"])
@solo_admin
def cartella_crea():
    nome = testo(_json(), "nome", 60)
    if not nome:
        return errore("Scrivi il nome della cartella.")
    if una("select 1 from campi_cartelle where nome=? collate nocase", (nome,)):
        return errore("C'è già una cartella con questo nome.", 409)
    cur = db().execute("insert into campi_cartelle(nome, ordine) values(?, (select coalesce(max(ordine),0)+1 from campi_cartelle))", (nome,))
    db().commit()
    return jsonify(ok=True, id=cur.lastrowid)


@bp.route("/api/campi/cartelle/<int:kid>", methods=["POST"])
@solo_admin
def cartella_modifica(kid):
    nome = testo(_json(), "nome", 60)
    if not una("select 1 from campi_cartelle where id=?", (kid,)):
        return errore("Questa cartella non c'è più.", 404)
    if not nome:
        return errore("Scrivi il nome della cartella.")
    if una("select 1 from campi_cartelle where nome=? collate nocase and id<>?", (nome, kid)):
        return errore("C'è già una cartella con questo nome.", 409)
    db().execute("update campi_cartelle set nome=? where id=?", (nome, kid))
    db().commit()
    return jsonify(ok=True)


@bp.route("/api/campi/cartelle/<int:kid>", methods=["DELETE"])
@solo_admin
def cartella_elimina(kid):
    if not una("select 1 from campi_cartelle where id=?", (kid,)):
        return errore("Questa cartella non c'è più.", 404)
    if una("select 1 from campi where cartella_id=?", (kid,)):
        return errore("La cartella non è vuota: sposta o elimina prima i suoi campi.", 409)
    db().execute("delete from campi_cartelle where id=?", (kid,))
    db().commit()
    return jsonify(ok=True)


# ---------------------------------------------------------------- rotte: campi

def _leggi_opzioni(j):
    oo = j.get("opzioni")
    if isinstance(oo, str):
        oo = re.split(r"[\n;]", oo)
    out = []
    for o in oo if isinstance(oo, list) else []:
        o = re.sub(r"\s+", " ", str(o)).strip()[:80]
        if o and o.lower() not in [x.lower() for x in out]:
            out.append(o)
    return out[:MAX_OPZIONI]


def _cartella_valida(j):
    k = j.get("cartella_id")
    if k in ("", None, 0, "0"):
        return None, None
    if str(k).isdigit() and una("select 1 from campi_cartelle where id=?", (int(k),)):
        return int(k), None
    return None, "La cartella scelta non c'è più."


@bp.route("/api/campi", methods=["POST"])
@solo_admin
def campo_crea():
    j = _json()
    nome, tipo = testo(j, "nome", 60), testo(j, "tipo", 20)
    if not nome:
        return errore("Scrivi il nome del campo.")
    if tipo not in TIPI:
        return errore("Scegli il tipo del campo.")
    if any(c["nome"].lower() == nome.lower() for c in definizioni()):
        return errore("C'è già un campo con questo nome.", 409)
    if len(definizioni()) >= MAX_CAMPI:
        return errore(f"Hai già {MAX_CAMPI} campi: elimina quelli che non servono prima di crearne altri.")
    opzioni = _leggi_opzioni(j) if tipo in CON_OPZIONI else []
    if tipo in CON_OPZIONI and len(opzioni) < 2:
        return errore("Scrivi almeno due scelte, una per riga.")
    kid, err = _cartella_valida(j)
    if err:
        return errore(err)
    chiave = chiave_da(testo(j, "chiave", 40) or nome)
    if not chiave:
        return errore("Il nome deve avere almeno una lettera o un numero.")
    if testo(j, "chiave", 40) and (chiave in RISERVATE or una("select 1 from campi where chiave=?", (chiave,))):
        return errore(f"La chiave «{chiave}» è già usata: scegline un'altra.", 409)
    chiave = _chiave_libera(chiave, "campi", RISERVATE)
    cur = db().execute("insert into campi(cartella_id, nome, chiave, tipo, opzioni, ordine, creato) values(?,?,?,?,?,(select coalesce(max(ordine),0)+1 from campi),?)",
                       (kid, nome, chiave, tipo, json.dumps(opzioni, ensure_ascii=False), ora()))
    db().commit()
    _dimentica()
    registro("creato campo dei contatti", f"{nome} ({TIPI[tipo]})")
    return jsonify(ok=True, id=cur.lastrowid, chiave=chiave)


@bp.route("/api/campi/<int:cid>", methods=["POST"])
@solo_admin
def campo_modifica(cid):
    """Si cambiano nome, cartella e scelte. Tipo e chiave restano: la chiave può essere già scritta nei testi."""
    c, j = campo(cid), _json()
    if not c:
        return errore("Questo campo non c'è più.", 404)
    nome = testo(j, "nome", 60) if "nome" in j else c["nome"]
    if not nome:
        return errore("Scrivi il nome del campo.")
    if any(x["nome"].lower() == nome.lower() and x["id"] != cid for x in definizioni()):
        return errore("C'è già un campo con questo nome.", 409)
    kid = c["cartella_id"]
    if "cartella_id" in j:
        kid, err = _cartella_valida(j)
        if err:
            return errore(err)
    opzioni = c["opzioni"]
    if "opzioni" in j and c["tipo"] in CON_OPZIONI:
        opzioni = _leggi_opzioni(j)
        if len(opzioni) < 2:
            return errore("Scrivi almeno due scelte, una per riga.")
    db().execute("update campi set nome=?, cartella_id=?, opzioni=? where id=?", (nome, kid, json.dumps(opzioni, ensure_ascii=False), cid))
    db().commit()
    _dimentica()
    return jsonify(ok=True)


@bp.route("/api/campi/<int:cid>", methods=["DELETE"])
@solo_admin
def campo_elimina(cid):
    c = campo(cid)
    if not c:
        return errore("Questo campo non c'è più.", 404)
    n = una("select count(*) n from campi_valori where campo_id=?", (cid,))["n"]
    d = db()
    d.execute("delete from campi_valori where campo_id=?", (cid,))
    d.execute("delete from campi where id=?", (cid,))
    d.commit()
    _dimentica()
    registro("eliminato campo dei contatti", f"{c['nome']}: cancellati i valori di {n} contatti")
    return jsonify(ok=True, valori_cancellati=n)


@bp.route("/api/campi/ordine", methods=["POST"])
@solo_admin
def ordine():
    """{cartelle: [{id, campi: [id…]}]}: l'ordine delle cartelle e, dentro ognuna, dei campi (che possono cambiare cartella)."""
    cc = _json().get("cartelle")
    if not isinstance(cc, list):
        return errore("L'ordine non è leggibile: ricarica la pagina.")
    d = db()
    cartelle = {r["id"] for r in righe("select id from campi_cartelle")}
    campi_ = {c["id"] for c in definizioni()}
    for i, k in enumerate(cc[:500]):
        if not isinstance(k, dict):
            continue
        kid = k.get("id") if k.get("id") in cartelle else None
        if kid:
            d.execute("update campi_cartelle set ordine=? where id=?", (i + 1, kid))
        for n, cid in enumerate(k.get("campi") if isinstance(k.get("campi"), list) else []):
            if cid in campi_:
                d.execute("update campi set ordine=?, cartella_id=? where id=?", (n + 1, kid, cid))
    d.commit()
    _dimentica()
    return jsonify(ok=True)


@bp.route("/api/campi/tipici", methods=["POST"])
@solo_admin
def tipici():
    """Crea i campi tipici di una sede sindacale che mancano. Si può premere più volte: non fa doppioni."""
    prima = {c["nome"].lower() for c in definizioni()}
    creati = []
    for cartella, cc in TIPICI:
        for nome, tipo, opzioni in cc:
            if nome.lower() not in prima:
                crea_campo(nome, tipo, cartella, opzioni)
                creati.append(nome)
    db().commit()
    if creati:
        registro("creati i campi tipici", ", ".join(creati))
    return jsonify(ok=True, creati=creati)


# ---------------------------------------------------------------- rotte: valori personalizzati

def _leggi_globale(j, prima=None):
    nome = testo(j, "nome", 60) if "nome" in j or not prima else prima["nome"]
    valore = str(j.get("valore") or "").strip()[:2000] if "valore" in j or not prima else prima["valore"]
    return nome, valore, (None if nome else "Scrivi il nome del valore.")


@bp.route("/api/campi/valori", methods=["POST"])
@solo_admin
def globale_crea():
    j = _json()
    nome, valore, err = _leggi_globale(j)
    if err:
        return errore(err)
    if una("select 1 from campi_globali where nome=? collate nocase", (nome,)):
        return errore("C'è già un valore con questo nome.", 409)
    if una("select count(*) n from campi_globali")["n"] >= MAX_GLOBALI:
        return errore(f"Hai già {MAX_GLOBALI} valori: elimina quelli che non servono.")
    chiave = chiave_da(testo(j, "chiave", 40) or nome)
    if not chiave:
        return errore("Il nome deve avere almeno una lettera o un numero.")
    if testo(j, "chiave", 40) and una("select 1 from campi_globali where chiave=?", (chiave,)):
        return errore(f"La chiave «{chiave}» è già usata: scegline un'altra.", 409)
    chiave = _chiave_libera(chiave, "campi_globali")
    cur = db().execute("insert into campi_globali(nome, chiave, valore, ordine) values(?,?,?,(select coalesce(max(ordine),0)+1 from campi_globali))", (nome, chiave, valore))
    db().commit()
    return jsonify(ok=True, id=cur.lastrowid, chiave=chiave)


@bp.route("/api/campi/valori/<int:vid>", methods=["POST"])
@solo_admin
def globale_modifica(vid):
    prima = una("select * from campi_globali where id=?", (vid,))
    if not prima:
        return errore("Questo valore non c'è più.", 404)
    nome, valore, err = _leggi_globale(_json(), prima)
    if err:
        return errore(err)
    if una("select 1 from campi_globali where nome=? collate nocase and id<>?", (nome, vid)):
        return errore("C'è già un valore con questo nome.", 409)
    db().execute("update campi_globali set nome=?, valore=? where id=?", (nome, valore, vid))
    db().commit()
    return jsonify(ok=True)


@bp.route("/api/campi/valori/<int:vid>", methods=["DELETE"])
@solo_admin
def globale_elimina(vid):
    if not una("select 1 from campi_globali where id=?", (vid,)):
        return errore("Questo valore non c'è più.", 404)
    db().execute("delete from campi_globali where id=?", (vid,))
    db().commit()
    return jsonify(ok=True)


@bp.route("/api/campi/prova", methods=["POST"])
@solo_team
def prova():
    """Fa vedere come viene un testo con le chiavi riempite. contatto_id: un id, oppure «esempio» per l'ultimo contatto toccato."""
    j = _json()
    t, cid, chi = str(j.get("testo") or "")[:4000], j.get("contatto_id"), ""
    if cid == "esempio":
        c = una("select id from contatti order by aggiornato desc, id desc limit 1")
        cid = c["id"] if c else None
    cid = int(cid) if str(cid or "").isdigit() else None
    if cid:
        c = una("select nome, cognome, email from contatti where id=?", (cid,))
        if not c:
            return errore("Questo contatto non c'è più.", 404)
        chi = f"{c['cognome'] or ''} {c['nome'] or ''}".strip() or c["email"] or "Senza nome"
    return jsonify(testo=sostituisci(t, cid), contatto=chi, variabili=variabili())
