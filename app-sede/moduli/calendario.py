"""Calendario: un solo posto dove vedere tutto ciò che ha una data.

Legge (e non tocca mai) le tabelle degli altri moduli: appuntamenti, assemblee, tavolo di trattativa, attività,
regia, sondaggi, campagne, sportello, pratiche e sessioni dal vivo dei corsi. Ogni fonte è letta
per conto suo: se una tabella manca o è cambiata, quella fonte viene saltata e il resto funziona.
Le sole cose che il modulo scrive sono le «fasce bloccate» e le note del calendario, più l'indirizzo iCal
personale. Tutti gli orari sono ore di Roma, scritte senza fuso; nei file .ics diventano UTC.
Fuori dalla piattaforma (file .ics e indirizzo iCal) escono solo orario e tipo di voce: mai nomi o dettagli.
"""
import re
import secrets
from datetime import date, datetime, timedelta, timezone

from flask import Blueprint, Response, g, jsonify, request

import nucleo
from nucleo import db, errore, registro, righe, riquadro, schema, solo_team, testo, una

bp = Blueprint("calendario", __name__)

schema("""
create table if not exists calendario_voci(id integer primary key, tipo text not null default 'fascia', titolo text not null,
  data text not null, ora text, data_fine text not null, ora_fine text, tutto_giorno int not null default 0,
  colore text not null default 'verde', utente_id int, ripeti text not null default '', ripeti_fino text,
  note text not null default '', uid text not null, creato text not null, aggiornato text not null, creato_da text);
create index if not exists calendario_voci_data on calendario_voci(data, data_fine);
create table if not exists calendario_feed(utente_id int primary key, token text unique not null,
  ambito text not null default 'mie', creato text not null);
""")

FUSO = "Europe/Rome"
COLORI = {"verde": "Verde", "oro": "Oro", "rosso": "Rosso", "blu": "Blu", "grigio": "Grigio"}
RIPETI = {"": "Non si ripete", "settimana": "Ogni settimana", "mese": "Ogni mese"}
PROPRIE = {"fascia": "fasce", "nota": "note"}
# tipo -> (nome nel filtro, titolo generico per i calendari esterni, colore, vista d'origine)
TIPI = {
    "appuntamenti": ("Appuntamenti", "Appuntamento", "verde", "appuntamenti"),
    "assemblee": ("Assemblee ed eventi", "Assemblea", "blu", "assemblee"),
    "tavolo": ("Tavolo di trattativa", "Incontro di trattativa", "oro", "tavolo"),
    "attivita": ("Attività in scadenza", "Attività in scadenza", "rosso", "attivita"),
    "regia": ("Contenuti in uscita", "Contenuto in uscita", "grigio", "regia"),
    "sondaggi": ("Sondaggi in chiusura", "Sondaggio in chiusura", "blu", "sondaggi"),
    "campagne": ("Campagne di posta", "Campagna di posta", "verde", "campagne"),
    "sportello": ("Sportello", "Risposta dello sportello da dare", "rosso", "sportello"),
    "pratiche": ("Pratiche", "Scadenza di una pratica", "oro", "pratiche"),
    "corsi": ("Lezioni dal vivo", "Lezione dal vivo", "verde", "corsi"),
    "fasce": ("Fasce bloccate", "Fascia bloccata", "verde", "calendario"),
    "note": ("Note", "Nota", "oro", "calendario"),
}
MAX_GIORNI = 400            # il periodo più lungo che si può chiedere in una volta
MAX_DURATA = 31             # giorni: quanto può durare al massimo una voce del calendario
FEED_INDIETRO, FEED_AVANTI = 30, 365
ORA = re.compile(r"([01]\d|2[0-3]):[0-5]\d")
TENTATIVI_FEED = {}


# ---------------------------------------------------------------- tempo

def _zona():
    from zoneinfo import ZoneInfo
    return ZoneInfo(FUSO)


def _adesso():
    """Adesso a Roma, senza fuso. Un punto solo: le prove lo sostituiscono."""
    try:
        return datetime.now(_zona()).replace(tzinfo=None, microsecond=0)
    except Exception:
        return datetime.now().replace(microsecond=0)


def _ultima_domenica(anno, mese):
    d = date(anno, mese, 31)
    return d - timedelta(days=(d.weekday() + 1) % 7)


def _scarto_a_mano(dt):
    """Ore da togliere a un'ora di Roma per avere l'UTC, con la regola europea: ora legale dall'ultima domenica
    di marzo alle 2 all'ultima domenica di ottobre alle 3. Serve solo se sul server manca l'elenco dei fusi."""
    inizio = datetime.combine(_ultima_domenica(dt.year, 3), datetime.min.time()) + timedelta(hours=3)
    fine = datetime.combine(_ultima_domenica(dt.year, 10), datetime.min.time()) + timedelta(hours=3)
    return 2 if inizio <= dt < fine else 1


def _utc(dt):
    """Un'ora di Roma (senza fuso) -> la stessa ora in UTC. Un'ora che non esiste (la notte del passaggio all'ora
    legale) scivola avanti di un'ora; un'ora che c'è due volte (a fine ottobre) vale la prima."""
    try:
        return dt.replace(tzinfo=_zona()).astimezone(timezone.utc)
    except Exception:
        return (dt - timedelta(hours=_scarto_a_mano(dt))).replace(tzinfo=timezone.utc)


def _da_locale_del_server(s):
    """Un orario scritto con l'orologio del server (così fanno alcuni moduli) -> ora di Roma senza fuso."""
    dt = datetime.fromisoformat(s)
    try:
        return dt.astimezone(_zona()).replace(tzinfo=None)
    except Exception:
        return dt


def _giorno(s):
    """Data ISO valida (i primi 10 caratteri) oppure None."""
    try:
        s = str(s or "")[:10]
        return date.fromisoformat(s).isoformat() if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s) else None
    except ValueError:
        return None


def _hhmm(s):
    s = str(s or "")[:5]
    return s if ORA.fullmatch(s) else None


def _piu_minuti(giorno, ora, minuti):
    return (datetime.fromisoformat(f"{giorno}T{ora}") + timedelta(minutes=minuti)).isoformat(timespec="minutes")


# ---------------------------------------------------------------- voci

def _voce(tipo, rid, titolo, inizio, fine=None, tutto=False, generico=None, persona_id=None, luogo="", dettaglio="",
          stato="", par="", colore=None, **altro):
    """Una voce del calendario, uguale per tutte le fonti. inizio e fine: «AAAA-MM-GG» se dura tutto il giorno,
    altrimenti «AAAA-MM-GGTHH:MM». La fine di una voce di tutto il giorno è l'ultimo giorno compreso."""
    nome, gen, col, vista = TIPI[tipo]
    return dict(chiave=f"{tipo}:{rid}", tipo=tipo, titolo=str(titolo or gen)[:200], generico=generico or gen, inizio=inizio,
                fine=fine or inizio, tutto=bool(tutto), persona_id=persona_id, luogo=str(luogo or "")[:200],
                dettaglio=str(dettaglio or "")[:400], stato=stato or "", vista=vista, par=str(par or ""),
                colore=colore if colore in COLORI else col, **altro)


def _colonne(tabella):
    """Le colonne di una tabella (nome fisso, mai dell'utente). Lista vuota se la tabella non c'è."""
    return [r["name"] for r in righe(f"pragma table_info({tabella})")]


def _prima(colonne, *nomi):
    return next((n for n in nomi if n in colonne), None)


def _f_appuntamenti(dal, al):
    stati = {"prenotato": "Prenotato", "svolto": "Svolto", "mancato": "Non si è presentato"}
    modi = {"presenza": "Di persona", "telefonata": "Telefonata", "videochiamata": "Videochiamata"}
    out = []
    for a in righe("select a.id, a.data, a.ora, a.fine, a.modo, a.luogo, a.categoria, a.stato, a.delegato_id, "
                   "trim(coalesce(c.nome, '') || ' ' || coalesce(c.cognome, '')) chi from appuntamenti a "
                   "left join contatti c on c.id=a.contatto_id where a.stato<>'annullato' and a.data between ? and ? order by a.data, a.ora", (dal, al)):
        giorno, ora, fine = _giorno(a["data"]), _hhmm(a["ora"]), _hhmm(a["fine"])
        if not giorno or not ora:
            continue
        out.append(_voce("appuntamenti", a["id"], f"Appuntamento con {a['chi']}" if a["chi"] else "Appuntamento", f"{giorno}T{ora}",
                         f"{giorno}T{fine}" if fine and fine > ora else _piu_minuti(giorno, ora, 30), persona_id=a["delegato_id"],
                         luogo=a["luogo"] if a["modo"] == "presenza" else "", stato=stati.get(a["stato"], a["stato"]),
                         dettaglio=" · ".join(x for x in (a["categoria"], modi.get(a["modo"], "")) if x)))
    return out


def _f_assemblee(dal, al):
    tipi = {"assemblea": "Assemblea", "riunione": "Riunione", "formazione": "Incontro formativo"}
    stati = {"bozza": "Bozza", "pubblicata": "Pubblicata", "conclusa": "Conclusa"}
    out = []
    for e in righe("select id, tipo, titolo, data, ora_inizio, ora_fine, luogo, uo, stato from assemblee_eventi "
                   "where stato<>'annullata' and data between ? and ? order by data, ora_inizio", (dal, al)):
        giorno, ora, fine = _giorno(e["data"]), _hhmm(e["ora_inizio"]), _hhmm(e["ora_fine"])
        if not giorno or not ora:
            continue
        nome = tipi.get(e["tipo"], "Evento")
        out.append(_voce("assemblee", e["id"], e["titolo"], f"{giorno}T{ora}", f"{giorno}T{fine}" if fine and fine > ora else _piu_minuti(giorno, ora, 60),
                         generico=nome, luogo=e["luogo"], stato=stati.get(e["stato"], e["stato"]), par=e["id"],
                         dettaglio=" · ".join(x for x in (nome, e["uo"]) if x)))
    return out


def _f_tavolo(dal, al):
    out = []
    for i in righe("select i.id, i.data, i.luogo, i.trattativa_id, t.titolo, t.controparte from tavolo_incontri i "
                   "join tavolo_trattative t on t.id=i.trattativa_id where substr(i.data, 1, 10) between ? and ? order by i.data", (dal, al)):
        giorno = _giorno(i["data"])
        if giorno:
            out.append(_voce("tavolo", f"incontro-{i['id']}", f"Incontro: {i['titolo']}", giorno, tutto=True, luogo=i["luogo"], par=i["trattativa_id"],
                             dettaglio=f"Con {i['controparte']}" if i["controparte"] else ""))
    chi = {"noi": "Noi", "controparte": "La controparte"}
    for p in righe("select p.id, p.cosa, p.scadenza, p.chi, p.chi_nome, p.trattativa_id, t.titolo from tavolo_impegni p "
                   "join tavolo_trattative t on t.id=p.trattativa_id where p.stato='aperto' and p.scadenza is not null "
                   "and substr(p.scadenza, 1, 10) between ? and ? order by p.scadenza", (dal, al)):
        giorno = _giorno(p["scadenza"])
        if giorno:
            out.append(_voce("tavolo", f"impegno-{p['id']}", f"Scade un impegno: {p['cosa'][:120]}", giorno, tutto=True, par=p["trattativa_id"],
                             generico="Scadenza di un impegno", stato="Aperto",
                             dettaglio=f"{chi.get(p['chi'], p['chi_nome'] or 'Una persona')} · trattativa «{p['titolo']}»"))
    return out


def _f_attivita(dal, al):
    out = []
    for a in righe("select a.id, a.titolo, a.scadenza, a.assegnata_a, trim(coalesce(c.nome, '') || ' ' || coalesce(c.cognome, '')) chi "
                   "from contatti_attivita a left join contatti c on c.id=a.contatto_id where a.fatta=0 and a.scadenza is not null "
                   "and substr(a.scadenza, 1, 10) between ? and ? order by a.scadenza", (dal, al)):
        giorno = _giorno(a["scadenza"])
        if giorno:
            out.append(_voce("attivita", a["id"], a["titolo"], giorno, tutto=True, persona_id=a["assegnata_a"], stato="Da fare",
                             dettaglio=f"Riguarda {a['chi']}" if a["chi"] else ""))
    return out


def _f_regia(dal, al):
    tipi = {"video": "Video YouTube", "lezione": "Lezione di corso", "short": "Short / reel", "post": "Post", "newsletter": "Newsletter",
            "articolo": "Articolo", "altro": "Contenuto"}
    stati = {"idea": "Idea", "lavorazione": "In lavorazione", "pronto": "Pronto", "programmato": "Programmato"}
    out = []
    for c in righe("select id, titolo, tipo, stato, data_prevista, responsabile_id, serie from regia_contenuti "
                   "where stato<>'pubblicato' and data_prevista<>'' and substr(data_prevista, 1, 10) between ? and ? order by data_prevista", (dal, al)):
        giorno = _giorno(c["data_prevista"])
        if giorno:
            out.append(_voce("regia", c["id"], c["titolo"], giorno, tutto=True, persona_id=c["responsabile_id"], stato=stati.get(c["stato"], c["stato"]),
                             dettaglio=" · ".join(x for x in (tipi.get(c["tipo"], ""), c["serie"]) if x)))
    return out


def _f_sondaggi(dal, al):
    out = []
    for s in righe("select id, titolo, chiusura from sondaggi where stato='aperto' and chiusura is not null and chiusura<>'' "
                   "and substr(chiusura, 1, 10) between ? and ? order by chiusura", (dal, al)):
        giorno = _giorno(s["chiusura"])
        if giorno:
            out.append(_voce("sondaggi", s["id"], f"Chiude il sondaggio: {s['titolo']}", giorno, tutto=True, stato="Aperto", par=s["id"],
                             dettaglio="È l'ultimo giorno in cui si può votare."))
    return out


def _f_campagne(dal, al):
    """Il modulo Campagne oggi non ha un invio programmato: l'unica data futura è «prossimo», l'ora in cui parte il
    prossimo gruppo di mail di una campagna in corso. Se un giorno comparirà una colonna con la data programmata, viene letta."""
    out, col = [], _colonne("campagne")
    if not col:
        raise LookupError("campagne")
    if "prossimo" in col:
        for c in righe("select id, oggetto, prossimo from campagne where stato='in corso' and prossimo is not null"):
            try:
                quando = _da_locale_del_server(c["prossimo"])
            except ValueError:
                continue
            giorno = quando.date().isoformat()
            if dal <= giorno <= al:
                inizio = quando.isoformat(timespec="minutes")
                out.append(_voce("campagne", f"gruppo-{c['id']}", f"Campagna «{c['oggetto']}»: parte il prossimo gruppo di mail", inizio,
                                 _piu_minuti(giorno, inizio[11:], 15), stato="In corso", par=c["id"]))
    prog = _prima(col, "programmata", "programmata_il", "programmata_per", "invio_il", "data_invio")
    if prog:
        for c in righe(f"select id, oggetto, {prog} quando from campagne where stato in ('bozza','programmata') and {prog} is not null and {prog}<>''"):
            giorno, ora = _giorno(c["quando"]), _hhmm(str(c["quando"])[11:16])
            if giorno and dal <= giorno <= al:
                out.append(_voce("campagne", c["id"], f"Campagna programmata: {c['oggetto']}", f"{giorno}T{ora}" if ora else giorno,
                                 _piu_minuti(giorno, ora, 15) if ora else None, tutto=not ora, stato="Programmata", par=c["id"]))
    return out


def _f_sportello(dal, al):
    """Lo sportello non ha scadenze scritte: la sua regola è «una richiesta non resta senza risposta più di N giorni».
    Qui quel giorno diventa una voce, per le richieste che stanno aspettando il team."""
    giorni = 3
    try:
        from moduli import sportello
        giorni = int(sportello.GIORNI_SENZA_RISPOSTA)
    except Exception:
        pass
    out = []
    for r in righe("select id, categoria, urgente, assegnata_a, aspetta_dal, creata from sportello_richieste "
                   "where aspetta_team=1 and stato in ('ricevuta','in_carico')"):
        da = _giorno(r["aspetta_dal"] or r["creata"])
        if not da:
            continue
        giorno = (date.fromisoformat(da) + timedelta(days=giorni)).isoformat()
        if dal <= giorno <= al:
            out.append(_voce("sportello", r["id"], f"Risposta da dare: {r['categoria']}", giorno, tutto=True, persona_id=r["assegnata_a"], par=r["id"],
                             stato="Urgente" if r["urgente"] else "Aspetta il team",
                             dettaglio=f"La richiesta aspetta dal {int(da[8:])}/{int(da[5:7])}: sono passati {giorni} giorni."))
    return out


CHIUSI = ("chiusa", "chiuso", "conclusa", "concluso", "archiviata", "archiviato", "annullata", "annullato", "risolta", "fatta",
          "vinta", "persa", "abbandonata")


def _f_pratiche(dal, al):
    """Le pratiche aperte che hanno una scadenza (tabella «pratiche»: titolo, scadenza, assegnata_a, esito, chiusa_il).
    Il modulo è nato insieme a questo: le colonne si cercano per nome, e se cambiano la fonte si spegne da sola."""
    out, col = [], _colonne("pratiche")
    if not col:
        raise LookupError("pratiche")
    titolo, persona = _prima(col, "titolo", "oggetto", "nome"), _prima(col, "assegnata_a", "responsabile_id", "delegato_id", "utente_id")
    scad = _prima(col, "scadenza", "data_scadenza", "scade_il", "termine")
    if not scad:
        return out
    for p in righe(f"select * from pratiche where {scad} is not null and substr({scad}, 1, 10) between ? and ? order by {scad}", (dal, al)):
        giorno = _giorno(p[scad])
        chiusa = p.get("chiusa_il") or str(p.get("esito") or "aperta").lower() != "aperta" or str(p.get("stato") or "").lower() in CHIUSI
        if not giorno or chiusa:
            continue
        out.append(_voce("pratiche", p["id"], f"Scade la pratica: {p[titolo]}" if titolo and p[titolo] else "Scade una pratica", giorno, tutto=True,
                         persona_id=p[persona] if persona else None, par=p["id"], stato="Aperta"))
    return out


def _f_corsi(dal, al):
    """Le sessioni dal vivo dei corsi (tabella «corsi_dirette»: quando = giorno e ora insieme, durata in minuti, stato).
    Si leggono anche forme vicine, se un giorno cambiasse: «corsi_sessioni» o «corsi_incontri», con «inizio» oppure
    «data» più «ora»/«ora_inizio», e una fine o una durata."""
    tabelle = [t for t in ("corsi_dirette", "corsi_sessioni", "corsi_incontri") if _colonne(t)]
    if not tabelle:
        raise LookupError("corsi: sessioni dal vivo")
    stati, out = {"programma": "In programma", "conclusa": "Conclusa"}, []
    for tab in tabelle:
        col = _colonne(tab)
        intero, gcol, ocol = _prima(col, "quando", "inizio", "data_ora"), _prima(col, "data", "giorno"), _prima(col, "ora_inizio", "ora", "dalle")
        fcol, dcol = _prima(col, "ora_fine", "fine", "alle"), _prima(col, "durata", "minuti")
        persona, titolo = _prima(col, "docente_id", "relatore_id", "responsabile_id", "utente_id"), _prima(col, "titolo", "nome", "argomento")
        chiave = intero or gcol
        if not chiave:
            continue
        for s in righe(f"select * from {tab} where substr({chiave}, 1, 10) between ? and ? order by {chiave}", (dal, al)):
            giorno = _giorno(s[chiave])
            ora = _hhmm(str(s[intero])[11:16]) if intero else _hhmm(s[ocol]) if ocol else None
            if not giorno or str(s.get("stato") or "").lower() in ("annullata", "annullato"):
                continue
            fine = None
            if ora:
                f = str(s[fcol] or "") if fcol else ""
                f = _hhmm(f[11:16]) if len(f) > 5 else _hhmm(f)
                minuti = int(s[dcol]) if dcol and str(s[dcol] or "").isdigit() and 0 < int(s[dcol]) <= 1440 else 60
                fine = f"{giorno}T{f}" if f and f > ora else _piu_minuti(giorno, ora, minuti)
            corso = una("select titolo from corsi where id=?", (s["corso_id"],)) if s.get("corso_id") else None
            nome = " · ".join(x for x in ((corso or {}).get("titolo"), s[titolo] if titolo else None) if x)
            out.append(_voce("corsi", f"{tab[6:]}-{s['id']}", f"Lezione dal vivo: {nome}" if nome else "Lezione dal vivo", f"{giorno}T{ora}" if ora else giorno, fine,
                             tutto=not ora, persona_id=s[persona] if persona else None, luogo=s.get("luogo") or "", par=s.get("corso_id") or "",
                             stato=stati.get(str(s.get("stato") or ""), "")))
    return out


def _occorrenze(v, dal, al):
    """I giorni d'inizio di una voce del calendario che toccano il periodo [dal, al] (date)."""
    primo = date.fromisoformat(v["data"])
    durata = (date.fromisoformat(v["data_fine"]) - primo).days
    fino = al
    if v["ripeti"] and v["ripeti_fino"]:
        fino = min(al, date.fromisoformat(v["ripeti_fino"]))
    if not v["ripeti"]:
        return [primo] if primo <= al and primo + timedelta(days=durata) >= dal else []
    out = []
    if v["ripeti"] == "settimana":
        salto = max(0, ((dal - timedelta(days=durata)) - primo).days // 7)
        giorno = primo + timedelta(days=7 * salto)
        while giorno <= fino:
            if giorno + timedelta(days=durata) >= dal:
                out.append(giorno)
            giorno += timedelta(days=7)
    elif v["ripeti"] == "mese":
        da = dal - timedelta(days=durata)
        anno, mese = max((primo.year, primo.month), (da.year, da.month))
        while (anno, mese) <= (fino.year, fino.month):
            try:
                giorno = date(anno, mese, primo.day)      # il 31 nei mesi corti non c'è: quel mese si salta
            except ValueError:
                giorno = None
            if giorno and primo <= giorno <= fino and giorno + timedelta(days=durata) >= dal:
                out.append(giorno)
            anno, mese = (anno + 1, 1) if mese == 12 else (anno, mese + 1)
    return out


CAMPI_VOCE = ("id", "tipo", "titolo", "data", "ora", "data_fine", "ora_fine", "tutto_giorno", "colore", "utente_id", "ripeti", "ripeti_fino", "note")


def _f_proprie(dal, al):
    out, d1, d2 = [], date.fromisoformat(dal), date.fromisoformat(al)
    for v in righe("select * from calendario_voci where (ripeti<>'' and data<=?) or (ripeti='' and data<=? and data_fine>=?) order by data, ora", (al, al, dal)):
        durata = (date.fromisoformat(v["data_fine"]) - date.fromisoformat(v["data"])).days
        for giorno in _occorrenze(v, d1, d2):
            g1, g2 = giorno.isoformat(), (giorno + timedelta(days=durata)).isoformat()
            tutto = bool(v["tutto_giorno"])
            out.append(_voce(PROPRIE.get(v["tipo"], "note"), f"{v['id']}:{g1}", v["titolo"], g1 if tutto else f"{g1}T{v['ora']}",
                             g2 if tutto else f"{g2}T{v['ora_fine']}", tutto=tutto, persona_id=v["utente_id"], colore=v["colore"],
                             dettaglio=v["note"], ripeti=v["ripeti"], propria={k: v[k] for k in CAMPI_VOCE}))
    return out


FONTI = [("appuntamenti", _f_appuntamenti), ("assemblee", _f_assemblee), ("tavolo", _f_tavolo), ("attivita", _f_attivita), ("regia", _f_regia),
         ("sondaggi", _f_sondaggi), ("campagne", _f_campagne), ("sportello", _f_sportello), ("pratiche", _f_pratiche), ("corsi", _f_corsi),
         ("proprie", _f_proprie)]


def _raccogli(dal, al):
    """Tutte le voci che toccano il periodo [dal, al] (stringhe ISO) -> (voci in ordine, nomi delle fonti saltate)."""
    voci, saltate = [], []
    for nome, f in FONTI:
        try:
            voci += f(dal, al)
        except Exception:             # tabella che manca o che è cambiata: quella fonte si salta, il resto va avanti
            saltate.append(nome)
    persone = {u["id"]: u["nome"] for u in righe("select id, nome from utenti where ruolo in ('admin','team')")}
    for v in voci:
        if v["persona_id"] not in persone:
            v["persona_id"] = None
        v["persona"] = persone.get(v["persona_id"], "")
    voci.sort(key=lambda v: (v["inizio"][:10], 0 if v["tutto"] else 1, v["inizio"], v["chiave"]))
    return voci, saltate


def _periodo():
    """Legge ?dal=&al= -> (dal, al, None) oppure (None, None, risposta d'errore)."""
    oggi = _adesso().date()
    dal = _giorno(request.args.get("dal")) if request.args.get("dal") else oggi.replace(day=1).isoformat()
    al = _giorno(request.args.get("al")) if request.args.get("al") else (date.fromisoformat(dal) + timedelta(days=41)).isoformat() if dal else None
    if not dal or not al:
        return None, None, errore("Le date del periodo non sono valide: ricarica la pagina.")
    if al < dal:
        return None, None, errore("Il periodo finisce prima di cominciare: ricarica la pagina.")
    if (date.fromisoformat(al) - date.fromisoformat(dal)).days > MAX_GIORNI:
        return None, None, errore(f"Il periodo è troppo lungo: al massimo {MAX_GIORNI} giorni alla volta.")
    return dal, al, None


def _team():
    return righe("select id, nome from utenti where ruolo in ('admin','team') and attivo=1 order by nome collate nocase")


# ---------------------------------------------------------------- rotte: lettura

@bp.route("/api/calendario")
@solo_team
def api_elenco():
    dal, al, err = _periodo()
    if err:
        return err
    voci, saltate = _raccogli(dal, al)
    tipi = [dict(id=k, nome=t[0], colore=t[2], presente=k not in saltate) for k, t in TIPI.items()]
    return jsonify(dal=dal, al=al, voci=voci, tipi=tipi, persone=_team(), io=g.utente["id"], adesso=_adesso().isoformat(timespec="minutes"),
                   colori=COLORI, ripeti=RIPETI)


# ---------------------------------------------------------------- rotte: fasce bloccate e note

def _leggi_voce(j):
    """-> (campi, None) oppure (None, frase d'errore)."""
    if not isinstance(j, dict):
        return None, "Dati non leggibili: ricarica la pagina e riprova."
    c = dict(tipo=j.get("tipo") if j.get("tipo") in PROPRIE else "fascia", titolo=testo(j, "titolo", 140),
             colore=j.get("colore") if j.get("colore") in COLORI else "verde", ripeti=j.get("ripeti") if j.get("ripeti") in RIPETI else "",
             note=re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", str(j.get("note") or "")).strip()[:1000],
             tutto_giorno=1 if j.get("tutto_giorno") in (True, 1, "1", "true", "on") else 0)
    if len(c["titolo"]) < 2:
        return None, "Scrivi un titolo di almeno 2 lettere."
    c["data"] = _giorno(j.get("data")) if len(str(j.get("data") or "")) == 10 else None
    if not c["data"]:
        return None, "Indica il giorno in cui comincia."
    fine = str(j.get("data_fine") or "")
    c["data_fine"] = c["data"] if not fine else _giorno(fine) if len(fine) == 10 else None
    if not c["data_fine"]:
        return None, "Il giorno in cui finisce non è una data valida."
    if c["data_fine"] < c["data"]:
        return None, "Il giorno di fine viene prima di quello d'inizio."
    durata = (date.fromisoformat(c["data_fine"]) - date.fromisoformat(c["data"])).days
    if durata > MAX_DURATA:
        return None, f"Una voce può durare al massimo {MAX_DURATA} giorni: per periodi più lunghi fanne due."
    if c["tutto_giorno"]:
        c["ora"] = c["ora_fine"] = None
    else:
        c["ora"], c["ora_fine"] = _hhmm(j.get("ora")), _hhmm(j.get("ora_fine"))
        if not c["ora"] or len(str(j.get("ora") or "")) != 5:
            return None, "Indica l'ora d'inizio, oppure scegli «Tutto il giorno»."
        if not j.get("ora_fine"):
            c["ora_fine"] = _hhmm(_piu_minuti(c["data"], c["ora"], 60)[11:]) if c["ora"] < "23:00" else "23:59"
        if not c["ora_fine"]:
            return None, "L'ora di fine non è valida."
        if c["data_fine"] == c["data"] and c["ora_fine"] <= c["ora"]:
            return None, "L'ora di fine deve venire dopo l'ora d'inizio."
    if c["ripeti"] == "settimana" and durata >= 7:
        return None, "Una voce che si ripete ogni settimana deve durare meno di 7 giorni."
    if c["ripeti"] == "mese" and durata >= 28:
        return None, "Una voce che si ripete ogni mese deve durare meno di 28 giorni."
    fino = str(j.get("ripeti_fino") or "")
    c["ripeti_fino"] = None
    if c["ripeti"] and fino:
        c["ripeti_fino"] = _giorno(fino) if len(fino) == 10 else None
        if not c["ripeti_fino"]:
            return None, "La data in cui smette di ripetersi non è valida."
        if c["ripeti_fino"] < c["data"]:
            return None, "La data in cui smette di ripetersi viene prima dell'inizio."
    u = j.get("utente_id")
    if u in (None, "", 0, "0"):
        c["utente_id"] = None
    elif str(u).isdigit() and int(u) in [x["id"] for x in _team()]:
        c["utente_id"] = int(u)
    else:
        return None, "La persona deve essere una del team: sceglila dall'elenco."
    return c, None


@bp.route("/api/calendario/voci", methods=["POST"])
@solo_team
def api_voce_salva():
    j = request.get_json(force=True, silent=True)
    c, err = _leggi_voce(j)
    if err:
        return errore(err)
    d, adesso = db(), _adesso().isoformat(timespec="seconds")
    if j.get("id"):
        v = una("select id from calendario_voci where id=?", (j["id"],)) if str(j["id"]).isdigit() else None
        if not v:
            return errore("Questa voce non c'è più: forse qualcuno l'ha eliminata. Ricarica la pagina.", 404)
        d.execute(f"update calendario_voci set {', '.join(k + '=?' for k in c)}, aggiornato=? where id=?", (*c.values(), adesso, v["id"]))
        vid = v["id"]
    else:
        vid = d.execute(f"insert into calendario_voci({', '.join(c)}, uid, creato, aggiornato, creato_da) values({', '.join('?' * len(c))},?,?,?,?)",
                        (*c.values(), secrets.token_hex(12), adesso, adesso, g.utente["nome"])).lastrowid
    d.commit()
    return jsonify(ok=True, id=vid)


@bp.route("/api/calendario/voci/<int:vid>", methods=["DELETE"])
@solo_team
def api_voce_elimina(vid):
    v = una("select * from calendario_voci where id=?", (vid,))
    if not v:
        return errore("Questa voce non c'è più: forse qualcuno l'ha già eliminata.", 404)
    db().execute("delete from calendario_voci where id=?", (vid,))
    db().commit()
    registro("calendario: eliminata voce", f"{v['titolo']} ({v['data']})")
    return jsonify(ok=True)


# ---------------------------------------------------------------- .ics

def _ics_testo(s):
    s = re.sub(r"[\x00-\x09\x0b-\x1f\x7f]", " ", str(s or "").replace("\r\n", "\n").replace("\r", "\n"))
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _ics_piega(riga):
    """Le righe lunghe si spezzano a 75 ottetti (la continuazione comincia con uno spazio, che conta),
    senza tagliare a metà una lettera accentata."""
    pezzi, corrente, lung = [], "", 0
    for ch in riga:
        n = len(ch.encode("utf-8"))
        if lung + n > (75 if not pezzi else 74):
            pezzi.append(corrente)
            corrente, lung = "", 0
        corrente += ch
        lung += n
    pezzi.append(corrente)
    return "\r\n ".join(pezzi)


def _ics(voci, nome):
    """Il calendario in formato iCalendar. Per ogni voce escono solo: orario, titolo generico («Appuntamento») e tipo.
    Niente titoli veri, nomi, luoghi o note: il file finisce fuori dalla piattaforma.
    Gli orari sono in UTC, calcolati giorno per giorno dall'ora di Roma: così l'ora legale è sempre giusta."""
    timbro = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Sede digitale//Calendario//IT", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
         "X-WR-CALNAME:" + _ics_testo(nome), "X-WR-TIMEZONE:" + FUSO]
    for v in voci:
        uid = re.sub(r"[^A-Za-z0-9-]", "-", v["chiave"])
        L += ["BEGIN:VEVENT", f"UID:{uid}@sede-digitale", "DTSTAMP:" + timbro]
        if v["tutto"]:
            dopo = (date.fromisoformat(v["fine"][:10]) + timedelta(days=1)).strftime("%Y%m%d")
            L += ["DTSTART;VALUE=DATE:" + v["inizio"][:10].replace("-", ""), "DTEND;VALUE=DATE:" + dopo]
        else:
            inizio, fine = _utc(datetime.fromisoformat(v["inizio"])), _utc(datetime.fromisoformat(v["fine"]))
            if fine <= inizio:        # capita solo a cavallo del cambio d'ora: la voce dura comunque qualcosa
                fine = inizio + max(datetime.fromisoformat(v["fine"]) - datetime.fromisoformat(v["inizio"]), timedelta(minutes=15))
            L += ["DTSTART:" + inizio.strftime("%Y%m%dT%H%M%SZ"), "DTEND:" + fine.strftime("%Y%m%dT%H%M%SZ")]
        L += ["SUMMARY:" + _ics_testo(v["generico"]), "CATEGORIES:" + _ics_testo(TIPI[v["tipo"]][0]),
              "TRANSP:" + ("TRANSPARENT" if v["tutto"] else "OPAQUE"), "END:VEVENT"]
    L.append("END:VCALENDAR")
    return "\r\n".join(_ics_piega(r) for r in L) + "\r\n"


def _risposta_ics(corpo, nome_file=None):
    r = Response(corpo, mimetype="text/calendar")
    r.headers["Content-Type"] = "text/calendar; charset=utf-8"
    if nome_file:
        r.headers["Content-Disposition"] = f'attachment; filename="{nome_file}"'
    return r


def _filtra(voci, tipi=None, persona=None):
    """tipi: insieme di tipi da tenere (None = tutti). persona: tiene le sue voci e quelle di tutta la sede."""
    return [v for v in voci if (tipi is None or v["tipo"] in tipi) and (not persona or v["persona_id"] in (None, persona))]


@bp.route("/api/calendario/esporta.ics")
@solo_team
def api_esporta():
    dal, al, err = _periodo()
    if err:
        return err
    tipi = {t for t in request.args["tipi"].split(",") if t in TIPI} if "tipi" in request.args else None
    persona = int(request.args["persona"]) if request.args.get("persona", "").isdigit() else None
    voci = _filtra(_raccogli(dal, al)[0], tipi, persona)
    return _risposta_ics(_ics(voci, f"{nucleo.imp('nome_sede')} · calendario"), f"calendario-{dal}-{al}.ics")


# ---------------------------------------------------------------- indirizzo iCal personale

def _feed(utente_id):
    f = una("select * from calendario_feed where utente_id=?", (utente_id,))
    if not f:
        return dict(attivo=False, indirizzo="", ambito="mie")
    return dict(attivo=True, indirizzo=f"{nucleo.indirizzo_base()}/cal/{f['token']}.ics", ambito=f["ambito"], creato=f["creato"],
                giorni_indietro=FEED_INDIETRO, giorni_avanti=FEED_AVANTI)


@bp.route("/api/calendario/feed", methods=["GET", "POST"])
@solo_team
def api_feed():
    """GET: il mio indirizzo (se c'è). POST {azione: crea | rigenera | spegni | ambito, ambito: mie | tutte}."""
    uid = g.utente["id"]
    if request.method == "POST":
        j = request.get_json(force=True, silent=True) or {}
        azione, d, adesso = j.get("azione"), db(), _adesso().isoformat(timespec="seconds")
        c = una("select * from calendario_feed where utente_id=?", (uid,))
        if azione == "crea":
            if not c:
                d.execute("insert into calendario_feed(utente_id, token, creato) values(?,?,?)", (uid, secrets.token_urlsafe(32), adesso))
        elif azione == "rigenera":
            if not c:
                return errore("Non hai ancora un indirizzo: prima crealo.")
            d.execute("update calendario_feed set token=?, creato=? where utente_id=?", (secrets.token_urlsafe(32), adesso, uid))
            registro("calendario: rigenerato l'indirizzo iCal")
        elif azione == "spegni":
            d.execute("delete from calendario_feed where utente_id=?", (uid,))
            registro("calendario: spento l'indirizzo iCal")
        elif azione == "ambito":
            if j.get("ambito") not in ("mie", "tutte"):
                return errore("Scegli che cosa mettere nel calendario esterno: le tue voci o quelle di tutti.")
            if not c:
                return errore("Non hai ancora un indirizzo: prima crealo.")
            d.execute("update calendario_feed set ambito=? where utente_id=?", (j["ambito"], uid))
        else:
            return errore("Comando non riconosciuto: ricarica la pagina.")
        d.commit()
    return jsonify(_feed(uid))


@bp.route("/cal/<token>.ics")
def feed_pubblico(token):
    """Pagina pubblica, per i programmi di calendario: vale solo il gettone lungo e casuale di una persona del team attiva."""
    no = Response("Calendario non trovato.\n", status=404, mimetype="text/plain")
    ip = nucleo.ip_cliente()
    if nucleo.troppi(TENTATIVI_FEED, ip, 30, 600):
        return Response("Troppi tentativi: riprova più tardi.\n", status=429, mimetype="text/plain")
    f = una("select f.utente_id, f.ambito, u.nome from calendario_feed f join utenti u on u.id=f.utente_id "
            "where f.token=? and u.attivo=1 and u.ruolo in ('admin','team')", (token,)) if 30 <= len(token) <= 80 else None
    if not f:
        import time
        TENTATIVI_FEED.setdefault(ip, []).append(time.time())
        return no
    oggi = _adesso().date()
    voci, _ = _raccogli((oggi - timedelta(days=FEED_INDIETRO)).isoformat(), (oggi + timedelta(days=FEED_AVANTI)).isoformat())
    voci = _filtra(voci, None, f["utente_id"] if f["ambito"] == "mie" else None)[:3000]
    return _risposta_ics(_ics(voci, f"{nucleo.imp('nome_sede')} · calendario"))


# ---------------------------------------------------------------- cruscotto

@riquadro
def _riquadri():
    adesso = _adesso()
    oggi = adesso.date()
    voci, _ = _raccogli(oggi.isoformat(), (oggi + timedelta(days=7)).isoformat())
    g0, ora = oggi.isoformat(), adesso.isoformat(timespec="minutes")
    di_oggi = [v for v in voci if v["inizio"][:10] <= g0 <= v["fine"][:10]]
    dopo = [v for v in voci if v["inizio"][:10] > g0]
    prossima = next((v for v in di_oggi if not v["tutto"] and v["inizio"][:10] == g0 and v["inizio"] >= ora), None)
    primo = dopo[0]["inizio"][:10] if dopo else ""
    return [dict(titolo="Oggi in calendario", valore=len(di_oggi), vista="calendario",
                 nota=f"la prossima voce è alle {prossima['inizio'][11:16]}" if prossima else "niente in programma" if not di_oggi else ""),
            dict(titolo="Prossimi 7 giorni", valore=len(dopo), vista="calendario",
                 nota=f"la prima voce è il {int(primo[8:])}/{int(primo[5:7])}" if primo else "niente in programma")]
