"""Regia dei contenuti: video, lezioni, short, post, newsletter e articoli dall'idea all'uscita, con i risultati
scritti a mano dopo la pubblicazione. Solo per il team: nessuna rotta è aperta ai soci.
"""
import json
import re
from datetime import date, timedelta

from flask import Blueprint, g, jsonify, request

from nucleo import (azione, db, errore, evento, imp, innesco, metti_imp, oggi, ora, registro, righe, riquadro, schema,
                    solo_team, testo, una)

bp = Blueprint("regia", __name__)

TIPI = [("video", "Video YouTube"), ("lezione", "Lezione di corso"), ("short", "Short / reel"), ("post", "Post"),
        ("newsletter", "Newsletter"), ("articolo", "Articolo"), ("altro", "Altro")]
STATI = [("idea", "Idea"), ("lavorazione", "In lavorazione"), ("pronto", "Pronto"), ("programmato", "Programmato"),
         ("pubblicato", "Pubblicato")]
CANALI = ["YouTube", "Instagram", "Facebook", "TikTok", "LinkedIn", "Newsletter", "Sito"]
CHECKLIST = {
    "video": ["Copione", "Voce", "Riprese / avatar", "Montaggio", "Miniatura", "Descrizione"],
    "lezione": ["Scaletta", "Copione", "Voce", "Slide", "Montaggio", "Caricamento nel corso"],
    "short": ["Gancio iniziale", "Ripresa o taglio", "Sottotitoli", "Didascalia"],
    "post": ["Testo", "Immagine", "Rilettura"],
    "newsletter": ["Scaletta", "Testo", "Oggetto della mail", "Invio di prova"],
    "articolo": ["Scaletta", "Testo", "Rilettura", "Immagine"],
    "altro": [],
}
METRICHE = [("visualizzazioni", "Visualizzazioni"), ("mi_piace", "Mi piace"), ("commenti", "Commenti"), ("clic", "Clic"),
            ("iscritti", "Iscritti portati")]
NOMI_TIPO, NOMI_STATO, NOMI_METRICA = dict(TIPI), dict(STATI), dict(METRICHE)

schema("""
create table if not exists regia_contenuti(id integer primary key, titolo text not null, tipo text not null default 'altro',
  canali text not null default '[]', stato text not null default 'idea', data_prevista text not null default '',
  data_uscita text not null default '', responsabile_id int, serie text not null default '',
  link_materiale text not null default '', link_pubblico text not null default '', passi text not null default '[]',
  note text not null default '', visualizzazioni int, mi_piace int, commenti int, clic int, iscritti int,
  risultati_letti text not null default '', creato text not null, aggiornato text not null, creato_da text);
create index if not exists regia_contenuti_stato on regia_contenuti(stato, data_prevista);
""")

innesco("contenuto_pubblicato", "Un contenuto è stato pubblicato", ["tipo"])


# ---------------------------------------------------------------- impostazioni (canali e passi di ogni tipo)

def _lista(v, n=40, quanti=30):
    out, visti = [], set()
    for x in v if isinstance(v, list) else []:
        x = re.sub(r"\s+", " ", str(x)).strip()[:n]
        if x and x.lower() not in visti:
            visti.add(x.lower())
            out.append(x)
    return out[:quanti]


def canali():
    try:
        return _lista(json.loads(imp("regia_canali") or "[]")) or list(CANALI)
    except ValueError:
        return list(CANALI)


def checklist():
    try:
        salvate = json.loads(imp("regia_checklist") or "{}")
    except ValueError:
        salvate = {}
    return {k: (_lista(salvate[k], 80) if isinstance(salvate, dict) and k in salvate else list(v)) for k, v in CHECKLIST.items()}


def _team():
    return righe("select id, nome from utenti where ruolo in ('admin','team') and attivo=1 order by nome")


# ---------------------------------------------------------------- lettura e controllo dei campi

class Sbagliato(Exception):
    pass


def _data(j, campo, nome):
    t = testo(j, campo, 10)
    if not t:
        return ""
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", t):
            raise ValueError
        date.fromisoformat(t)
    except ValueError:
        raise Sbagliato(f"{nome}: la data non è valida.")
    return t


def _link(j, campo, nome):
    t = testo(j, campo, 500).replace(" ", "")
    if not t:
        return ""
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.\-]*:", t):
        t = "https://" + t
    if not re.match(r"^https?://[^/\s]+\.[^/\s]+", t, re.I):
        raise Sbagliato(f"{nome}: scrivi un indirizzo che comincia con https://")
    return t


def _numero(j, campo):
    v = j.get(campo)
    if v is None or str(v).strip() == "":
        return None
    try:
        n = int(str(v).strip().replace(".", "").replace(" ", ""))
    except ValueError:
        raise Sbagliato(f"{NOMI_METRICA[campo]}: scrivi un numero intero, senza virgole.")
    if not 0 <= n <= 10 ** 10:
        raise Sbagliato(f"{NOMI_METRICA[campo]}: il numero non può essere negativo.")
    return n


def _passi(v):
    out = []
    for p in v if isinstance(v, list) else []:
        if isinstance(p, dict):
            t = re.sub(r"\s+", " ", str(p.get("testo") or "")).strip()[:120]
            if t:
                out.append({"testo": t, "fatto": bool(p.get("fatto"))})
    return out[:30]


def _leggi(j):
    """Dai dati arrivati tiene solo i campi presenti, già controllati. Solleva Sbagliato con la frase da mostrare."""
    if not isinstance(j, dict):
        raise Sbagliato("Dati non leggibili: ricarica la pagina e riprova.")
    v = {}
    if "titolo" in j:
        v["titolo"] = testo(j, "titolo", 200)
        if len(v["titolo"]) < 2:
            raise Sbagliato("Scrivi un titolo (almeno 2 lettere).")
    if "tipo" in j:
        if j["tipo"] not in NOMI_TIPO:
            raise Sbagliato("Scegli il tipo di contenuto dall'elenco.")
        v["tipo"] = j["tipo"]
    if "stato" in j:
        if j["stato"] not in NOMI_STATO:
            raise Sbagliato("Scegli lo stato dall'elenco.")
        v["stato"] = j["stato"]
    if "canali" in j:
        v["canali"] = json.dumps(_lista(j["canali"], 40, 12), ensure_ascii=False)
    if "data_prevista" in j:
        v["data_prevista"] = _data(j, "data_prevista", "Data prevista")
    if "data_uscita" in j:
        v["data_uscita"] = _data(j, "data_uscita", "Data di uscita")
    if "responsabile_id" in j:
        r = j["responsabile_id"]
        if r in (None, "", 0, "0"):
            v["responsabile_id"] = None
        else:
            try:
                r = int(r)
            except (TypeError, ValueError):
                r = -1
            if r not in [u["id"] for u in _team()]:
                raise Sbagliato("Il responsabile deve essere una persona del team.")
            v["responsabile_id"] = r
    if "serie" in j:
        v["serie"] = testo(j, "serie", 80)
    if "link_materiale" in j:
        v["link_materiale"] = _link(j, "link_materiale", "Link al materiale")
    if "link_pubblico" in j:
        v["link_pubblico"] = _link(j, "link_pubblico", "Link pubblico")
    if "passi" in j:
        v["passi"] = json.dumps(_passi(j["passi"]), ensure_ascii=False)
    if "note" in j:
        v["note"] = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", str(j.get("note") or "")).strip()[:4000]
    for m, _ in METRICHE:
        if m in j:
            v[m] = _numero(j, m)
    if "risultati_letti" in j:
        v["risultati_letti"] = _data(j, "risultati_letti", "Data di lettura dei risultati")
    return v


SELEZIONE = ("select c.*, u.nome responsabile from regia_contenuti c left join utenti u on u.id=c.responsabile_id ")


def _fuori(x):
    for k in ("canali", "passi"):
        try:
            x[k] = json.loads(x[k] or "[]")
        except ValueError:
            x[k] = []
    x["tipo_nome"], x["stato_nome"] = NOMI_TIPO.get(x["tipo"], x["tipo"]), NOMI_STATO.get(x["stato"], x["stato"])
    x["in_ritardo"] = bool(x["data_prevista"]) and x["data_prevista"] < oggi() and x["stato"] != "pubblicato"
    return x


def _uno(cid):
    x = una(SELEZIONE + "where c.id=?", (cid,))
    return _fuori(x) if x else None


def _scaduti():
    return una("select count(*) n from regia_contenuti where data_prevista<>'' and data_prevista<? and stato<>'pubblicato'", (oggi(),))["n"]


def _crea(v, autore):
    """Mette le cose che mancano e scrive la riga. -> id"""
    v.setdefault("tipo", "altro")
    v.setdefault("stato", "idea")
    if "passi" not in v:
        v["passi"] = json.dumps([{"testo": t, "fatto": False} for t in checklist()[v["tipo"]]], ensure_ascii=False)
    if v["stato"] == "pubblicato" and not v.get("data_uscita"):
        v["data_uscita"] = oggi()
    if any(v.get(m) is not None for m, _ in METRICHE) and not v.get("risultati_letti"):
        v["risultati_letti"] = oggi()
    v.update(creato=ora(), aggiornato=ora(), creato_da=autore)
    cur = db().execute(f"insert into regia_contenuti({', '.join(v)}) values({', '.join('?' * len(v))})", list(v.values()))
    db().commit()
    return cur.lastrowid


def _pubblicato(x):
    evento("contenuto_pubblicato", None, tipo=x["tipo_nome"], tipo_id=x["tipo"], titolo=x["titolo"], contenuto_id=x["id"],
           serie=x["serie"], link=x["link_pubblico"])


# ---------------------------------------------------------------- rotte

@bp.route("/api/regia")
@solo_team
def tutto():
    cont = [_fuori(x) for x in righe(SELEZIONE + "order by c.id desc")]
    serie = sorted({x["serie"] for x in cont if x["serie"]}, key=str.lower)
    return jsonify(contenuti=cont, tipi=TIPI, stati=STATI, metriche=METRICHE, canali=canali(), checklist=checklist(),
                   team=_team(), serie=serie, scaduti=_scaduti(), oggi=oggi())


@bp.route("/api/regia/conto")
@solo_team
def conto():
    return jsonify(scaduti=_scaduti())


@bp.route("/api/regia", methods=["POST"])
@solo_team
def crea():
    try:
        v = _leggi(request.get_json(force=True, silent=True))
    except Sbagliato as e:
        return errore(str(e))
    if "titolo" not in v:
        return errore("Scrivi un titolo (almeno 2 lettere).")
    cid = _crea(v, g.utente["nome"])
    x = _uno(cid)
    if x["stato"] == "pubblicato":
        _pubblicato(x)
    return jsonify(ok=True, contenuto=x, scaduti=_scaduti())


@bp.route("/api/regia/<int:cid>", methods=["POST", "DELETE"])
@solo_team
def cambia(cid):
    prima = _uno(cid)
    if not prima:
        return errore("Questo contenuto non c'è più: forse qualcuno l'ha eliminato.", 404)
    d = db()
    if request.method == "DELETE":
        d.execute("delete from regia_contenuti where id=?", (cid,))
        d.commit()
        registro("eliminato contenuto dalla regia", prima["titolo"])
        return jsonify(ok=True, scaduti=_scaduti())
    try:
        v = _leggi(request.get_json(force=True, silent=True))
    except Sbagliato as e:
        return errore(str(e))
    esce_ora = v.get("stato") == "pubblicato" and prima["stato"] != "pubblicato"
    # un contenuto pubblicato ha sempre la sua data di uscita: se manca, è oggi
    if v.get("stato", prima["stato"]) == "pubblicato" and not (v["data_uscita"] if "data_uscita" in v else prima["data_uscita"]):
        v["data_uscita"] = oggi()
    if any(v.get(m) is not None for m, _ in METRICHE) and not (v["risultati_letti"] if "risultati_letti" in v else prima["risultati_letti"]):
        v["risultati_letti"] = oggi()
    v["aggiornato"] = ora()
    d.execute(f"update regia_contenuti set {', '.join(k + '=?' for k in v)} where id=?", list(v.values()) + [cid])
    d.commit()
    x = _uno(cid)
    if esce_ora:
        _pubblicato(x)
    return jsonify(ok=True, contenuto=x, scaduti=_scaduti())


@bp.route("/api/regia/impostazioni", methods=["POST"])
@solo_team
def impostazioni():
    j = request.get_json(force=True, silent=True) or {}
    if "canali" in j:
        nuovi = _lista(j["canali"])
        if not nuovi:
            return errore("Serve almeno un canale.")
        metti_imp("regia_canali", json.dumps(nuovi, ensure_ascii=False))
    if "checklist" in j:
        if not isinstance(j["checklist"], dict):
            return errore("Dati non leggibili: ricarica la pagina e riprova.")
        attuali = checklist()
        for k in CHECKLIST:
            if k in j["checklist"]:
                attuali[k] = _lista(j["checklist"][k], 80)
        metti_imp("regia_checklist", json.dumps(attuali, ensure_ascii=False))
    registro("impostazioni della regia", ", ".join(k for k in ("canali", "checklist") if k in j))
    return jsonify(ok=True, canali=canali(), checklist=checklist())


def _riassunto(gruppo):
    """Totali e medie di un gruppo di contenuti: contano solo i numeri scritti davvero (un campo vuoto non è zero)."""
    out = dict(contenuti=len(gruppo), con_risultati=sum(1 for x in gruppo if any(x[m] is not None for m, _ in METRICHE)),
               totali={}, medie={})
    for m, _ in METRICHE:
        v = [x[m] for x in gruppo if x[m] is not None]
        out["totali"][m] = sum(v) if v else None
        out["medie"][m] = round(sum(v) / len(v), 1) if v else None
    return out


@bp.route("/api/regia/risultati")
@solo_team
def risultati():
    try:
        al = _data(request.args, "al", "Fine del periodo") or oggi()
        dal = _data(request.args, "dal", "Inizio del periodo") or (date.fromisoformat(al) - timedelta(days=89)).isoformat()
    except Sbagliato as e:
        return errore(str(e))
    if dal > al:
        return errore("Il periodo è al contrario: la data d'inizio viene dopo quella di fine.")
    if (date.fromisoformat(al) - date.fromisoformat(dal)).days > 731:
        return errore("Periodo troppo lungo: scegli al massimo due anni.")
    per = request.args.get("per") if request.args.get("per") in NOMI_METRICA else "visualizzazioni"
    usciti = [_fuori(x) for x in righe(SELEZIONE + "where c.stato='pubblicato' and c.data_uscita>=? and c.data_uscita<=? "
                                                   "order by c.data_uscita desc, c.id desc", (dal, al))]
    per_tipo = [dict(chiave=k, nome=n, **_riassunto([x for x in usciti if x["tipo"] == k])) for k, n in TIPI]
    nomi_canali = canali() + sorted({c for x in usciti for c in x["canali"]} - set(canali()))
    per_canale = [dict(chiave=c, nome=c, **_riassunto([x for x in usciti if c in x["canali"]])) for c in nomi_canali]
    migliori = sorted([x for x in usciti if x[per] is not None], key=lambda x: -x[per])[:5]
    # ritmo: quante uscite in ogni settimana (da lunedì) del periodo, anche quelle a zero
    lun = date.fromisoformat(dal) - timedelta(days=date.fromisoformat(dal).weekday())
    ritmo = []
    while lun.isoformat() <= al:
        fine = (lun + timedelta(days=6)).isoformat()
        ritmo.append(dict(da=lun.isoformat(), a=fine, n=sum(1 for x in usciti if lun.isoformat() <= x["data_uscita"] <= fine)))
        lun += timedelta(days=7)
    campi = ("id", "titolo", "tipo", "tipo_nome", "canali", "data_uscita", "serie", "risultati_letti") + tuple(m for m, _ in METRICHE)
    return jsonify(dal=dal, al=al, per=per, metriche=METRICHE, totale=_riassunto(usciti),
                   per_tipo=[t for t in per_tipo if t["contenuti"]], per_canale=[c for c in per_canale if c["contenuti"]],
                   migliori=[{k: x[k] for k in campi} for x in migliori], ritmo=ritmo,
                   media_settimana=round(len(usciti) / len(ritmo), 1) if ritmo else 0,
                   senza_risultati=[{k: x[k] for k in campi} for x in usciti if all(x[m] is None for m, _ in METRICHE)][:20])


# ---------------------------------------------------------------- automazioni e cruscotto

@azione("idea_contenuto", "Aggiungi un'idea alla regia",
        [dict(nome="titolo", etichetta="Titolo dell'idea (puoi usare i dati dell'evento: {titolo}, {categoria}, {nome}…)", tipo="testo"),
         dict(nome="tipo", etichetta="Tipo di contenuto", tipo="scelta", scelte=TIPI)])
def _az_idea(contatto_id, p, dati):
    valori = dict(dati or {})
    if contatto_id:
        c = una("select nome, cognome, uo from contatti where id=?", (contatto_id,))
        for k, v in (c or {}).items():
            valori.setdefault(k, v or "")
    titolo = re.sub(r"\{(\w+)\}", lambda m: str(valori.get(m.group(1), "")), str(p.get("titolo") or ""))
    titolo = re.sub(r"\s+", " ", titolo).strip()[:200]
    if len(titolo) < 2:
        return "titolo mancante: idea non aggiunta"
    _crea(dict(titolo=titolo, tipo=p.get("tipo") if p.get("tipo") in NOMI_TIPO else "altro", stato="idea"), "automazione")
    return f"idea aggiunta: {titolo[:60]}"


@riquadro
def _riquadri():
    o = date.today()
    lav = una("select count(*) n from regia_contenuti where stato='lavorazione'")["n"]
    prog = una("select count(*) n from regia_contenuti where stato='programmato' and data_prevista>=? and data_prevista<=?",
               (o.isoformat(), (o + timedelta(days=7)).isoformat()))["n"]
    mese = una("select count(*) n from regia_contenuti where stato='pubblicato' and substr(data_uscita,1,7)=?", (o.isoformat()[:7],))["n"]
    scaduti = _scaduti()
    return [dict(titolo="Contenuti in lavorazione", valore=lav, vista="regia", nota=f"{scaduti} oltre la data prevista" if scaduti else "",
                 tono="attenzione" if scaduti else ""),
            dict(titolo="In uscita nei prossimi 7 giorni", valore=prog, vista="regia", nota="contenuti programmati"),
            dict(titolo="Pubblicati questo mese", valore=mese, vista="regia", tono="bene" if mese else "", nota="contenuti usciti")]
