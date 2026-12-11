"""Guida interattiva: di qui passano solo tre cose, il resto (testi e giri guidati) sta in static/guida.js.

- lo stato di ogni persona: se le è già stato offerto il giro di benvenuto e quali giri ha finito (tabella guida_stato);
- i «Primi passi» del team: una lista che si spunta da sola guardando i dati veri. Ogni voce ha la sua domanda al
  database dentro un try/except: se il modulo a cui si riferisce non c'è, la voce non compare;
- il messaggio di benvenuto per chi entra, che l'amministratore può riscrivere.
"""
import json

from flask import Blueprint, g, jsonify, request

from nucleo import accesso, db, errore, imp, metti_imp, ora, registro, schema, solo_admin, solo_team, una

bp = Blueprint("guida", __name__)

schema("""
create table if not exists guida_stato(utente_id integer primary key, benvenuto text, giri text not null default '[]',
  aggiornato text not null);
""")

BENVENUTO = ("Qui trovi gli avvisi della sede, i corsi, i sondaggi e uno spazio per parlare con i colleghi. "
             "Se ti perdi, tocca il punto di domanda: la guida ti accompagna pagina per pagina.")
MASSIMO = 600


def _messaggio():
    return imp("guida_benvenuto") or BENVENUTO


def _stato():
    r = una("select benvenuto, giri from guida_stato where utente_id=?", (g.utente["id"],))
    try:
        giri = json.loads(r["giri"]) if r else []
    except ValueError:
        giri = []
    return dict(benvenuto=bool(r and r["benvenuto"]), giri=[x for x in giri if isinstance(x, str)])


def _scrivi(benvenuto, giri):
    db().execute("insert into guida_stato(utente_id, benvenuto, giri, aggiornato) values(?,?,?,?) on conflict(utente_id) "
                 "do update set benvenuto=excluded.benvenuto, giri=excluded.giri, aggiornato=excluded.aggiornato",
                 (g.utente["id"], benvenuto, json.dumps(giri), ora()))
    db().commit()


@bp.route("/api/guida/stato", methods=["GET", "POST"])
@accesso
def api_stato():
    """Lo stato di chi chiede, e solo il suo. POST: {benvenuto: true} (offerto), {giro: "contatti"} (finito),
    {ricomincia: true} (dimentica tutto)."""
    s = _stato()
    if request.method == "POST":
        j = request.get_json(silent=True) or {}
        quando = una("select benvenuto from guida_stato where utente_id=?", (g.utente["id"],))
        quando = quando["benvenuto"] if quando else None
        if j.get("ricomincia"):
            quando, s["giri"] = None, []
        if j.get("benvenuto"):
            quando = quando or ora()
        giro = str(j.get("giro") or "")[:40]
        if giro and giro.replace("_", "").isalnum() and giro not in s["giri"]:
            s["giri"] = (s["giri"] + [giro])[-80:]
        _scrivi(quando, s["giri"])
        s = _stato()
    return jsonify(benvenuto=s["benvenuto"], giri=s["giri"], messaggio=_messaggio(), predefinito=BENVENUTO,
                   personalizzato=bool(imp("guida_benvenuto")), admin=g.utente["ruolo"] == "admin")


@bp.route("/api/guida/messaggio", methods=["POST"])
@solo_admin
def api_messaggio():
    """Il messaggio di benvenuto mostrato a chi entra per la prima volta. Vuoto = torna quello di partenza."""
    j = request.get_json(silent=True) or {}
    t = " ".join(str(j.get("messaggio") or "").split())
    if len(t) > MASSIMO:
        return errore(f"Il messaggio è troppo lungo: al massimo {MASSIMO} caratteri (ora sono {len(t)}).")
    metti_imp("guida_benvenuto", t)
    registro("guida: messaggio di benvenuto", "cambiato" if t else "riportato a quello di partenza")
    return jsonify(ok=True, messaggio=_messaggio(), personalizzato=bool(t))


# ---------------------------------------------------------------- primi passi (team)

def _conta(sql, par=()):
    return db().execute(sql, par).fetchone()[0] or 0


# id, titolo quando è fatto, titolo quando è da fare, che cosa fare, vista a cui porta, domanda (-> vero se fatto)
PASSI = [
    ("socio", "Hai invitato il primo socio", "Invita il primo socio", "Copia il link d'invito dal Profilo e mandalo a un collega: quando si registra, questa voce si spunta.",
     "profilo", lambda: _conta("select count(*) from utenti where ruolo not in ('admin','team')")),
    ("contatti", "Hai portato dentro i primi contatti", "Porta dentro i contatti", "Aggiungine uno a mano o importa l'elenco che hai già in Excel.",
     "contatti", lambda: _conta("select count(*) from contatti where coalesce(fonte,'')<>'registrazione'")),
    ("spazi", "Hai aperto la community", "Apri la community", "Crea gli spazi «Annunci» e «Bacheca» con un clic.",
     "community", lambda: _conta("select count(*) from community_spazi")),
    ("post", "Hai scritto il primo post", "Scrivi il primo post", "Un saluto ai soci o il primo avviso: così chi entra trova già qualcosa.",
     "community", lambda: _conta("select count(*) from community_post")),
    ("corso", "Hai pubblicato un corso", "Pubblica un corso", "Crea il corso, aggiungi almeno una lezione e premi «Pubblica».",
     "corsi", lambda: _conta("select count(*) from corsi where stato='pubblicato'")),
    ("sondaggio", "Hai aperto un sondaggio", "Apri un sondaggio", "Prepara due o tre domande e apri il sondaggio ai soci.",
     "sondaggi", lambda: _conta("select count(*) from sondaggi where stato<>'bozza'")),
    ("assemblea", "Hai messo in calendario un'assemblea", "Metti in calendario un'assemblea", "Crea l'evento e pubblicalo: i soci dicono se ci saranno.",
     "assemblee", lambda: _conta("select count(*) from assemblee_eventi where stato<>'bozza'")),
    ("documento", "Hai caricato un documento", "Carica un documento", "Un contratto o un accordo in PDF: poi si cerca dentro al testo.",
     "documenti", lambda: _conta("select count(*) from documenti")),
    ("automazione", "Hai acceso un'automazione", "Accendi un'automazione", "Parti da una ricetta pronta, per esempio il benvenuto a chi si registra.",
     "automazioni", lambda: _conta("select count(*) from automazioni where attiva=1")),
    ("posta", "Hai collegato la posta", "Collega la posta", "Serve per mandare mail dalla piattaforma: si imposta in «Integrazioni».",
     "integrazioni", lambda: bool(imp("int_posta_host") and imp("int_posta_mittente"))),
    ("team", "Hai aggiunto un collega al team", "Aggiungi un collega al team", "Dal Profilo l'amministratore crea i profili di chi lavora con lui.",
     "profilo", lambda: _conta("select count(*) from utenti where ruolo in ('admin','team') and attivo=1") >= 2),
]


def passi():
    """La lista dei primi passi con ciò che è già fatto. Una voce la cui domanda fallisce (tabella che manca) si salta."""
    fuori = []
    for pid, fatto_t, da_fare_t, come, vista, domanda in PASSI:
        try:
            fatto = bool(domanda())
        except Exception:
            continue
        fuori.append(dict(id=pid, titolo=fatto_t if fatto else da_fare_t, testo=come, vista=vista, fatto=fatto))
    return fuori


@bp.route("/api/guida/passi")
@solo_team
def api_passi():
    p = passi()
    fatti = sum(1 for x in p if x["fatto"])
    return jsonify(passi=p, fatti=fatti, totale=len(p), percento=round(100 * fatti / len(p)) if p else 0)
