"""Community dei soci: spazi, post con una foto, commenti, «Mi piace», segnalazioni. E i dati della pagina «Casa».

Dei soci escono solo i nomi: nessuna rotta restituisce mail, telefoni o altri dati personali.
Uno spazio può essere riservato ad alcuni livelli: per chi non è di quei livelli lo spazio, i suoi post,
i commenti e le foto non esistono (non compaiono in elenchi e conteggi, e ogni rotta risponde «non trovato»).
"""
import io
import os
import re
import secrets
from datetime import datetime, timedelta

from flask import Blueprint, g, jsonify, request, send_file

import nucleo
from nucleo import (FILE, accesso, azione, db, errore, evento, imp, innesco, ora, registro, righe, riquadro, schema,
                    solo_team, testo, una)

bp = Blueprint("community", __name__)

schema("""
create table if not exists community_spazi(id integer primary key, nome text not null, descrizione text not null default '',
  solo_team int not null default 0, ordine int not null default 0, creato text not null);
create table if not exists community_post(id integer primary key, spazio_id int not null references community_spazi(id) on delete cascade,
  utente_id int, testo text not null default '', immagine text, fissato int not null default 0, creato text not null, modificato text);
create index if not exists community_post_spazio on community_post(spazio_id, id);
create table if not exists community_commenti(id integer primary key, post_id int not null references community_post(id) on delete cascade,
  utente_id int, testo text not null, creato text not null, modificato text);
create index if not exists community_commenti_post on community_commenti(post_id, id);
create table if not exists community_reazioni(post_id int not null references community_post(id) on delete cascade,
  utente_id int not null, creato text not null, primary key(post_id, utente_id));
create table if not exists community_segnalazioni(id integer primary key, tipo text not null, oggetto_id int not null, post_id int,
  utente_id int not null, motivo text not null default '', creato text not null, stato text not null default 'aperta',
  chiuso text, chiuso_da text);
create index if not exists community_segnalazioni_stato on community_segnalazioni(stato);
""")

innesco("post_pubblicato", "Qualcuno ha pubblicato un post nella community", ["spazio"])
innesco("commento_pubblicato", "Qualcuno ha commentato un post della community", ["spazio"])

CARTELLA = os.path.join(FILE, "community")
PESO_MASSIMO = 5 * 1024 * 1024
TIPI = {"jpg": "image/jpeg", "png": "image/png", "webp": "image/webp"}
PAGINA = 10


# ---------------------------------------------------------------- attrezzi

def _dati():
    """I campi della richiesta, che arrivino come modulo con file o come JSON."""
    if request.form or request.files:
        return request.form
    return request.get_json(silent=True) or {}


def _lungo(j, campo, n):
    """Testo su più righe: toglie gli spazi inutili e le righe vuote ripetute."""
    t = re.sub(r" *\n *", "\n", testo(j, campo, n * 2))
    return re.sub(r"\n{3,}", "\n\n", t).strip()[:n]


def _vero(v):
    return v in (True, 1, "1", "true", "on", "si")


def _da(giorni):
    return (datetime.now() - timedelta(days=giorni)).isoformat(timespec="seconds")


def _tipo_immagine(b):
    if b[:3] == b"\xff\xd8\xff":
        return "jpg"
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return "webp"
    return None


def _salva_immagine(f):
    """-> (nome del file su disco, None) oppure (None, messaggio d'errore). Il nome non è mai quello dell'utente."""
    b = f.stream.read(PESO_MASSIMO + 1)
    if len(b) > PESO_MASSIMO:
        return None, "La foto pesa più di 5 MB: scegline una più leggera o riducila."
    est = _tipo_immagine(b)
    if not est:
        return None, "Questo file non è una foto che possiamo pubblicare: servono JPEG, PNG o WebP."
    try:  # se c'è Pillow la foto viene riscritta: via i dati nascosti (posizione, telefono) e misura ragionevole
        from PIL import Image, ImageOps
        im = Image.open(io.BytesIO(b))
        if (im.format or "").upper() not in ("JPEG", "PNG", "WEBP"):
            raise ValueError("formato")
        im = ImageOps.exif_transpose(im)
        im.thumbnail((1600, 1600))
        if est == "jpg" and im.mode not in ("RGB", "L"):
            im = im.convert("RGB")
        fuori = io.BytesIO()
        im.save(fuori, {"jpg": "JPEG", "png": "PNG", "webp": "WEBP"}[est], **({"quality": 85} if est != "png" else {}))
        b = fuori.getvalue()
    except ImportError:
        pass
    except Exception:
        return None, "Non riusciamo a leggere questa foto: prova a salvarla di nuovo come JPEG."
    os.makedirs(CARTELLA, exist_ok=True)
    nome = f"{secrets.token_hex(16)}.{est}"
    with open(os.path.join(CARTELLA, nome), "wb") as o:
        o.write(b)
    return nome, None


def _togli_file(nome):
    if nome and re.fullmatch(r"[0-9a-f]{32}\.(jpg|png|webp)", nome):
        try:
            os.remove(os.path.join(CARTELLA, nome))
        except OSError:
            pass


def _nascosti():
    """Gli spazi riservati a livelli che non sono quello di chi guarda (per il team: nessuno)."""
    if g.team:
        return set()
    if "_spazi_nascosti" not in g:
        riservati = [r["risorsa_id"] for r in righe("select distinct risorsa_id from livelli_risorse where tipo='spazio'")]
        g._spazi_nascosti = {int(i) for i in riservati if not nucleo.puo("spazio", i)}
    return g._spazi_nascosti


def _vede_spazio(sid):
    return sid not in _nascosti()


def _vede_post(pid):
    """Il post esiste e sta in uno spazio che chi guarda può vedere."""
    r = una("select spazio_id from community_post where id=?", (pid,))
    return bool(r) and _vede_spazio(r["spazio_id"])


SQL_POST = """select p.id, p.spazio_id, s.nome spazio, p.utente_id, p.testo, p.immagine, p.fissato, p.creato, p.modificato,
  u.nome autore, u.ruolo ruolo,
  (select count(*) from community_reazioni r where r.post_id=p.id) n_piace,
  (select count(*) from community_reazioni r where r.post_id=p.id and r.utente_id=:io) piace,
  (select count(*) from community_commenti c where c.post_id=p.id) n_commenti
  from community_post p join community_spazi s on s.id=p.spazio_id left join utenti u on u.id=p.utente_id """


def _vista_post(r):
    mio = r["utente_id"] is not None and r["utente_id"] == g.utente["id"]
    return dict(id=r["id"], spazio_id=r["spazio_id"], spazio=r["spazio"], testo=r["testo"], fissato=bool(r["fissato"]),
                immagine=f"/api/community/immagine/{r['id']}?v={r['immagine'][:8]}" if r["immagine"] else None,
                creato=r["creato"], modificato=r["modificato"],
                autore=r["autore"] or imp("nome_sede"), del_team=r["utente_id"] is None or r["ruolo"] in ("admin", "team"),
                mio=mio, piace=bool(r["piace"]), n_piace=r["n_piace"], n_commenti=r["n_commenti"])


def _posts(dove="", par=None, coda="order by p.id desc"):
    via = _nascosti()
    if via:  # numeri interi presi dal database, mai dall'utente
        dove = f"{dove or 'where 1=1'} and p.spazio_id not in ({','.join(str(i) for i in sorted(via))})"
    return [_vista_post(r) for r in righe(f"{SQL_POST} {dove} {coda}", {"io": g.utente["id"], **(par or {})})]


def _post(pid):
    v = _posts("where p.id=:id", {"id": pid})
    return v[0] if v else None


def _vista_commento(r):
    return dict(id=r["id"], post_id=r["post_id"], testo=r["testo"], creato=r["creato"], modificato=r["modificato"],
                autore=r["autore"] or imp("nome_sede"), del_team=r["utente_id"] is None or r["ruolo"] in ("admin", "team"),
                mio=r["utente_id"] == g.utente["id"])


def _commenti(pid):
    return [_vista_commento(r) for r in righe(
        "select c.*, u.nome autore, u.ruolo ruolo from community_commenti c left join utenti u on u.id=c.utente_id "
        "where c.post_id=? order by c.id", (pid,))]


def _spazi():
    via = _nascosti()
    out = [s for s in righe("select s.id, s.nome, s.descrizione, s.solo_team, "
                            "(select count(*) from community_post p where p.spazio_id=s.id) post from community_spazi s order by s.ordine, s.id")
           if s["id"] not in via]
    if g.team:
        for s in out:
            s["livelli"] = nucleo.livelli_di("spazio", s["id"])  # vuoto = tutti i livelli che hanno la community
    return out


def _aperte():
    return una("select count(*) n from community_segnalazioni where stato='aperta'")["n"]


def _elimina_post(pid, esito="rimosso"):
    d = db()
    r = d.execute("select immagine from community_post where id=?", (pid,)).fetchone()
    if not r:
        return False
    d.execute("update community_segnalazioni set stato=?, chiuso=?, chiuso_da=? where stato='aperta' and post_id=?",
              (esito, ora(), g.utente["nome"], pid))
    d.execute("delete from community_post where id=?", (pid,))  # commenti e «Mi piace» seguono (on delete cascade)
    d.commit()
    _togli_file(r["immagine"])
    return True


def _elimina_commento(cid, esito="rimosso"):
    d = db()
    d.execute("update community_segnalazioni set stato=?, chiuso=?, chiuso_da=? where stato='aperta' and tipo='commento' and oggetto_id=?",
              (esito, ora(), g.utente["nome"], cid))
    fatto = d.execute("delete from community_commenti where id=?", (cid,)).rowcount
    d.commit()
    return bool(fatto)


# ---------------------------------------------------------------- casa e contatore

@bp.route("/api/community/casa")
@accesso
def api_casa():
    """Quello che serve alla pagina d'ingresso dei soci: annunci in evidenza e ultimi post."""
    return jsonify(sede=imp("nome_sede"), adesso=ora(), spazi=len(_spazi()),
                   fissati=_posts("where p.fissato=1", coda="order by p.id desc limit 5"),
                   ultimi=_posts("where p.fissato=0", coda="order by p.id desc limit 5"))


@bp.route("/api/community/conto")
@accesso
def api_conto():
    return jsonify(segnalazioni=_aperte() if g.team else 0)


# ---------------------------------------------------------------- spazi

@bp.route("/api/community/spazi", methods=["GET", "POST"])
@accesso
def api_spazi():
    if request.method == "POST":
        if not g.team:
            return errore("Gli spazi li crea e li modifica solo il team.", 403)
        j = request.get_json(silent=True) or {}
        nome, descr, solo = testo(j, "nome", 60), testo(j, "descrizione", 240), 1 if _vero(j.get("solo_team")) else 0
        if len(nome) < 2:
            return errore("Dai un nome allo spazio (almeno due lettere).")
        doppio = una("select id from community_spazi where lower(nome)=lower(?)", (nome,))
        if j.get("id"):
            if not una("select 1 from community_spazi where id=?", (j["id"],)):
                return errore("Questo spazio non esiste più: ricarica la pagina.", 404)
            if doppio and doppio["id"] != int(j["id"]):
                return errore("C'è già uno spazio con questo nome: scegline un altro.")
            db().execute("update community_spazi set nome=?, descrizione=?, solo_team=? where id=?", (nome, descr, solo, j["id"]))
            sid = int(j["id"])
        else:
            if doppio:
                return errore("C'è già uno spazio con questo nome: scegline un altro.")
            sid = db().execute("insert into community_spazi(nome, descrizione, solo_team, ordine, creato) "
                               "values(?,?,?,(select coalesce(max(ordine),0)+1 from community_spazi),?)", (nome, descr, solo, ora())).lastrowid
        db().commit()
        if "livelli" in j:  # «Riservato ai livelli»: lista vuota = lo vede chiunque abbia la community
            nucleo.metti_livelli("spazio", sid, j["livelli"] if isinstance(j["livelli"], list) else [])
        registro("community: spazio salvato", nome)
    return jsonify(spazi=_spazi())


@bp.route("/api/community/spazi/<int:sid>", methods=["DELETE"])
@solo_team
def api_spazio_elimina(sid):
    s = una("select nome from community_spazi where id=?", (sid,))
    if not s:
        return errore("Questo spazio non esiste più: ricarica la pagina.", 404)
    for p in righe("select id from community_post where spazio_id=?", (sid,)):
        _elimina_post(p["id"])
    nucleo.metti_livelli("spazio", sid, [])
    db().execute("delete from community_spazi where id=?", (sid,))
    db().commit()
    registro("community: spazio eliminato", s["nome"])
    return jsonify(spazi=_spazi())


# ---------------------------------------------------------------- post

@bp.route("/api/community/post", methods=["GET", "POST"])
@accesso
def api_post():
    if request.method == "POST":
        j = _dati()
        try:
            sid = int(j.get("spazio_id") or 0)
        except ValueError:
            sid = 0
        s = una("select * from community_spazi where id=?", (sid,))
        if not s or not _vede_spazio(sid):
            return errore("Scegli in quale spazio pubblicare.")
        if s["solo_team"] and not g.team:
            return errore("In questo spazio pubblica solo il team: puoi commentare o scrivere in un altro spazio.", 403)
        t, f = _lungo(j, "testo", 4000), request.files.get("immagine")
        if not t and not (f and f.filename):
            return errore("Scrivi qualcosa o aggiungi una foto prima di pubblicare.")
        nome = None
        if f and f.filename:
            nome, err = _salva_immagine(f)
            if err:
                return errore(err)
        cur = db().execute("insert into community_post(spazio_id, utente_id, testo, immagine, creato) values(?,?,?,?,?)",
                           (sid, g.utente["id"], t, nome, ora()))
        db().commit()
        evento("post_pubblicato", g.utente["contatto_id"], spazio=s["nome"], spazio_id=sid, post_id=cur.lastrowid)
        return jsonify(post=_post(cur.lastrowid), adesso=ora())
    # elenco: i post fissati stanno in testa alla prima pagina, gli altri scorrono dal più recente
    a = request.args
    dove, par = ["p.fissato=0"], {}
    try:
        if a.get("spazio"):
            dove.append("p.spazio_id=:s")
            par["s"] = int(a["spazio"])
        if a.get("prima"):
            dove.append("p.id<:prima")
            par["prima"] = int(a["prima"])
    except ValueError:
        return errore("Richiesta non valida: ricarica la pagina.")
    lista = _posts("where " + " and ".join(dove), par, f"order by p.id desc limit {PAGINA + 1}")
    out = dict(post=lista[:PAGINA], altri=len(lista) > PAGINA, adesso=ora())
    if not a.get("prima"):
        out["fissati"] = _posts("where p.fissato=1" + (" and p.spazio_id=:s" if "s" in par else ""), {k: v for k, v in par.items() if k == "s"})
    return jsonify(out)


@bp.route("/api/community/post/<int:pid>", methods=["GET", "POST", "DELETE"])
@accesso
def api_un_post(pid):
    r = una("select * from community_post where id=?", (pid,))
    if not r or not _vede_spazio(r["spazio_id"]):
        return errore("Questo post non c'è più: forse è stato eliminato.", 404)
    mio = r["utente_id"] == g.utente["id"]
    if request.method == "DELETE":
        if not (mio or g.team):
            return errore("Puoi eliminare solo i post scritti da te.", 403)
        _elimina_post(pid)
        if not mio:
            registro("community: post eliminato dal team", f"post {pid}")
        return jsonify(ok=True, segnalazioni=_aperte() if g.team else 0)
    if request.method == "POST":
        if not mio:
            return errore("Puoi modificare solo i post scritti da te.", 403)
        j = _dati()
        t, f, nome = _lungo(j, "testo", 4000), request.files.get("immagine"), r["immagine"]
        via = _vero(j.get("togli_immagine"))
        if f and f.filename:
            nuovo, err = _salva_immagine(f)
            if err:
                return errore(err)
            _togli_file(nome)
            nome = nuovo
        elif via:
            if not t:
                return errore("Se togli la foto serve almeno una riga di testo.")
            _togli_file(nome)
            nome = None
        if not t and not nome:
            return errore("Il post non può restare vuoto: scrivi qualcosa, oppure eliminalo.")
        db().execute("update community_post set testo=?, immagine=?, modificato=? where id=?", (t, nome, ora(), pid))
        db().commit()
        return jsonify(post=_post(pid), adesso=ora())
    return jsonify(post=_post(pid), commenti=_commenti(pid), adesso=ora())


@bp.route("/api/community/post/<int:pid>/fissa", methods=["POST"])
@solo_team
def api_fissa(pid):
    j = request.get_json(silent=True) or {}
    if not db().execute("update community_post set fissato=? where id=?", (1 if _vero(j.get("fissato")) else 0, pid)).rowcount:
        return errore("Questo post non c'è più: forse è stato eliminato.", 404)
    db().commit()
    return jsonify(post=_post(pid), adesso=ora())


@bp.route("/api/community/post/<int:pid>/reazione", methods=["POST"])
@accesso
def api_reazione(pid):
    """«Mi piace»: un tocco lo mette, un altro lo toglie."""
    if not _vede_post(pid):
        return errore("Questo post non c'è più: forse è stato eliminato.", 404)
    d, chi = db(), g.utente["id"]
    if not d.execute("delete from community_reazioni where post_id=? and utente_id=?", (pid, chi)).rowcount:
        d.execute("insert or ignore into community_reazioni values(?,?,?)", (pid, chi, ora()))
    d.commit()
    p = _post(pid)
    return jsonify(piace=p["piace"], n_piace=p["n_piace"])


@bp.route("/api/community/immagine/<int:pid>")
@accesso
def api_immagine(pid):
    r = una("select immagine, spazio_id from community_post where id=?", (pid,))
    nome = r and _vede_spazio(r["spazio_id"]) and r["immagine"]
    if not nome or not re.fullmatch(r"[0-9a-f]{32}\.(jpg|png|webp)", nome) or not os.path.exists(os.path.join(CARTELLA, nome)):
        return errore("Foto non trovata.", 404)
    return send_file(os.path.join(CARTELLA, nome), mimetype=TIPI[nome.rsplit(".", 1)[1]])


# ---------------------------------------------------------------- commenti

@bp.route("/api/community/post/<int:pid>/commenti", methods=["GET", "POST"])
@accesso
def api_commenti(pid):
    p = una("select p.id, s.nome spazio, p.spazio_id from community_post p join community_spazi s on s.id=p.spazio_id where p.id=?", (pid,))
    if not p or not _vede_spazio(p["spazio_id"]):
        return errore("Questo post non c'è più: forse è stato eliminato.", 404)
    if request.method == "POST":
        t = _lungo(request.get_json(silent=True) or {}, "testo", 1500)
        if not t:
            return errore("Scrivi il commento prima di inviarlo.")
        cur = db().execute("insert into community_commenti(post_id, utente_id, testo, creato) values(?,?,?,?)", (pid, g.utente["id"], t, ora()))
        db().commit()
        evento("commento_pubblicato", g.utente["contatto_id"], spazio=p["spazio"], spazio_id=p["spazio_id"], post_id=pid, commento_id=cur.lastrowid)
    return jsonify(commenti=_commenti(pid), adesso=ora())


@bp.route("/api/community/commenti/<int:cid>", methods=["POST", "DELETE"])
@accesso
def api_un_commento(cid):
    c = una("select * from community_commenti where id=?", (cid,))
    if not c or not _vede_post(c["post_id"]):
        return errore("Questo commento non c'è più.", 404)
    mio = c["utente_id"] == g.utente["id"]
    if request.method == "DELETE":
        if not (mio or g.team):
            return errore("Puoi eliminare solo i commenti scritti da te.", 403)
        _elimina_commento(cid)
        if not mio:
            registro("community: commento eliminato dal team", f"commento {cid}")
    else:
        if not mio:
            return errore("Puoi modificare solo i commenti scritti da te.", 403)
        t = _lungo(request.get_json(silent=True) or {}, "testo", 1500)
        if not t:
            return errore("Il commento non può restare vuoto: scrivi qualcosa, oppure eliminalo.")
        db().execute("update community_commenti set testo=?, modificato=? where id=?", (t, ora(), cid))
        db().commit()
    return jsonify(commenti=_commenti(c["post_id"]), adesso=ora(), segnalazioni=_aperte() if g.team else 0)


# ---------------------------------------------------------------- segnalazioni

@bp.route("/api/community/segnala", methods=["POST"])
@accesso
def api_segnala():
    j = request.get_json(silent=True) or {}
    tipo = j.get("tipo")
    try:
        oid = int(j.get("id") or 0)
    except (TypeError, ValueError):
        oid = 0
    if tipo == "post":
        o = una("select id post_id, utente_id from community_post where id=?", (oid,))
    elif tipo == "commento":
        o = una("select post_id, utente_id from community_commenti where id=?", (oid,))
    else:
        return errore("Richiesta non valida: ricarica la pagina.")
    if not o or not _vede_post(o["post_id"]):
        return errore("Questo contenuto non c'è più: forse è già stato tolto.", 404)
    if o["utente_id"] == g.utente["id"]:
        return errore("È un contenuto tuo: se non va bene puoi modificarlo o eliminarlo.")
    if una("select 1 from community_segnalazioni where stato='aperta' and tipo=? and oggetto_id=? and utente_id=?", (tipo, oid, g.utente["id"])):
        return jsonify(ok=True, gia=True)
    db().execute("insert into community_segnalazioni(tipo, oggetto_id, post_id, utente_id, motivo, creato) values(?,?,?,?,?,?)",
                 (tipo, oid, o["post_id"], g.utente["id"], _lungo(j, "motivo", 500), ora()))
    db().commit()
    return jsonify(ok=True)


def _segnalazioni():
    out = []
    for s in righe("select s.id, s.tipo, s.oggetto_id, s.post_id, s.motivo, s.creato, u.nome da from community_segnalazioni s "
                   "left join utenti u on u.id=s.utente_id where s.stato='aperta' order by s.id desc"):
        tab = "community_post" if s["tipo"] == "post" else "community_commenti"
        o = una(f"select o.testo, u.nome autore, o.utente_id from {tab} o left join utenti u on u.id=o.utente_id where o.id=?", (s["oggetto_id"],))
        if not o:
            continue
        s.update(testo=o["testo"], autore=o["autore"] or imp("nome_sede"), con_foto=False)
        if s["tipo"] == "post":
            s["con_foto"] = bool(una("select immagine from community_post where id=?", (s["oggetto_id"],))["immagine"])
        out.append(s)
    return out


@bp.route("/api/community/segnalazioni")
@solo_team
def api_segnalazioni():
    return jsonify(segnalazioni=_segnalazioni(), adesso=ora())


@bp.route("/api/community/segnalazioni/<int:sid>", methods=["POST"])
@solo_team
def api_segnalazione(sid):
    s = una("select * from community_segnalazioni where id=? and stato='aperta'", (sid,))
    if not s:
        return errore("Questa segnalazione è già stata chiusa.", 404)
    cosa = (request.get_json(silent=True) or {}).get("azione")
    if cosa == "archivia":  # il contenuto resta: si chiudono tutte le segnalazioni aperte su quel contenuto
        db().execute("update community_segnalazioni set stato='archiviata', chiuso=?, chiuso_da=? where stato='aperta' and tipo=? and oggetto_id=?",
                     (ora(), g.utente["nome"], s["tipo"], s["oggetto_id"]))
        db().commit()
    elif cosa == "elimina":
        (_elimina_post if s["tipo"] == "post" else _elimina_commento)(s["oggetto_id"])
        db().execute("update community_segnalazioni set stato='rimosso', chiuso=?, chiuso_da=? where id=? and stato='aperta'", (ora(), g.utente["nome"], sid))
        db().commit()
    else:
        return errore("Scegli se archiviare la segnalazione o eliminare il contenuto.")
    registro("community: segnalazione chiusa", f"{cosa} · {s['tipo']} {s['oggetto_id']}")
    return jsonify(segnalazioni=_segnalazioni(), adesso=ora())


# ---------------------------------------------------------------- automazioni e cruscotto

def _scelte_spazi():
    return [(str(s["id"]), s["nome"]) for s in righe("select id, nome from community_spazi order by ordine, id")]


@azione("post_benvenuto", "Pubblica un post di benvenuto",
        [dict(nome="spazio", etichetta="Spazio in cui pubblicare", tipo="scelta", scelte=_scelte_spazi),
         dict(nome="testo", etichetta="Testo (scrivi {nome} dove va il nome della persona)", tipo="lungo")])
def _az_benvenuto(contatto_id, p, _dati_evento):
    """Il post esce a nome della sede, non di una persona. Della persona compare solo il nome di battesimo."""
    try:
        s = una("select id, nome from community_spazi where id=?", (int(p.get("spazio") or 0),))
    except (TypeError, ValueError):
        s = None
    if not s:
        return "spazio non trovato: scegline uno nell'automazione"
    c = contatto_id and una("select nome from contatti where id=?", (contatto_id,))
    nome = (c and c["nome"] or "").strip()
    modello = _lungo(p, "testo", 2000) or "Diamo il benvenuto a {nome}!"
    if "{nome}" in modello and not nome:
        return "contatto senza nome: nessun post pubblicato"
    db().execute("insert into community_post(spazio_id, utente_id, testo, creato) values(?,?,?,?)",
                 (s["id"], None, modello.replace("{nome}", nome), ora()))
    db().commit()
    return f"pubblicato in «{s['nome']}»"


@riquadro
def _riquadri():
    attivi = una("""select count(distinct x.utente_id) n from (
        select utente_id, creato from community_post union all select utente_id, creato from community_commenti
        union all select utente_id, creato from community_reazioni) x
        join utenti u on u.id=x.utente_id where u.ruolo='socio' and x.creato>=?""", (_da(30),))["n"]
    post = una("select count(*) n from community_post where creato>=?", (_da(7),))["n"]
    aperte = _aperte()
    return [dict(titolo="Soci attivi in community", valore=attivi, nota="hanno scritto, commentato o messo «Mi piace» negli ultimi 30 giorni", vista="community"),
            dict(titolo="Post nella settimana", valore=post, nota="ultimi 7 giorni", vista="community"),
            dict(titolo="Segnalazioni aperte", valore=aperte, nota="da guardare" if aperte else "nessuna da guardare",
                 vista="community", tono="attenzione" if aperte else "")]
