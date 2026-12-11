"""Agenda del tavolo: trattative con la controparte, punti, incontri, impegni. Solo per il team."""
import io
import os
import secrets
from datetime import date, timedelta
from xml.sax.saxutils import escape

from flask import Blueprint, g, jsonify, request, send_file

from nucleo import FILE, db, errore, ora, oggi, registro, righe, riquadro, schema, solo_team, testo, una

bp = Blueprint("tavolo", __name__)
CARTELLA = os.path.join(FILE, "tavolo")
MAX_ALLEGATO = 20 * 1024 * 1024

STATI_PUNTO = {"da_porre": "Da porre", "posto": "Posto", "discussione": "In discussione", "ottenuto": "Ottenuto",
               "parziale": "Ottenuto in parte", "respinto": "Respinto"}
APERTI = ("da_porre", "posto", "discussione")
PRIORITA = {"alta": "Alta", "media": "Media", "bassa": "Bassa"}
STATI_IMPEGNO = {"aperto": "Aperto", "mantenuto": "Mantenuto", "non_mantenuto": "Non mantenuto"}
CHI = {"noi": "Noi", "controparte": "Controparte", "persona": "Una persona"}

schema("""
create table if not exists tavolo_trattative(id integer primary key, titolo text not null, controparte text not null default '',
  descrizione text not null default '', stato text not null default 'aperta', creata text not null, aggiornata text not null, autore text);
create table if not exists tavolo_punti(id integer primary key, trattativa_id int not null references tavolo_trattative(id) on delete cascade,
  richiesta text not null, nostra text not null default '', loro text not null default '', stato text not null default 'da_porre',
  priorita text not null default 'media', note text not null default '', creato text not null, aggiornato text not null);
create index if not exists tavolo_punti_t on tavolo_punti(trattativa_id);
create table if not exists tavolo_incontri(id integer primary key, trattativa_id int not null references tavolo_trattative(id) on delete cascade,
  data text not null, luogo text not null default '', presenti text not null default '', verbale text not null default '',
  creato text not null, autore text);
create index if not exists tavolo_incontri_t on tavolo_incontri(trattativa_id);
create table if not exists tavolo_storia(id integer primary key, punto_id int not null references tavolo_punti(id) on delete cascade,
  quando text not null, autore text, da text, a text not null, nota text not null default '',
  incontro_id int references tavolo_incontri(id) on delete set null);
create index if not exists tavolo_storia_p on tavolo_storia(punto_id);
create table if not exists tavolo_discussi(incontro_id int not null references tavolo_incontri(id) on delete cascade,
  punto_id int not null references tavolo_punti(id) on delete cascade, detto text not null default '', primary key(incontro_id, punto_id));
create table if not exists tavolo_allegati(id integer primary key, incontro_id int not null references tavolo_incontri(id) on delete cascade,
  nome text not null, file text not null, peso int not null default 0, caricato text not null, autore text);
create table if not exists tavolo_impegni(id integer primary key, trattativa_id int not null references tavolo_trattative(id) on delete cascade,
  chi text not null default 'controparte', chi_nome text not null default '', cosa text not null, scadenza text,
  stato text not null default 'aperto', punto_id int references tavolo_punti(id) on delete set null,
  incontro_id int references tavolo_incontri(id) on delete set null, creato text not null, chiuso_il text, autore text);
create index if not exists tavolo_impegni_t on tavolo_impegni(trattativa_id);
""")


def _lungo(j, campo, n=6000):
    """Testo lungo: tiene gli a capo (testo() del nucleo va bene solo per le righe singole)."""
    return str((j or {}).get(campo) or "").replace("\r\n", "\n").strip()[:n]


def _data(v):
    """Data ISO valida oppure None."""
    try:
        return date.fromisoformat(str(v or "")[:10]).isoformat()
    except ValueError:
        return None


def _gma(iso):
    return f"{iso[8:10]}/{iso[5:7]}/{iso[:4]}" if iso else ""


def _trattativa(tid):
    return una("select * from tavolo_trattative where id=?", (tid,))


def _tocca(tid):
    db().execute("update tavolo_trattative set aggiornata=? where id=?", (ora(), tid))


def _chi(i, controparte=""):
    if i["chi"] == "noi":
        return "Noi"
    if i["chi"] == "persona":
        return i["chi_nome"] or "Una persona"
    return controparte or "Controparte"


def _scaduto(i):
    return i["stato"] == "aperto" and bool(i["scadenza"]) and i["scadenza"] < oggi()


def _giorni(scadenza):
    """Giorni che mancano alla scadenza (negativi se è passata)."""
    return (date.fromisoformat(scadenza) - date.fromisoformat(oggi())).days


def _storia(punto_id, da, a, nota="", incontro_id=None):
    db().execute("insert into tavolo_storia(punto_id, quando, autore, da, a, nota, incontro_id) values(?,?,?,?,?,?,?)",
                 (punto_id, ora(), g.utente["nome"], da, a, nota[:500], incontro_id))


# ---------------------------------------------------------------- lettura di una trattativa intera

def _dettaglio(tid):
    t = _trattativa(tid)
    if not t:
        return None
    punti = righe("select * from tavolo_punti where trattativa_id=? order by case priorita when 'alta' then 0 when 'media' then 1 else 2 end, id", (tid,))
    storia = righe("select s.*, i.data incontro_data from tavolo_storia s join tavolo_punti p on p.id=s.punto_id "
                   "left join tavolo_incontri i on i.id=s.incontro_id where p.trattativa_id=? order by s.id", (tid,))
    for p in punti:
        p["storia"] = [s for s in storia if s["punto_id"] == p["id"]]
    richiesta = {p["id"]: p["richiesta"] for p in punti}
    incontri = righe("select * from tavolo_incontri where trattativa_id=? order by data desc, id desc", (tid,))
    discussi = righe("select d.* from tavolo_discussi d join tavolo_incontri i on i.id=d.incontro_id where i.trattativa_id=?", (tid,))
    allegati = righe("select a.id, a.incontro_id, a.nome, a.peso, a.caricato from tavolo_allegati a join tavolo_incontri i on i.id=a.incontro_id "
                     "where i.trattativa_id=? order by a.id", (tid,))
    for i in incontri:
        i["discussi"] = [dict(punto_id=d["punto_id"], detto=d["detto"], richiesta=richiesta.get(d["punto_id"], "")) for d in discussi if d["incontro_id"] == i["id"]]
        i["allegati"] = [a for a in allegati if a["incontro_id"] == i["id"]]
    impegni = righe("select * from tavolo_impegni where trattativa_id=?", (tid,))
    date_incontri = {i["id"]: i["data"] for i in incontri}
    for i in impegni:
        i.update(chi_testo=_chi(i, t["controparte"]), scaduto=_scaduto(i), giorni=_giorni(i["scadenza"]) if i["scadenza"] else None,
                 punto=richiesta.get(i["punto_id"], ""), incontro_data=date_incontri.get(i["incontro_id"], ""))
    # prima gli aperti (scaduti in testa, poi per scadenza, senza scadenza in fondo), poi i chiusi
    impegni.sort(key=lambda i: (i["stato"] != "aperto", i["scadenza"] or "9999", i["id"]))
    return dict(trattativa=t, punti=punti, incontri=incontri, impegni=impegni, linea=_linea(t, punti, storia, incontri, impegni),
                stati_punto=STATI_PUNTO, priorita=PRIORITA, stati_impegno=STATI_IMPEGNO, scaduti=_n_scaduti())


def _linea(t, punti, storia, incontri, impegni):
    """Linea del tempo: incontri, cambi di stato dei punti e impegni, dal più recente."""
    richiesta = {p["id"]: p["richiesta"] for p in punti}
    out = []
    for i in incontri:
        out.append(dict(quando=i["data"], tipo="incontro", titolo="Incontro" + (f" · {i['luogo']}" if i["luogo"] else ""),
                        testo=(f"Presenti: {i['presenti']}" if i["presenti"] else ""), incontro_id=i["id"]))
    for s in storia:
        r = richiesta.get(s["punto_id"], "")
        titolo = f"Punto aggiunto: {STATI_PUNTO.get(s['a'], s['a'])}" if not s["da"] else \
            f"{STATI_PUNTO.get(s['da'], s['da'])} → {STATI_PUNTO.get(s['a'], s['a'])}"
        out.append(dict(quando=s["quando"], tipo="stato", titolo=titolo, testo=r + (f" — {s['nota']}" if s["nota"] else ""),
                        autore=s["autore"], punto_id=s["punto_id"], a=s["a"]))
    for i in impegni:
        entro = f" · entro il {_gma(i['scadenza'])}" if i["scadenza"] else ""
        out.append(dict(quando=i["creato"], tipo="impegno", titolo=f"Impegno preso da {_chi(i, t['controparte'])}{entro}", testo=i["cosa"],
                        autore=i["autore"], impegno_id=i["id"]))
        if i["stato"] != "aperto" and i["chiuso_il"]:
            out.append(dict(quando=i["chiuso_il"], tipo="esito", titolo=f"Impegno {STATI_IMPEGNO[i['stato']].lower()} · {_chi(i, t['controparte'])}",
                            testo=i["cosa"], impegno_id=i["id"], a=i["stato"]))
        elif _scaduto(i):
            out.append(dict(quando=i["scadenza"], tipo="scaduto", titolo=f"Scadenza passata · {_chi(i, t['controparte'])}", testo=i["cosa"],
                            impegno_id=i["id"]))
    out.sort(key=lambda x: (x["quando"][:10], x["quando"]), reverse=True)
    return out


def _scadenze():
    """Impegni aperti con una scadenza, in tutte le trattative aperte: prima quelli scaduti."""
    out = righe("select i.*, t.titolo trattativa, t.controparte from tavolo_impegni i join tavolo_trattative t on t.id=i.trattativa_id "
                "where i.stato='aperto' and i.scadenza is not null and i.scadenza<>'' and t.stato='aperta' order by i.scadenza, i.id")
    for i in out:
        i.update(chi_testo=_chi(i, i["controparte"]), scaduto=_scaduto(i), giorni=_giorni(i["scadenza"]))
    return out


def _n_scaduti():
    return sum(1 for i in _scadenze() if i["scaduto"])


def _risposta(tid):
    d = _dettaglio(tid)
    return jsonify(d) if d else errore("Trattativa non trovata: forse è stata eliminata.", 404)


# ---------------------------------------------------------------- trattative

@bp.route("/api/tavolo")
@solo_team
def api_elenco():
    tt = righe("select * from tavolo_trattative order by stato, aggiornata desc")
    for t in tt:
        p = righe("select stato, count(*) n from tavolo_punti where trattativa_id=? group by stato", (t["id"],))
        imp = righe("select * from tavolo_impegni where trattativa_id=? and stato='aperto'", (t["id"],))
        ultimo = una("select max(data) d, count(*) n from tavolo_incontri where trattativa_id=?", (t["id"],))
        t.update(punti=sum(x["n"] for x in p), punti_aperti=sum(x["n"] for x in p if x["stato"] in APERTI),
                 ottenuti=sum(x["n"] for x in p if x["stato"] in ("ottenuto", "parziale")), impegni_aperti=len(imp),
                 impegni_scaduti=sum(1 for i in imp if _scaduto(i)), incontri=ultimo["n"], ultimo_incontro=ultimo["d"])
    sc = _scadenze()
    return jsonify(trattative=tt, scadenze=sc, scaduti=sum(1 for i in sc if i["scaduto"]))


@bp.route("/api/tavolo/conto")
@solo_team
def api_conto():
    return jsonify(n=_n_scaduti())


@bp.route("/api/tavolo/trattative", methods=["POST"])
@solo_team
def api_trattativa_salva():
    j = request.get_json(force=True) or {}
    titolo, controparte, descr = testo(j, "titolo", 140), testo(j, "controparte", 140), _lungo(j, "descrizione", 3000)
    stato = j.get("stato") if j.get("stato") in ("aperta", "chiusa") else None
    if len(titolo) < 3:
        return errore("Dai un titolo alla trattativa, di almeno 3 lettere.")
    d = db()
    if j.get("id"):
        t = _trattativa(j["id"])
        if not t:
            return errore("Trattativa non trovata: ricarica la pagina.", 404)
        d.execute("update tavolo_trattative set titolo=?, controparte=?, descrizione=?, stato=?, aggiornata=? where id=?",
                  (titolo, controparte, descr, stato or t["stato"], ora(), t["id"]))
        tid = t["id"]
    else:
        tid = d.execute("insert into tavolo_trattative(titolo, controparte, descrizione, stato, creata, aggiornata, autore) values(?,?,?,?,?,?,?)",
                        (titolo, controparte, descr, stato or "aperta", ora(), ora(), g.utente["nome"])).lastrowid
    d.commit()
    registro("tavolo: salvata trattativa", titolo)
    return _risposta(tid)


@bp.route("/api/tavolo/trattative/<int:tid>", methods=["GET", "DELETE"])
@solo_team
def api_trattativa(tid):
    t = _trattativa(tid)
    if not t:
        return errore("Trattativa non trovata: forse è stata eliminata.", 404)
    if request.method == "DELETE":
        for a in righe("select a.file from tavolo_allegati a join tavolo_incontri i on i.id=a.incontro_id where i.trattativa_id=?", (tid,)):
            _togli_file(a["file"])
        db().execute("delete from tavolo_trattative where id=?", (tid,))
        db().commit()
        registro("tavolo: eliminata trattativa", t["titolo"])
        return jsonify(ok=True)
    return _risposta(tid)


# ---------------------------------------------------------------- punti

def _punto(pid):
    return una("select * from tavolo_punti where id=?", (pid,))


@bp.route("/api/tavolo/punti", methods=["POST"])
@solo_team
def api_punto_salva():
    j = request.get_json(force=True) or {}
    richiesta = _lungo(j, "richiesta", 600)
    if len(richiesta) < 3:
        return errore("Scrivi che cosa chiediamo, anche in poche parole.")
    stato = j.get("stato") if j.get("stato") in STATI_PUNTO else None
    priorita = j.get("priorita") if j.get("priorita") in PRIORITA else None
    campi = (richiesta, _lungo(j, "nostra", 3000), _lungo(j, "loro", 3000), _lungo(j, "note", 3000))
    d = db()
    if j.get("id"):
        p = _punto(j["id"])
        if not p:
            return errore("Punto non trovato: ricarica la pagina.", 404)
        d.execute("update tavolo_punti set richiesta=?, nostra=?, loro=?, note=?, stato=?, priorita=?, aggiornato=? where id=?",
                  (*campi, stato or p["stato"], priorita or p["priorita"], ora(), p["id"]))
        if stato and stato != p["stato"]:
            _storia(p["id"], p["stato"], stato, testo(j, "nota_stato", 500))
        tid = p["trattativa_id"]
    else:
        tid = j.get("trattativa_id")
        if not _trattativa(tid):
            return errore("Trattativa non trovata: ricarica la pagina.", 404)
        pid = d.execute("insert into tavolo_punti(trattativa_id, richiesta, nostra, loro, note, stato, priorita, creato, aggiornato) "
                        "values(?,?,?,?,?,?,?,?,?)", (tid, *campi, stato or "da_porre", priorita or "media", ora(), ora())).lastrowid
        _storia(pid, None, stato or "da_porre")
    _tocca(tid)
    d.commit()
    return _risposta(tid)


@bp.route("/api/tavolo/punti/<int:pid>/stato", methods=["POST"])
@solo_team
def api_punto_stato(pid):
    """Cambio di stato veloce: ogni cambio resta nella storia con data e autore."""
    p, j = _punto(pid), request.get_json(force=True) or {}
    if not p:
        return errore("Punto non trovato: ricarica la pagina.", 404)
    if j.get("stato") not in STATI_PUNTO:
        return errore("Stato non valido.")
    if j["stato"] == p["stato"]:
        return errore(f"Il punto è già «{STATI_PUNTO[p['stato']]}».")
    db().execute("update tavolo_punti set stato=?, aggiornato=? where id=?", (j["stato"], ora(), pid))
    _storia(pid, p["stato"], j["stato"], testo(j, "nota", 500))
    _tocca(p["trattativa_id"])
    db().commit()
    return _risposta(p["trattativa_id"])


@bp.route("/api/tavolo/punti/<int:pid>", methods=["DELETE"])
@solo_team
def api_punto_elimina(pid):
    p = _punto(pid)
    if not p:
        return errore("Punto non trovato: ricarica la pagina.", 404)
    db().execute("delete from tavolo_punti where id=?", (pid,))
    _tocca(p["trattativa_id"])
    db().commit()
    registro("tavolo: eliminato punto", p["richiesta"][:120])
    return _risposta(p["trattativa_id"])


# ---------------------------------------------------------------- incontri

def _incontro(iid):
    return una("select * from tavolo_incontri where id=?", (iid,))


@bp.route("/api/tavolo/incontri", methods=["POST"])
@solo_team
def api_incontro_salva():
    """Salva l'incontro e, insieme, i punti discussi: per ognuno cosa si è detto e, se serve, il nuovo stato."""
    j = request.get_json(force=True) or {}
    giorno = _data(j.get("data"))
    if not giorno:
        return errore("Indica la data dell'incontro.")
    campi = (giorno, testo(j, "luogo", 160), _lungo(j, "presenti", 1000), _lungo(j, "verbale", 60000))
    d = db()
    if j.get("id"):
        i = _incontro(j["id"])
        if not i:
            return errore("Incontro non trovato: ricarica la pagina.", 404)
        d.execute("update tavolo_incontri set data=?, luogo=?, presenti=?, verbale=? where id=?", (*campi, i["id"]))
        iid, tid = i["id"], i["trattativa_id"]
    else:
        tid = j.get("trattativa_id")
        if not _trattativa(tid):
            return errore("Trattativa non trovata: ricarica la pagina.", 404)
        iid = d.execute("insert into tavolo_incontri(trattativa_id, data, luogo, presenti, verbale, creato, autore) values(?,?,?,?,?,?,?)",
                        (tid, *campi, ora(), g.utente["nome"])).lastrowid
    if isinstance(j.get("discussi"), list):
        d.execute("delete from tavolo_discussi where incontro_id=?", (iid,))
        for x in j["discussi"][:200]:
            p = isinstance(x, dict) and _punto(x.get("punto_id"))
            if not p or p["trattativa_id"] != tid:
                continue
            d.execute("insert or replace into tavolo_discussi values(?,?,?)", (iid, p["id"], _lungo(x, "detto", 3000)))
            if x.get("stato") in STATI_PUNTO and x["stato"] != p["stato"]:
                d.execute("update tavolo_punti set stato=?, aggiornato=? where id=?", (x["stato"], ora(), p["id"]))
                _storia(p["id"], p["stato"], x["stato"], f"All'incontro del {_gma(giorno)}", iid)
    _tocca(tid)
    d.commit()
    r = _dettaglio(tid)
    r["incontro_id"] = iid
    return jsonify(r)


@bp.route("/api/tavolo/incontri/<int:iid>", methods=["DELETE"])
@solo_team
def api_incontro_elimina(iid):
    i = _incontro(iid)
    if not i:
        return errore("Incontro non trovato: ricarica la pagina.", 404)
    for a in righe("select file from tavolo_allegati where incontro_id=?", (iid,)):
        _togli_file(a["file"])
    db().execute("delete from tavolo_incontri where id=?", (iid,))
    _tocca(i["trattativa_id"])
    db().commit()
    registro("tavolo: eliminato incontro", i["data"])
    return _risposta(i["trattativa_id"])


def _togli_file(nome):
    try:
        os.remove(os.path.join(CARTELLA, os.path.basename(nome)))
    except OSError:
        pass


@bp.route("/api/tavolo/incontri/<int:iid>/allegati", methods=["POST"])
@solo_team
def api_allegato_carica(iid):
    i, f = _incontro(iid), request.files.get("file")
    if not i:
        return errore("Incontro non trovato: ricarica la pagina.", 404)
    if not f or not f.filename:
        return errore("Scegli un file PDF da allegare.")
    testa = f.stream.read(5)
    if not f.filename.lower().endswith(".pdf") or testa != b"%PDF-":
        return errore("Si possono allegare solo file PDF. Se hai una foto o un documento Word, salvalo prima come PDF.")
    resto = f.stream.read(MAX_ALLEGATO + 1)
    if len(resto) + 5 > MAX_ALLEGATO:
        return errore("Il PDF è troppo grande: il massimo è 20 MB.", 413)
    os.makedirs(CARTELLA, exist_ok=True)
    su_disco = secrets.token_hex(16) + ".pdf"
    with open(os.path.join(CARTELLA, su_disco), "wb") as out:
        out.write(testa + resto)
    nome = testo({"n": os.path.basename(f.filename.replace("\\", "/"))}, "n", 120) or "allegato.pdf"
    db().execute("insert into tavolo_allegati(incontro_id, nome, file, peso, caricato, autore) values(?,?,?,?,?,?)",
                 (iid, nome, su_disco, len(resto) + 5, ora(), g.utente["nome"]))
    db().commit()
    return _risposta(i["trattativa_id"])


@bp.route("/api/tavolo/allegati/<int:aid>", methods=["GET", "DELETE"])
@solo_team
def api_allegato(aid):
    a = una("select a.*, i.trattativa_id from tavolo_allegati a join tavolo_incontri i on i.id=a.incontro_id where a.id=?", (aid,))
    if not a:
        return errore("Allegato non trovato.", 404)
    if request.method == "DELETE":
        _togli_file(a["file"])
        db().execute("delete from tavolo_allegati where id=?", (aid,))
        db().commit()
        return _risposta(a["trattativa_id"])
    percorso = os.path.join(CARTELLA, os.path.basename(a["file"]))
    if not os.path.isfile(percorso):
        return errore("Il file non c'è più sul disco: caricalo di nuovo.", 404)
    return send_file(percorso, mimetype="application/pdf", download_name=a["nome"], as_attachment=request.args.get("scarica") == "1")


# ---------------------------------------------------------------- impegni

def _impegno(iid):
    return una("select * from tavolo_impegni where id=?", (iid,))


@bp.route("/api/tavolo/impegni", methods=["POST"])
@solo_team
def api_impegno_salva():
    j = request.get_json(force=True) or {}
    cosa, chi, chi_nome = _lungo(j, "cosa", 1000), j.get("chi") if j.get("chi") in CHI else "controparte", testo(j, "chi_nome", 100)
    if len(cosa) < 3:
        return errore("Scrivi che cosa è stato promesso.")
    if chi == "persona" and not chi_nome:
        return errore("Scrivi il nome della persona che ha preso l'impegno.")
    if j.get("scadenza") and not _data(j["scadenza"]):
        return errore("La scadenza non è una data valida.")
    scadenza, d = _data(j.get("scadenza")), db()
    vecchio = _impegno(j["id"]) if j.get("id") else None
    if j.get("id") and not vecchio:
        return errore("Impegno non trovato: ricarica la pagina.", 404)
    tid = vecchio["trattativa_id"] if vecchio else j.get("trattativa_id")
    if not _trattativa(tid):
        return errore("Trattativa non trovata: ricarica la pagina.", 404)
    p, i = _punto(j.get("punto_id")) if j.get("punto_id") else None, _incontro(j.get("incontro_id")) if j.get("incontro_id") else None
    pid = p["id"] if p and p["trattativa_id"] == tid else None
    iid = i["id"] if i and i["trattativa_id"] == tid else None
    if vecchio:
        d.execute("update tavolo_impegni set chi=?, chi_nome=?, cosa=?, scadenza=?, punto_id=?, incontro_id=? where id=?",
                  (chi, chi_nome if chi == "persona" else "", cosa, scadenza, pid, iid, vecchio["id"]))
    else:
        d.execute("insert into tavolo_impegni(trattativa_id, chi, chi_nome, cosa, scadenza, punto_id, incontro_id, creato, autore) "
                  "values(?,?,?,?,?,?,?,?,?)", (tid, chi, chi_nome if chi == "persona" else "", cosa, scadenza, pid, iid, ora(), g.utente["nome"]))
    _tocca(tid)
    d.commit()
    return _risposta(tid)


@bp.route("/api/tavolo/impegni/<int:iid>/stato", methods=["POST"])
@solo_team
def api_impegno_stato(iid):
    i, stato = _impegno(iid), (request.get_json(force=True) or {}).get("stato")
    if not i:
        return errore("Impegno non trovato: ricarica la pagina.", 404)
    if stato not in STATI_IMPEGNO:
        return errore("Stato non valido.")
    db().execute("update tavolo_impegni set stato=?, chiuso_il=? where id=?", (stato, None if stato == "aperto" else ora(), iid))
    _tocca(i["trattativa_id"])
    db().commit()
    return _risposta(i["trattativa_id"])


@bp.route("/api/tavolo/impegni/<int:iid>", methods=["DELETE"])
@solo_team
def api_impegno_elimina(iid):
    i = _impegno(iid)
    if not i:
        return errore("Impegno non trovato: ricarica la pagina.", 404)
    db().execute("delete from tavolo_impegni where id=?", (iid,))
    _tocca(i["trattativa_id"])
    db().commit()
    return _risposta(i["trattativa_id"])


# ---------------------------------------------------------------- «Stato della trattativa»: testo e PDF
#
# Il riepilogo è fatto solo con quello che è stato scritto nelle schede: nessuna frase aggiunta.

def _riepilogo(d):
    """-> (titolo, righe di testa, [(titolo sezione, [righe])])"""
    t, punti, impegni, incontri = d["trattativa"], d["punti"], d["impegni"], d["incontri"]
    conta = {k: sum(1 for p in punti if p["stato"] == k) for k in STATI_PUNTO}
    aperti = [i for i in impegni if i["stato"] == "aperto"]
    scaduti = [i for i in aperti if i["scaduto"]]
    testa = [t["titolo"] + (f" — controparte: {t['controparte']}" if t["controparte"] else ""),
             f"Situazione al {_gma(oggi())} · trattativa {t['stato']}"]
    sintesi = [f"Punti: {len(punti)}" + (" (" + ", ".join(f"{STATI_PUNTO[k].lower()} {n}" for k, n in conta.items() if n) + ")" if punti else ""),
               f"Incontri: {len(incontri)}" + (f" (ultimo il {_gma(max(i['data'] for i in incontri))})" if incontri else ""),
               f"Impegni aperti: {len(aperti)}" + (f", di cui scaduti {len(scaduti)}" if aperti else "")]

    def quando(p, stati):
        s = [x for x in p["storia"] if x["a"] in stati]
        return f" (dal {_gma(s[-1]['quando'][:10])})" if s else ""

    def punto(p, stati=None, loro=False):
        r = f"- {p['richiesta']} — {STATI_PUNTO[p['stato']].lower()}{quando(p, stati) if stati else ''}"
        if loro and p["loro"]:
            r += f"\n  Posizione della controparte: {p['loro']}"
        return r

    def impegno(i):
        r = f"- {i['chi_testo']}: {i['cosa']}"
        if i["scadenza"]:
            g_ = i["giorni"]
            r += f" — scadenza {_gma(i['scadenza'])}" + (f" ({-g_} giorni fa)" if g_ < -1 else " (ieri)" if g_ == -1 else " (oggi)" if g_ == 0 else "")
        else:
            r += " — senza scadenza"
        return r + (f"\n  Punto: {i['punto']}" if i["punto"] else "")

    chiesto = []
    for n, p in enumerate(punti, 1):
        r = f"{n}. {p['richiesta']} [priorità {PRIORITA[p['priorita']].lower()}]"
        if p["nostra"]:
            r += f"\n   Nostra posizione: {p['nostra']}"
        chiesto.append(r)
    ottenuti = [punto(p, ("ottenuto", "parziale"), True) for p in punti if p["stato"] in ("ottenuto", "parziale")]
    sospesi = [punto(p, None, True) for p in punti if p["stato"] in APERTI]
    respinti = [punto(p, ("respinto",), True) for p in punti if p["stato"] == "respinto"]
    sezioni = [("In sintesi", sintesi),
               ("Che cosa abbiamo chiesto", chiesto or ["Nessun punto scritto."]),
               ("Che cosa abbiamo ottenuto", ottenuti or ["Nessun punto ottenuto finora."]),
               ("Che cosa è in sospeso", sospesi or ["Nessun punto in sospeso."])]
    if respinti:
        sezioni.append(("Che cosa è stato respinto", respinti))
    sezioni.append(("Impegni scaduti", [impegno(i) for i in scaduti] or ["Nessun impegno scaduto."]))
    altri = [impegno(i) for i in aperti if not i["scaduto"]]
    if altri:
        sezioni.append(("Altri impegni aperti", altri))
    return "Stato della trattativa", testa, sezioni


def _riepilogo_testo(d):
    titolo, testa, sezioni = _riepilogo(d)
    out = [titolo.upper()] + testa
    for nome, voci in sezioni:
        out += ["", nome.upper()] + voci
    return "\n".join(out) + "\n"


@bp.route("/api/tavolo/trattative/<int:tid>/riepilogo")
@solo_team
def api_riepilogo(tid):
    d = _dettaglio(tid)
    if not d:
        return errore("Trattativa non trovata: forse è stata eliminata.", 404)
    return jsonify(testo=_riepilogo_testo(d))


@bp.route("/api/tavolo/trattative/<int:tid>/riepilogo.pdf")
@solo_team
def api_riepilogo_pdf(tid):
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
    d = _dettaglio(tid)
    if not d:
        return errore("Trattativa non trovata: forse è stata eliminata.", 404)
    titolo, testa, sezioni = _riepilogo(d)
    base = ParagraphStyle("b", fontName="Helvetica", fontSize=9.5, leading=12.5, alignment=TA_LEFT, spaceAfter=2.5)
    st = dict(h=ParagraphStyle("h", parent=base, fontName="Helvetica-Bold", fontSize=16, leading=20, spaceAfter=3),
              t=ParagraphStyle("t", parent=base, fontSize=10.5, leading=14),
              s=ParagraphStyle("s", parent=base, fontName="Helvetica-Bold", fontSize=10.5, leading=14, spaceBefore=9, spaceAfter=3),
              v=ParagraphStyle("v", parent=base, leftIndent=10, firstLineIndent=-10))
    par = lambda x, stile: Paragraph(escape(x).replace("\n", "<br/>"), st[stile])
    corpo = [par(titolo, "h"), par(testa[0], "t"), par(testa[1], "t"), Spacer(1, 2 * mm)]
    for nome, voci in sezioni:
        corpo.append(par(nome, "s"))
        corpo += [par(v, "v") for v in voci]
    f = io.BytesIO()

    def piede(c, doc):
        c.setFont("Helvetica", 8)
        c.setFillGray(0.4)
        c.drawString(18 * mm, 10 * mm, f"Riepilogo ricavato dalle schede della trattativa · {_gma(oggi())}")
        c.drawRightString(A4[0] - 18 * mm, 10 * mm, f"pag. {doc.page}")

    SimpleDocTemplate(f, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=18 * mm,
                      title=f"{titolo} — {d['trattativa']['titolo']}", author="Sede digitale").build(corpo, onFirstPage=piede, onLaterPages=piede)
    f.seek(0)
    return send_file(f, mimetype="application/pdf", download_name=f"stato-trattativa-{tid}-{oggi()}.pdf",
                     as_attachment=request.args.get("scarica") == "1")


# ---------------------------------------------------------------- cruscotto

@riquadro
def _riquadri():
    aperti = una("select count(*) n from tavolo_punti p join tavolo_trattative t on t.id=p.trattativa_id "
                 "where t.stato='aperta' and p.stato in ('da_porre','posto','discussione')")["n"]
    sc, fra7 = _scadenze(), (date.fromisoformat(oggi()) + timedelta(days=7)).isoformat()
    vicini = sum(1 for i in sc if not i["scaduto"] and i["scadenza"] <= fra7)
    scaduti = sum(1 for i in sc if i["scaduto"])
    return [dict(titolo="Punti aperti al tavolo", valore=aperti, nota="Da porre, posti o in discussione", vista="tavolo"),
            dict(titolo="Impegni in scadenza", valore=vicini, nota="Entro 7 giorni", vista="tavolo"),
            dict(titolo="Impegni scaduti", valore=scaduti, nota="Aperti oltre la scadenza" if scaduti else "Nessuno oltre la scadenza",
                 vista="tavolo", tono="attenzione" if scaduti else "")]
