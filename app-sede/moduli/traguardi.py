"""Traguardi — punti, traguardi (medaglie) e gradi di partecipazione dei soci.

I punti nascono ascoltando gli eventi degli altri moduli (@nucleo.ascolta): ogni fatto vero conta una
volta sola, perché dal contenuto dell'evento si ricava una chiave stabile (la lezione, il sondaggio, il
testo del post…). Ogni regola ha un tetto al giorno. Chi segnala un problema non riceve mai punti:
gli eventi dello sportello sono esclusi per scelta.
La classifica mostra solo i nomi di chi ha scelto di comparire.
"""
import hashlib
import json
import re
import secrets
from datetime import date, timedelta

from flask import Blueprint, g, jsonify, request

import nucleo
from nucleo import (accesso, azione, db, errore, evento, imp, innesco, metti_imp, oggi, ora, registro, righe, riquadro,
                    schema, solo_admin, solo_team, testo, una)

bp = Blueprint("traguardi", __name__)
nucleo.area("traguardi", "Traguardi")

schema("""
create table if not exists traguardi_regole(evento text primary key, etichetta text not null, punti int not null default 0,
  tetto int not null default 0, attiva int not null default 1, ordine int not null default 50);
create table if not exists traguardi_punti(id integer primary key, utente_id int not null, quando text not null, giorno text not null,
  evento text not null, chiave text not null, punti int not null default 0, descrizione text not null default '',
  nota text not null default '', autore text, unique(utente_id, evento, chiave));
create index if not exists traguardi_punti_giorno on traguardi_punti(giorno);
create table if not exists traguardi_gradi(id integer primary key, nome text not null, soglia int not null default 0);
create table if not exists traguardi_fissi(codice text primary key, attivo int not null default 1, nome text, descrizione text);
create table if not exists traguardi_manuali(id integer primary key, nome text not null, descrizione text not null default '',
  forma text not null default 'cerchio', tinta text not null default 'oro', simbolo text not null default 'stella', creato text not null);
create table if not exists traguardi_ottenuti(utente_id int not null, codice text not null, quando text not null,
  visto int not null default 0, nota text not null default '', autore text, primary key(utente_id, codice));
create table if not exists traguardi_pref(utente_id int primary key, classifica int not null default 0, grado text, grado_soglia int);
""")

innesco("traguardo_ottenuto", "Un socio ha ottenuto un traguardo", ["traguardo"])
innesco("grado_raggiunto", "Un socio ha raggiunto un nuovo grado di partecipazione", ["grado"])

# evento -> (frase per il registro dei punti, punti, tetto al giorno, campi da cui ricavare la chiave)
REGOLE = {
    "socio_registrato": ("Benvenuto sulla piattaforma", 20, 0, ()),
    "lezione_completata": ("Lezione completata", 10, 10, ("lezione_id",)),
    "quiz_superato": ("Quiz superato", 15, 5, ("quiz_id",)),
    "corso_completato": ("Corso completato", 50, 3, ("corso_id",)),
    "post_pubblicato": ("Post nella community", 8, 2, ("post_id",)),
    "commento_pubblicato": ("Commento nella community", 3, 5, ("commento_id",)),
    "sondaggio_votato": ("Voto a un sondaggio", 10, 5, ("sondaggio_id",)),
    "assemblea_adesione": ("Risposta all'invito a un'assemblea", 5, 3, ("evento_id",)),
    "presenza_registrata": ("Presenza a un'assemblea", 30, 2, ("evento_id",)),
    "strumento_aperto": ("Strumento aperto", 2, 3, ("strumento_id", "strumento", "id", "nome")),
}
# mai premiati: i fatti di questo modulo e della tessera, e tutto ciò che è una segnalazione o un problema
MIEI = ("traguardo_ottenuto", "grado_raggiunto", "tessera_verificata")
ESCLUSI = re.compile(r"sportello|segnalazion|problema|reclamo")
GRADI = [("Nuovo arrivato", 0), ("Partecipe", 50), ("Attivo", 200), ("Punto di riferimento", 600)]
FORME = ("cerchio", "esagono", "scudo", "sigillo", "rombo")
TINTE = ("verde", "oro", "blu", "rosso")
SIMBOLI = ("stella", "libro", "tocco", "spunta", "fumetto", "cuore", "urna", "persone", "fiamma", "alba", "chiave", "coppa",
           "fulmine", "bandiera", "mano", "bussola")
# I traguardi di serie. criterio: ("conta", evento, quante) · ("costanza", settimane) · ("primi", quanti) · ("punti", n) · ("varieta", n)
FISSI = [
    dict(codice="prima_lezione", nome="Prima lezione", descrizione="Hai completato la tua prima lezione.", forma="cerchio", tinta="verde", simbolo="libro", criterio=("conta", "lezione_completata", 1)),
    dict(codice="dieci_lezioni", nome="Studio costante", descrizione="Dieci lezioni completate.", forma="esagono", tinta="verde", simbolo="libro", criterio=("conta", "lezione_completata", 10)),
    dict(codice="primo_quiz", nome="Promosso", descrizione="Hai superato il tuo primo quiz.", forma="cerchio", tinta="blu", simbolo="spunta", criterio=("conta", "quiz_superato", 1)),
    dict(codice="primo_corso", nome="Primo corso", descrizione="Hai portato a termine un corso intero.", forma="scudo", tinta="verde", simbolo="tocco", criterio=("conta", "corso_completato", 1)),
    dict(codice="tre_corsi", nome="Tre corsi", descrizione="Tre corsi completati: la formazione è di casa.", forma="sigillo", tinta="oro", simbolo="tocco", criterio=("conta", "corso_completato", 3)),
    dict(codice="primo_post", nome="Prima voce", descrizione="Hai pubblicato il tuo primo post nella community.", forma="cerchio", tinta="blu", simbolo="fumetto", criterio=("conta", "post_pubblicato", 1)),
    dict(codice="dieci_commenti", nome="Una mano ai colleghi", descrizione="Dieci commenti nella community: rispondere aiuta tutti.", forma="esagono", tinta="blu", simbolo="mano", criterio=("conta", "commento_pubblicato", 10)),
    dict(codice="primo_voto", nome="Ho detto la mia", descrizione="Hai votato il tuo primo sondaggio.", forma="cerchio", tinta="oro", simbolo="urna", criterio=("conta", "sondaggio_votato", 1)),
    dict(codice="cinque_sondaggi", nome="Voce in capitolo", descrizione="Hai votato cinque sondaggi.", forma="scudo", tinta="oro", simbolo="urna", criterio=("conta", "sondaggio_votato", 5)),
    dict(codice="prima_assemblea", nome="Presente", descrizione="Hai partecipato alla tua prima assemblea.", forma="cerchio", tinta="rosso", simbolo="persone", criterio=("conta", "presenza_registrata", 1)),
    dict(codice="tre_assemblee", nome="In assemblea", descrizione="Tre assemblee con la tua presenza.", forma="scudo", tinta="rosso", simbolo="persone", criterio=("conta", "presenza_registrata", 3)),
    dict(codice="risponde", nome="Risponde sempre", descrizione="Hai risposto a tre inviti: sapere chi viene aiuta a organizzare.", forma="rombo", tinta="blu", simbolo="bandiera", criterio=("conta", "assemblea_adesione", 3)),
    dict(codice="curioso", nome="Cassetta degli attrezzi", descrizione="Hai aperto tre strumenti della sede.", forma="rombo", tinta="verde", simbolo="chiave", criterio=("conta", "strumento_aperto", 3)),
    dict(codice="costanza", nome="Costanza", descrizione="Quattro settimane di fila con almeno un'attività.", forma="sigillo", tinta="rosso", simbolo="fiamma", criterio=("costanza", 4)),
    dict(codice="tuttofare", nome="A tutto campo", descrizione="Attivo in quattro ambiti diversi: corsi, community, sondaggi, assemblee…", forma="esagono", tinta="oro", simbolo="bussola", criterio=("varieta", 4)),
    dict(codice="pioniere", nome="Tra i primi", descrizione="Sei tra le prime cinquanta persone entrate nella piattaforma.", forma="sigillo", tinta="verde", simbolo="alba", criterio=("primi", 50)),
]


def _semina():
    """Regole e gradi di partenza: si scrivono una volta sola, poi comanda l'amministratore."""
    if g.get("_traguardi_seminati"):
        return
    d = db()
    if not d.execute("select 1 from traguardi_regole").fetchone():
        for i, (ev, (et, punti, tetto, _c)) in enumerate(REGOLE.items()):
            d.execute("insert or ignore into traguardi_regole(evento, etichetta, punti, tetto, attiva, ordine) values(?,?,?,?,1,?)", (ev, et, punti, tetto, i))
    if not d.execute("select 1 from traguardi_gradi").fetchone():
        d.executemany("insert into traguardi_gradi(nome, soglia) values(?,?)", GRADI)
    d.commit()
    g._traguardi_seminati = True


def _gradi():
    _semina()
    return righe("select id, nome, soglia from traguardi_gradi order by soglia, id")


def _grado(punti, gradi=None):
    """-> (indice, grado attuale, prossimo o None)"""
    gradi = gradi or _gradi()
    i = max([k for k, x in enumerate(gradi) if x["soglia"] <= punti] or [0])
    return i, gradi[i], gradi[i + 1] if i + 1 < len(gradi) else None


def _totale(uid):
    return max(0, una("select coalesce(sum(punti), 0) n from traguardi_punti where utente_id=?", (uid,))["n"])


def _socio(contatto_id=None, utente_id=None):
    """Il profilo che riceve i punti: solo chi non è del team."""
    if utente_id:
        return una("select id, nome, contatto_id, creato from utenti where id=? and ruolo not in ('admin','team')", (utente_id,))
    if not contatto_id:
        return None
    return una("select id, nome, contatto_id, creato from utenti where contatto_id=? and ruolo not in ('admin','team') order by id limit 1", (contatto_id,))


def _catalogo():
    """Tutti i traguardi: quelli di serie (con le modifiche dell'amministratore) e quelli creati dal team."""
    mod = {r["codice"]: r for r in righe("select * from traguardi_fissi")}
    out = []
    for b in FISSI:
        m = mod.get(b["codice"], {})
        out.append({**b, "nome": m.get("nome") or b["nome"], "descrizione": m.get("descrizione") or b["descrizione"],
                    "attivo": bool(m.get("attivo", 1)), "manuale": False})
    for r in righe("select * from traguardi_manuali order by id"):
        out.append(dict(codice=f"m{r['id']}", id=r["id"], nome=r["nome"], descrizione=r["descrizione"], forma=r["forma"], tinta=r["tinta"],
                        simbolo=r["simbolo"], criterio=None, attivo=True, manuale=True))
    return out


def _serie(giorni):
    """Settimane di fila più lunga (ogni settimana comincia di lunedì)."""
    lun = sorted({date.fromisoformat(x) - timedelta(days=date.fromisoformat(x).weekday()) for x in giorni})
    meglio = corrente = 0
    for i, x in enumerate(lun):
        corrente = corrente + 1 if i and (x - lun[i - 1]).days == 7 else 1
        meglio = max(meglio, corrente)
    return meglio


def _numeri(u):
    """Quello che serve a valutare i criteri di una persona."""
    conta = {r["evento"]: r["n"] for r in righe("select evento, count(*) n from traguardi_punti where utente_id=? and evento<>'bonus' group by evento", (u["id"],))}
    giorni = [r["giorno"] for r in righe("select distinct giorno from traguardi_punti where utente_id=? and evento<>'bonus'", (u["id"],))]
    prima = una("select count(*) n from utenti where ruolo not in ('admin','team') and id<?", (u["id"],))["n"]
    return dict(conta=conta, serie=_serie(giorni), posto=prima + 1, punti=_totale(u["id"]))


def _avanzamento(criterio, n):
    """-> (fatto, su)"""
    if not criterio:
        return 0, 1
    tipo = criterio[0]
    if tipo == "conta":
        return min(n["conta"].get(criterio[1], 0), criterio[2]), criterio[2]
    if tipo == "costanza":
        return min(n["serie"], criterio[1]), criterio[1]
    if tipo == "varieta":
        return min(len([k for k in n["conta"] if k != "socio_registrato"]), criterio[1]), criterio[1]
    if tipo == "punti":
        return min(n["punti"], criterio[1]), criterio[1]
    if tipo == "primi":
        return (1 if n["posto"] <= criterio[1] else 0), 1
    return 0, 1


def _valuta(u):
    """Assegna i traguardi maturati e controlla il grado. Gli eventi partono dopo il commit."""
    if not u:
        return
    d, n = db(), _numeri(u)
    avuti = {r["codice"] for r in righe("select codice from traguardi_ottenuti where utente_id=?", (u["id"],))}
    nuovi = []
    for b in _catalogo():
        if b["manuale"] or not b["attivo"] or b["codice"] in avuti:
            continue
        fatto, su = _avanzamento(b["criterio"], n)
        if fatto >= su and d.execute("insert or ignore into traguardi_ottenuti(utente_id, codice, quando) values(?,?,?)", (u["id"], b["codice"], ora())).rowcount:
            nuovi.append(b)
    gradi = _gradi()
    _i, gr, _p = _grado(n["punti"], gradi)
    pref = una("select grado, grado_soglia from traguardi_pref where utente_id=?", (u["id"],))
    salito = None
    if not pref or pref["grado_soglia"] is None or gr["soglia"] > pref["grado_soglia"]:
        d.execute("insert into traguardi_pref(utente_id, grado, grado_soglia) values(?,?,?) on conflict(utente_id) do update set "
                  "grado=excluded.grado, grado_soglia=excluded.grado_soglia", (u["id"], gr["nome"], gr["soglia"]))
        if gr["soglia"] > 0:
            salito = gr["nome"]
    d.commit()
    for b in nuovi:
        evento("traguardo_ottenuto", u["contatto_id"], traguardo=b["nome"], codice=b["codice"])
    if salito:
        evento("grado_raggiunto", u["contatto_id"], grado=salito)


def _impronta(testo_):
    return hashlib.sha256(re.sub(r"\s+", " ", (testo_ or "").strip().lower()).encode()).hexdigest()[:20]


def _chiave(nome, dati, campi):
    """Chiave stabile del fatto: lo stesso fatto non deve mai contare due volte."""
    try:  # per post e commenti conta il testo: cancellare e ripubblicare la stessa cosa non dà altri punti
        if nome == "post_pubblicato" and dati.get("post_id"):
            r = una("select testo from community_post where id=?", (dati["post_id"],))
            if r and len((r["testo"] or "").strip()) >= 3:
                return "t" + _impronta(r["testo"])
        if nome == "commento_pubblicato" and dati.get("commento_id"):
            r = una("select testo, post_id from community_commenti where id=?", (dati["commento_id"],))
            if r and (r["testo"] or "").strip():
                return f"t{r['post_id']}:" + _impronta(r["testo"])
    except Exception:
        pass
    for c in campi:
        if dati.get(c) not in (None, ""):
            return f"{c}={dati[c]}"[:120]
    if nome in REGOLE and not REGOLE[nome][3]:
        return "una"  # fatti che capitano una volta nella vita del profilo
    ids = sorted((k, v) for k, v in dati.items() if k.endswith("_id") and v not in (None, ""))
    return ("&".join(f"{k}={v}" for k, v in ids))[:120] if ids else "giorno=" + oggi()


def _segna(u, nome, chiave, punti, tetto, descrizione, nota="", autore=None):
    """Scrive la riga nel registro dei punti. -> punti dati, oppure None se il fatto era già contato."""
    d, giorno = db(), oggi()
    if tetto and una("select count(*) n from traguardi_punti where utente_id=? and evento=? and giorno=? and punti>0", (u["id"], nome, giorno))["n"] >= tetto:
        punti, nota = 0, nota or "tetto del giorno raggiunto"
    cur = d.execute("insert or ignore into traguardi_punti(utente_id, quando, giorno, evento, chiave, punti, descrizione, nota, autore) values(?,?,?,?,?,?,?,?,?)",
                    (u["id"], ora(), giorno, nome, chiave, punti, descrizione[:160], nota[:300], autore))
    d.commit()
    return punti if cur.rowcount else None


@nucleo.ascolta
def _ascolta(nome, contatto_id, dati):
    if nome in MIEI or ESCLUSI.search(nome) or not contatto_id:
        return
    _semina()
    r = una("select * from traguardi_regole where evento=? and attiva=1", (nome,))
    u = r and _socio(contatto_id)
    if not u:
        return
    dati = dati or {}
    campi = REGOLE[nome][3] if nome in REGOLE else ()
    titolo = next((str(dati[k]) for k in ("lezione", "corso", "quiz", "sondaggio", "titolo", "spazio", "strumento", "nome") if dati.get(k)), "")
    descr = r["etichetta"] + (f" · {titolo}" if titolo else "")
    if _segna(u, nome, _chiave(nome, dati, campi), r["punti"], r["tetto"], descr) is not None:
        _valuta(u)


# ---------------------------------------------------------------- pagina del socio

def _medaglie(u):
    n = _numeri(u)
    avuti = {r["codice"]: r for r in righe("select * from traguardi_ottenuti where utente_id=?", (u["id"],))}
    out = []
    for b in _catalogo():
        a = avuti.get(b["codice"])
        if not a and (b["manuale"] or not b["attivo"]):
            continue  # quelli dati a mano si vedono solo quando arrivano
        fatto, su = (1, 1) if a else _avanzamento(b["criterio"], n)
        out.append(dict(codice=b["codice"], nome=b["nome"], descrizione=b["descrizione"], forma=b["forma"], tinta=b["tinta"], simbolo=b["simbolo"],
                        manuale=b["manuale"], ottenuto=a["quando"] if a else None, nuovo=bool(a and not a["visto"]),
                        nota=(a or {}).get("nota", ""), fatto=fatto, su=su))
    out.sort(key=lambda x: (x["ottenuto"] is None, -(x["fatto"] / x["su"]) if x["ottenuto"] is None else 0, x["ottenuto"] or ""))
    return out, n


def _scheda(u, quante=30):
    medaglie, n = _medaglie(u)
    gradi = _gradi()
    i, gr, pros = _grado(n["punti"], gradi)
    pref = una("select classifica from traguardi_pref where utente_id=?", (u["id"],)) or {}
    return dict(punti=n["punti"], grado=dict(nome=gr["nome"], soglia=gr["soglia"], indice=i),
                prossimo=dict(nome=pros["nome"], soglia=pros["soglia"], mancano=pros["soglia"] - n["punti"]) if pros else None,
                gradi=[dict(nome=x["nome"], soglia=x["soglia"]) for x in gradi], traguardi=medaglie, serie=n["serie"],
                attivita=righe("select quando, evento, punti, descrizione, nota from traguardi_punti where utente_id=? order by quando desc, id desc limit ?", (u["id"], quante)),
                mostra_nome=bool(pref.get("classifica")), classifica_attiva=imp("traguardi_classifica") != "0")


@bp.route("/api/traguardi")
@accesso
def api_mio():
    _semina()
    if g.team:
        return jsonify(team=True, classifica_attiva=imp("traguardi_classifica") != "0")
    u = _socio(utente_id=g.utente["id"])
    _valuta(u)
    return jsonify(**_scheda(u), regole=righe("select etichetta, punti, tetto from traguardi_regole where attiva=1 and punti>0 order by ordine, evento"))


@bp.route("/api/traguardi/conto")
@accesso
def api_conto():
    if g.team:
        return jsonify(nuovi=0)
    return jsonify(nuovi=una("select count(*) n from traguardi_ottenuti where utente_id=? and visto=0", (g.utente["id"],))["n"])


@bp.route("/api/traguardi/visti", methods=["POST"])
@accesso
def api_visti():
    db().execute("update traguardi_ottenuti set visto=1 where utente_id=?", (g.utente["id"],))
    db().commit()
    return jsonify(ok=True)


@bp.route("/api/traguardi/preferenze", methods=["POST"])
@accesso
def api_preferenze():
    if g.team:
        return errore("I profili del team non entrano in classifica.")
    si = 1 if (request.get_json(force=True) or {}).get("classifica") else 0
    db().execute("insert into traguardi_pref(utente_id, classifica) values(?,?) on conflict(utente_id) do update set classifica=excluded.classifica", (g.utente["id"], si))
    db().commit()
    return jsonify(ok=True, mostra_nome=bool(si))


@bp.route("/api/traguardi/classifica")
@accesso
def api_classifica():
    """Solo i nomi di chi ha scelto di comparire. Gli altri contano per le posizioni, ma senza nome."""
    if imp("traguardi_classifica") == "0":
        return jsonify(attiva=False, righe=[], io=None, partecipanti=0)
    mese = request.args.get("periodo") == "mese"
    filtro = "and p.giorno>=?" if mese else ""
    par = (oggi()[:8] + "01",) if mese else ()
    tutti = righe("select u.id, u.nome, coalesce(f.classifica, 0) visibile, sum(p.punti) punti from traguardi_punti p join utenti u on u.id=p.utente_id "
                  f"left join traguardi_pref f on f.utente_id=u.id where u.ruolo not in ('admin','team') and u.attivo=1 {filtro} "
                  "group by u.id having sum(p.punti)>0 order by punti desc, u.id", par)
    gradi, out, mio, pos = _gradi(), [], None, 0
    for k, x in enumerate(tutti):
        if not k or x["punti"] < tutti[k - 1]["punti"]:
            pos = k + 1
        io_ = x["id"] == g.utente["id"]
        if io_:
            mio = dict(posizione=pos, punti=x["punti"], visibile=bool(x["visibile"]))
        if x["visibile"] and len(out) < 50:
            riga = dict(posizione=pos, nome=x["nome"], punti=x["punti"], io=io_)
            if not mese:
                riga["grado"] = _grado(x["punti"], gradi)[1]["nome"]
            out.append(riga)
    return jsonify(attiva=True, periodo="mese" if mese else "sempre", righe=out, io=mio, partecipanti=len(tutti))


# ---------------------------------------------------------------- team

def _assegna_punti(u, punti, nota, autore):
    r = _segna(u, "bonus", secrets.token_hex(8), punti, 0, "Punti bonus" if punti > 0 else "Punti tolti", nota, autore)
    _valuta(u)
    return r


def _assegna_traguardo(u, codice, nota, autore):
    """-> il traguardo dato, oppure None se non esiste o c'era già."""
    b = next((x for x in _catalogo() if x["codice"] == codice and x["manuale"]), None)
    if not b:
        return None
    nuovo = db().execute("insert or ignore into traguardi_ottenuti(utente_id, codice, quando, nota, autore) values(?,?,?,?,?)",
                         (u["id"], codice, ora(), nota[:300], autore)).rowcount
    db().commit()
    if not nuovo:
        return None
    evento("traguardo_ottenuto", u["contatto_id"], traguardo=b["nome"], codice=codice)
    return b


@bp.route("/api/traguardi/quadro")
@solo_team
def api_quadro():
    _semina()
    da = (date.today() - timedelta(days=date.today().weekday() + 7 * 7)).isoformat()
    per_giorno = {r["giorno"]: r["n"] for r in righe("select giorno, sum(punti) n from traguardi_punti where giorno>=? and punti>0 group by giorno", (da,))}
    settimane = []
    for k in range(8):
        lun = date.fromisoformat(da) + timedelta(days=7 * k)
        settimane.append(dict(dal=lun.isoformat(), punti=sum(per_giorno.get((lun + timedelta(days=i)).isoformat(), 0) for i in range(7))))
    nomi = {b["codice"]: b for b in _catalogo()}
    piu = [dict(nomi[r["codice"]], quanti=r["n"]) for r in righe("select codice, count(*) n from traguardi_ottenuti group by codice order by n desc, codice limit 8") if r["codice"] in nomi]
    for x in piu:
        x.pop("criterio", None)
    gradi = _gradi()
    conta = [0] * len(gradi)
    soci = righe("select u.id, coalesce((select sum(punti) from traguardi_punti p where p.utente_id=u.id), 0) punti from utenti u where u.ruolo not in ('admin','team') and u.attivo=1")
    for s in soci:
        conta[_grado(max(0, s["punti"]), gradi)[0]] += 1
    m30 = (date.today() - timedelta(days=30)).isoformat()
    return jsonify(settimane=settimane, piu_ottenuti=piu, gradi=[dict(nome=x["nome"], soglia=x["soglia"], soci=conta[i]) for i, x in enumerate(gradi)],
                   soci=len(soci), punti_30=una("select coalesce(sum(punti), 0) n from traguardi_punti where giorno>=? and punti>0", (m30,))["n"],
                   traguardi_30=una("select count(*) n from traguardi_ottenuti where quando>=?", (m30,))["n"],
                   in_classifica=una("select count(*) n from traguardi_pref f join utenti u on u.id=f.utente_id where f.classifica=1 and u.ruolo not in ('admin','team')")["n"],
                   classifica_attiva=imp("traguardi_classifica") != "0")


@bp.route("/api/traguardi/persone")
@solo_team
def api_persone():
    _semina()
    q = f"%{testo(request.args, 'q', 60).lower()}%"
    gradi = _gradi()
    out = righe("select u.id, u.nome, u.attivo, coalesce((select sum(punti) from traguardi_punti p where p.utente_id=u.id), 0) punti, "
                "(select count(*) from traguardi_ottenuti o where o.utente_id=u.id) traguardi, coalesce(f.classifica, 0) in_classifica "
                "from utenti u left join traguardi_pref f on f.utente_id=u.id where u.ruolo not in ('admin','team') and lower(u.nome) like ? "
                "order by punti desc, u.nome limit 200", (q,))
    for x in out:
        x["punti"] = max(0, x["punti"])
        x["grado"] = _grado(x["punti"], gradi)[1]["nome"]
    return jsonify(persone=out, manuali=[dict(codice=b["codice"], nome=b["nome"]) for b in _catalogo() if b["manuale"]])


@bp.route("/api/traguardi/persone/<int:uid>")
@solo_team
def api_persona(uid):
    u = _socio(utente_id=uid)
    if not u:
        return errore("Questa persona non c'è o fa parte del team.", 404)
    return jsonify(persona=dict(id=u["id"], nome=u["nome"]), **_scheda(u, 60))


@bp.route("/api/traguardi/bonus", methods=["POST"])
@solo_team
def api_bonus():
    j = request.get_json(force=True) or {}
    u, nota = _socio(utente_id=j.get("utente_id")), testo(j, "nota", 300)
    try:
        punti = int(j.get("punti"))
    except (TypeError, ValueError):
        punti = 0
    if not u:
        return errore("Scegli una persona (i profili del team non raccolgono punti).", 404)
    if not punti or abs(punti) > 500:
        return errore("Scrivi quanti punti: un numero da 1 a 500, con il meno davanti per toglierli.")
    if len(nota) < 3:
        return errore("Serve una nota che spieghi il motivo: resta nel registro e la persona la legge.")
    _assegna_punti(u, punti, nota, g.utente["nome"])
    registro("traguardi: punti bonus" if punti > 0 else "traguardi: punti tolti", f"{u['nome']}: {punti:+d} · {nota}")
    return jsonify(ok=True, punti=_totale(u["id"]))


@bp.route("/api/traguardi/assegna", methods=["POST"])
@solo_team
def api_assegna():
    j = request.get_json(force=True) or {}
    u, nota, codice = _socio(utente_id=j.get("utente_id")), testo(j, "nota", 300), str(j.get("codice") or "")
    if not u:
        return errore("Scegli una persona (i profili del team non ricevono traguardi).", 404)
    if len(nota) < 3:
        return errore("Serve una nota che spieghi il motivo: resta nel registro e la persona la legge.")
    if j.get("revoca"):
        if not codice.startswith("m"):
            return errore("Si possono togliere solo i traguardi dati a mano: gli altri si ottengono da soli.")
        if not db().execute("delete from traguardi_ottenuti where utente_id=? and codice=?", (u["id"], codice)).rowcount:
            return errore("Questa persona non ha quel traguardo.", 404)
        db().commit()
        registro("traguardi: traguardo tolto", f"{u['nome']}: {codice} · {nota}")
        return jsonify(ok=True)
    if not any(b["codice"] == codice and b["manuale"] for b in _catalogo()):
        return errore("Scegli uno dei traguardi creati dal team.", 404)
    b = _assegna_traguardo(u, codice, nota, g.utente["nome"])
    if not b:
        return errore("Questa persona ha già quel traguardo.", 409)
    registro("traguardi: traguardo assegnato", f"{u['nome']}: {b['nome']} · {nota}")
    return jsonify(ok=True)


@bp.route("/api/traguardi/regole", methods=["GET", "POST"])
@solo_team
def api_regole():
    _semina()
    if request.method == "POST":
        if g.utente["ruolo"] != "admin":
            return errore("Le regole dei punti le cambia solo l'amministratore.", 403)
        j = request.get_json(force=True) or {}
        d = db()
        for r in j.get("regole") or []:
            ev = str(r.get("evento") or "")
            if ev in MIEI or ESCLUSI.search(ev) or not (ev in REGOLE or ev in nucleo.INNESCHI or una("select 1 from traguardi_regole where evento=?", (ev,))):
                return errore("Questo fatto non può dare punti: le segnalazioni di un problema non si premiano mai.")
            try:
                punti, tetto = int(r.get("punti") or 0), int(r.get("tetto") or 0)
            except (TypeError, ValueError):
                return errore("Punti e tetto devono essere numeri interi.")
            if not 0 <= punti <= 500 or not 0 <= tetto <= 100:
                return errore("I punti vanno da 0 a 500, il tetto al giorno da 0 (nessun tetto) a 100.")
            et = testo(r, "etichetta", 80) or (REGOLE.get(ev) or (nucleo.INNESCHI.get(ev, {}).get("etichetta", ev),))[0]
            d.execute("insert into traguardi_regole(evento, etichetta, punti, tetto, attiva) values(?,?,?,?,?) on conflict(evento) do update set "
                      "etichetta=excluded.etichetta, punti=excluded.punti, tetto=excluded.tetto, attiva=excluded.attiva",
                      (ev, et, punti, tetto, 1 if r.get("attiva") else 0))
        for ev in j.get("togli") or []:
            if ev not in REGOLE:
                d.execute("delete from traguardi_regole where evento=?", (str(ev),))
        d.commit()
        registro("traguardi: regole dei punti", f"{len(j.get('regole') or [])} regole salvate")
    regole = righe("select * from traguardi_regole order by ordine, evento")
    for r in regole:
        r["di_serie"] = r["evento"] in REGOLE
    presenti = {r["evento"] for r in regole}
    altri = [dict(evento=k, etichetta=v["etichetta"]) for k, v in nucleo.INNESCHI.items() if k not in presenti and k not in MIEI and not ESCLUSI.search(k)]
    return jsonify(regole=regole, altri=altri)


@bp.route("/api/traguardi/gradi", methods=["GET", "POST"])
@solo_team
def api_gradi():
    if request.method == "POST":
        if g.utente["ruolo"] != "admin":
            return errore("I gradi li cambia solo l'amministratore.", 403)
        nuovi = []
        for x in (request.get_json(force=True) or {}).get("gradi") or []:
            nome = testo(x, "nome", 40)
            try:
                soglia = int(x.get("soglia") or 0)
            except (TypeError, ValueError):
                return errore("La soglia deve essere un numero intero di punti.")
            if len(nome) < 2 or not 0 <= soglia <= 1000000:
                return errore("Ogni grado ha un nome e una soglia di punti da zero in su.")
            nuovi.append((nome, soglia))
        soglie = [s for _n, s in nuovi]
        if not 2 <= len(nuovi) <= 12 or 0 not in soglie or len(set(soglie)) != len(soglie):
            return errore("Servono da 2 a 12 gradi, con soglie tutte diverse e il primo che parte da zero.")
        _semina()
        d = db()
        d.execute("delete from traguardi_gradi")
        d.executemany("insert into traguardi_gradi(nome, soglia) values(?,?)", sorted(nuovi, key=lambda x: x[1]))
        d.commit()
        registro("traguardi: gradi", ", ".join(f"{n} {s}" for n, s in sorted(nuovi, key=lambda x: x[1])))
    return jsonify(gradi=_gradi())


@bp.route("/api/traguardi/catalogo", methods=["GET", "POST"])
@solo_team
def api_catalogo():
    if request.method == "POST":
        j = request.get_json(force=True) or {}
        d = db()
        if j.get("codice"):  # un traguardo di serie: acceso o spento, nome e descrizione
            if g.utente["ruolo"] != "admin":
                return errore("I traguardi di serie li cambia solo l'amministratore.", 403)
            if not any(b["codice"] == j["codice"] for b in FISSI):
                return errore("Traguardo non trovato.", 404)
            d.execute("insert into traguardi_fissi(codice, attivo, nome, descrizione) values(?,?,?,?) on conflict(codice) do update set "
                      "attivo=excluded.attivo, nome=excluded.nome, descrizione=excluded.descrizione",
                      (j["codice"], 0 if j.get("attivo") is False else 1, testo(j, "nome", 40) or None, testo(j, "descrizione", 160) or None))
            d.commit()
            registro("traguardi: modificato traguardo di serie", j["codice"])
        else:
            nome = testo(j, "nome", 40)
            if len(nome) < 3:
                return errore("Dai un nome al traguardo (almeno 3 lettere).")
            v = (nome, testo(j, "descrizione", 160), j.get("forma") if j.get("forma") in FORME else "cerchio",
                 j.get("tinta") if j.get("tinta") in TINTE else "oro", j.get("simbolo") if j.get("simbolo") in SIMBOLI else "stella")
            if j.get("id"):
                if not d.execute("update traguardi_manuali set nome=?, descrizione=?, forma=?, tinta=?, simbolo=? where id=?", v + (j["id"],)).rowcount:
                    return errore("Traguardo non trovato.", 404)
            else:
                d.execute("insert into traguardi_manuali(nome, descrizione, forma, tinta, simbolo, creato) values(?,?,?,?,?,?)", v + (ora(),))
            d.commit()
            registro("traguardi: traguardo del team", nome)
    quanti = {r["codice"]: r["n"] for r in righe("select codice, count(*) n from traguardi_ottenuti group by codice")}
    out = []
    for b in _catalogo():
        x = {k: v for k, v in b.items() if k != "criterio"}
        x["quanti"] = quanti.get(b["codice"], 0)
        out.append(x)
    return jsonify(traguardi=out, forme=FORME, tinte=TINTE, simboli=SIMBOLI)


@bp.route("/api/traguardi/catalogo/<int:mid>", methods=["DELETE"])
@solo_team
def api_catalogo_elimina(mid):
    b = una("select * from traguardi_manuali where id=?", (mid,))
    if not b:
        return errore("Traguardo non trovato.", 404)
    d = db()
    d.execute("delete from traguardi_ottenuti where codice=?", (f"m{mid}",))
    d.execute("delete from traguardi_manuali where id=?", (mid,))
    d.commit()
    registro("traguardi: eliminato traguardo del team", b["nome"])
    return jsonify(ok=True)


@bp.route("/api/traguardi/impostazioni", methods=["POST"])
@solo_team
def api_impostazioni():
    j = request.get_json(force=True) or {}
    if "classifica" in j:
        metti_imp("traguardi_classifica", "1" if j["classifica"] else "0")
        registro("traguardi: classifica", "accesa" if j["classifica"] else "spenta")
    return jsonify(ok=True, classifica_attiva=imp("traguardi_classifica") != "0")


# ---------------------------------------------------------------- automazioni e cruscotto

def _manuali():
    return [(str(r["id"]), r["nome"]) for r in righe("select id, nome from traguardi_manuali order by nome")]


@azione("assegna_punti", "Assegna punti bonus", [dict(nome="punti", etichetta="Quanti punti (da 1 a 500)", tipo="testo"),
                                                 dict(nome="motivo", etichetta="Motivo (lo legge la persona)", tipo="testo")])
def _az_punti(contatto_id, p, _dati):
    u = _socio(contatto_id)
    try:
        punti = int(str(p.get("punti") or "").strip())
    except ValueError:
        return "numero di punti non valido"
    if not u:
        return "la persona non ha un profilo sulla piattaforma"
    if not 1 <= punti <= 500:
        return "i punti devono essere da 1 a 500"
    _assegna_punti(u, punti, str(p.get("motivo") or "Automazione")[:300], "automazione")
    return f"{punti} punti a {u['nome']}"


@azione("assegna_traguardo", "Assegna un traguardo", [dict(nome="traguardo", etichetta="Traguardo (tra quelli creati dal team)", tipo="scelta", scelte=_manuali)])
def _az_traguardo(contatto_id, p, _dati):
    u = _socio(contatto_id)
    if not u:
        return "la persona non ha un profilo sulla piattaforma"
    if not str(p.get("traguardo") or "").isdigit():
        return "traguardo non scelto"
    b = _assegna_traguardo(u, f"m{p['traguardo']}", "Assegnato da un'automazione", "automazione")
    return f"«{b['nome']}» a {u['nome']}" if b else "c'era già o non esiste più"


@riquadro
def _riquadri():
    m30 = (date.today() - timedelta(days=30)).isoformat()
    return [dict(titolo="Punti distribuiti", valore=una("select coalesce(sum(punti), 0) n from traguardi_punti where giorno>=? and punti>0", (m30,))["n"],
                 nota="negli ultimi 30 giorni", vista="traguardi"),
            dict(titolo="Traguardi ottenuti", valore=una("select count(*) n from traguardi_ottenuti where quando>=?", (m30,))["n"],
                 nota="negli ultimi 30 giorni", vista="traguardi")]
