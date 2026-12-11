"""Statistiche — tutti i numeri della sede in un posto solo. Solo per il team.

Questo modulo LEGGE soltanto: interroga le tabelle del nucleo e degli altri moduli con SQL e non
ci scrive mai (l'unica scrittura è l'etichetta messa con nucleo.metti_etichetta e i pesi del
punteggio, salvati nelle impostazioni). Ogni pezzo è calcolato dentro una prova a sé: se una tabella
di un altro modulo manca o è cambiata, quel pezzo dice «non disponibile» e il resto della pagina vive.

Regole di onestà: nessun numero stimato; i numeri derivati portano la riga «come si calcola»;
quando non ci sono dati si dice che non ci sono, invece di mostrare una fila di zeri.
I calcoli pesanti restano in memoria 60 secondi per ogni periodo.
"""
import csv
import io
import threading
import time
from datetime import date, datetime, timedelta

from flask import Blueprint, Response, g, jsonify, request

import nucleo
from nucleo import db, errore, imp, metti_imp, ora, registro, righe, riquadro, solo_team, una

bp = Blueprint("statistiche", __name__)

NON_TEAM = "u.ruolo not in ('admin','team')"
MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]
NON_DISPONIBILE = "Questa sezione non è disponibile."
ATTIVO = ("«Attiva» è una persona registrata (non del team) che nel periodo, da collegata, ha fatto almeno un'azione "
          "che lascia traccia nella cronologia: un post, un commento, una lezione completata, un quiz, un voto, "
          "un'adesione, la registrazione. Aprire una pagina e leggere non lascia traccia, quindi non conta.")

# Famiglie degli eventi (per il grafico dell'attività): prefisso del nome → famiglia.
FAMIGLIE = [("formazione", "Formazione", "verde", ("corso_", "lezione_", "quiz_")),
            ("community", "Community", "blu", ("post_", "commento_")),
            ("partecipazione", "Partecipazione e servizi", "oro", ("sondaggio_", "assemblea_", "presenza_", "sportello_", "appuntamento_", "modulo_", "strumento_", "tessera_")),
            ("persone", "Persone e archivio", "mut", ("contatto_", "socio_", "stato_", "etichetta_", "attivita_", "livello_")),
            ("altro", "Altro", "mut2", ())]

# Azioni che una persona fa di suo: sono quelle che contano per il coinvolgimento. (evento, frase, peso di partenza)
AZIONI = [("presenza_registrata", "Presenza a un'assemblea", 8), ("corso_completato", "Corso completato", 10),
          ("post_pubblicato", "Post nella community", 5), ("quiz_superato", "Quiz superato", 4),
          ("sondaggio_votato", "Voto a un sondaggio", 4), ("lezione_completata", "Lezione completata", 3),
          ("commento_pubblicato", "Commento nella community", 3), ("corso_iscritto", "Iscrizione a un corso", 3),
          ("assemblea_adesione", "Risposta all'invito a un'assemblea", 2), ("socio_registrato", "Registrazione sulla piattaforma", 2)]
NOMI_AZIONI = tuple(a[0] for a in AZIONI)
SOGLIA = 60          # punti che valgono 100
FASCE = [("Fermi (0)", 0, 0, "mut2"), ("Basso (1–24)", 1, 24, "oro"), ("Medio (25–49)", 25, 49, "blu"),
         ("Alto (50–74)", 50, 74, "verde"), ("Molto alto (75–100)", 75, 100, "verde")]
LISTE = {"coinvolti": ("I più coinvolti", "Più coinvolti"), "allontanano": ("Si stanno allontanando", "Da riavvicinare"),
         "mai": ("Mai entrati", "Mai entrati")}


class Sbagliato(Exception):
    pass


# ---------------------------------------------------------------- attrezzi

def _uno(sql, par=()):
    r = db().execute(sql, par).fetchone()
    return (r[0] if r else 0) or 0


def _n(v, decimali=0):
    """Numero scritto all'italiana: 1.234 e 12,5."""
    if v is None:
        return "—"
    s = f"{v:,.{decimali}f}" if decimali else f"{int(round(v)):,}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def _data_it(t, anno=True):
    if not t:
        return ""
    a, m, gg = str(t)[:10].split("-")
    return f"{int(gg)} {MESI[int(m) - 1]}" + (f" {a}" if anno else "")


def _perc(parte, tutto, decimali=1):
    return round(parte * 100 / tutto, decimali) if tutto else None


def _delta(v, p):
    """Confronto con il periodo precedente. Se prima c'era zero non esiste una percentuale: si dice «nuovo»."""
    if v is None or p is None:
        return None
    if p == 0:
        return dict(tipo="pari" if v == 0 else "nuovo", diff=v)
    return dict(tipo="su" if v > p else "giu" if v < p else "pari", perc=round((v - p) * 100 / p, 1), diff=round(v - p, 2))


def _primo_giorno():
    primi = []
    for sql in ("select quando from eventi order by id limit 1", "select min(creato) from contatti", "select min(creato) from utenti"):
        try:
            v = _uno(sql)
            if v:
                primi.append(str(v)[:10])
        except Exception:
            pass
    try:
        return date.fromisoformat(min(primi))
    except ValueError:
        return date.today()


def _periodo(a=None):
    a = request.args if a is None else a
    oggi, tipo = date.today(), (a.get("periodo") or "30")
    if tipo in ("7", "30", "90"):
        da, al, nome = oggi - timedelta(days=int(tipo) - 1), oggi, f"ultimi {tipo} giorni"
    elif tipo == "anno":
        da, al, nome = date(oggi.year, 1, 1), oggi, "quest'anno"
    elif tipo == "tutto":
        da, al, nome = min(_primo_giorno(), oggi), oggi, "tutto, dal primo giorno"
    elif tipo == "date":
        try:
            da, al = date.fromisoformat(a.get("da") or ""), date.fromisoformat(a.get("a") or "")
        except ValueError:
            raise Sbagliato("Scrivi le due date del periodo: dal giorno… al giorno…")
        if da > al:
            raise Sbagliato("La data d'inizio viene dopo quella di fine: scambiale.")
        if (al - da).days > 3660:
            raise Sbagliato("Il periodo è troppo lungo: scegli al massimo dieci anni.")
        nome = "date scelte"
    else:
        raise Sbagliato("Periodo non riconosciuto: scegli uno dei periodi proposti.")
    giorni = (al - da).days + 1
    P = dict(tipo=tipo, nome=nome, da=da.isoformat(), a=al.isoformat(), fine=(al + timedelta(days=1)).isoformat(), giorni=giorni,
             passo="giorno" if giorni <= 92 else "settimana" if giorni <= 730 else "mese",
             pda=None, pa=None, etichetta=f"{_data_it(da)} – {_data_it(al)}")
    if tipo != "tutto":      # il periodo precedente: lo stesso numero di giorni, subito prima
        P.update(pda=(da - timedelta(days=giorni)).isoformat(), pa=(da - timedelta(days=1)).isoformat())
        P["etichetta_prima"] = f"{_data_it(P['pda'])} – {_data_it(P['pa'])}"
    return P


def _secchi(P, passo=None):
    """I giorni (o le settimane, o i mesi) del periodo, in ordine: sono le x dei grafici nel tempo."""
    passo, da, al, out = passo or P["passo"], date.fromisoformat(P["da"]), date.fromisoformat(P["a"]), []
    if passo == "giorno":
        d = da
        while d <= al:
            out.append(d.isoformat())
            d += timedelta(days=1)
    elif passo == "settimana":
        d = da - timedelta(days=da.weekday())
        while d <= al:
            out.append(d.isoformat())
            d += timedelta(days=7)
    else:
        d = da.replace(day=1)
        while d <= al:
            out.append(d.isoformat())
            d = (d.replace(day=28) + timedelta(days=4)).replace(day=1)
    return out


def _espr(col, passo):
    if passo == "giorno":
        return f"substr({col},1,10)"
    if passo == "settimana":      # il lunedì della settimana
        return f"date(substr({col},1,10),'weekday 0','-6 days')"
    return f"substr({col},1,7)||'-01'"


def _serie(P, tabella, col, dove="", par=(), conta="count(*)", passo=None):
    """Conteggio per giorno/settimana/mese dentro il periodo, già allineato a _secchi()."""
    passo = passo or P["passo"]
    r = {k: n for k, n in db().execute(f"select {_espr(col, passo)} k, {conta} n from {tabella} where {col}>=? and {col}<? {dove} group by k",
                                       (P["da"], P["fine"], *par))}
    return [r.get(k) or 0 for k in _secchi(P, passo)]


def _conta(tabella, col, da, fine, dove="", par=(), conta="count(*)"):
    return _uno(f"select {conta} from {tabella} where {col}>=? and {col}<? {dove}", (da, fine, *par))


def _due(P, tabella, col, dove="", par=(), conta="count(*)"):
    """Valore del periodo e del periodo precedente (None se il precedente non esiste)."""
    v = _conta(tabella, col, P["da"], P["fine"], dove, par, conta)
    return v, (_conta(tabella, col, P["pda"], P["da"], dove, par, conta) if P["pda"] else None)


def _numero(titolo, valore, prima=None, nota="", come="", **altro):
    return dict(titolo=titolo, valore=valore, precedente=prima, delta=_delta(valore, prima), nota=nota, come=come, **altro)


def _tempo(titolo, P, serie, forma="area", passo=None, **altro):
    """Grafico nel tempo: serie = [(nome, colore, valori)]."""
    return dict(tipo="tempo", titolo=titolo, forma=forma, passo=passo or P["passo"], x=_secchi(P, passo),
                serie=[dict(nome=n, colore=c, valori=v) for n, c, v in serie], ambito="nel periodo", **altro)


def _voci(coppie, quanti=10, vuota="Non indicata", colore="verde"):
    """Da [(nome, n)] alle voci di un grafico a barre: le prime, poi «Altre», e in fondo chi non ha il dato."""
    piene = [(k, n) for k, n in coppie if str(k or "").strip() and n]
    senza = sum(n for k, n in coppie if not str(k or "").strip())
    piene.sort(key=lambda x: (-x[1], str(x[0]).lower()))
    out = [dict(nome=str(k), valore=n, colore=colore) for k, n in piene[:quanti]]
    if len(piene) > quanti:
        out.append(dict(nome=f"Altre {len(piene) - quanti} voci", valore=sum(n for _, n in piene[quanti:]), colore="mut"))
    if senza:
        out.append(dict(nome=vuota, valore=senza, colore="mut2"))
    return out


def _tabella(titolo, colonne, righe_, nota=""):
    """colonne = [(nome, tipo)] con tipo testo|num|perc|data."""
    return dict(titolo=titolo, colonne=[dict(nome=n, tipo=t) for n, t in colonne], righe=righe_, nota=nota)


class _Area:
    """Raccoglie i pezzi di una scheda. Ogni pezzo gira dentro la sua prova: se sbaglia, lascia un segnaposto."""

    def __init__(self):
        self.numeri, self.grafici, self.tabella, self.note, self.provati, self.falliti = [], [], None, [], 0, 0

    def pezzo(self, titolo="", grafico=True):
        def d(f):
            self.provati += 1
            try:
                f()
            except Exception:
                self.falliti += 1
                if grafico and titolo:
                    self.grafici.append(dict(tipo="errore", titolo=titolo, messaggio=NON_DISPONIBILE))
            return f
        return d

    def fine(self, **altro):
        if self.provati and self.falliti == self.provati:
            return dict(errore=True, messaggio=NON_DISPONIBILE)
        return dict(numeri=self.numeri, grafici=self.grafici, tabella=self.tabella, note=self.note, parziale=self.falliti > 0, **altro)


def _vuota(titolo, testo, vista=""):
    return dict(vuota=True, titolo=titolo, testo=testo, vista=vista)


_MEMORIA, _LUCCHETTO = {}, threading.Lock()


def _memo(chiave, f, fresco=False):
    """Tiene il risultato 60 secondi per chiave (il periodo). fresco=True ricalcola subito."""
    k, adesso = (nucleo.DB,) + tuple(chiave), time.time()
    with _LUCCHETTO:
        v = _MEMORIA.get(k)
    if v and not fresco and adesso - v[0] < 60:
        return v[1]
    dati = f()
    if isinstance(dati, dict):
        dati["calcolato"] = ora()
    with _LUCCHETTO:
        if len(_MEMORIA) > 300:
            for vecchia in [x for x, y in _MEMORIA.items() if adesso - y[0] >= 60]:
                _MEMORIA.pop(vecchia, None)
        _MEMORIA[k] = (adesso, dati)
    return dati


def _svuota_memoria():
    with _LUCCHETTO:
        _MEMORIA.clear()


def _fresco():
    return request.args.get("fresco") == "1"


def _etichetta_evento(nome):
    return nucleo.INNESCHI.get(nome, {}).get("etichetta") or nome.replace("_", " ").capitalize()


def _famiglia(nome):
    for chiave, _t, _c, prefissi in FAMIGLIE:
        if nome.startswith(prefissi) and prefissi:
            return chiave
    return "altro"


# ---------------------------------------------------------------- panoramica

def _mossi():
    """Profili che hanno compiuto almeno un fatto, da sempre (in memoria un minuto: serve a più pezzi)."""
    return _memo(("mossi",), lambda: {"ids": [r[0] for r in db().execute("select distinct utente_id from eventi where utente_id is not null")]})["ids"]


def _attivi(da, fine):
    return _uno(f"select count(distinct e.utente_id) from eventi e join utenti u on u.id=e.utente_id where e.quando>=? and e.quando<? and {NON_TEAM}", (da, fine))


def _cifre(P):
    """Le dieci cifre in testa alla pagina. Ognuna è calcolata a sé: se la sua tabella manca, lo dice."""
    da, fine, pda = P["da"], P["fine"], P["pda"]

    def archivio():
        base = _uno("select count(*) from contatti where creato<?", (da,))
        nuovi, tot = _serie(P, "contatti", "creato"), []
        for x in nuovi:
            base += x
            tot.append(base)
        return dict(valore=_uno("select count(*) from contatti where creato<?", (fine,)),
                    precedente=_uno("select count(*) from contatti where creato<?", (da,)) if pda else None, spark=tot,
                    come="Contatti oggi in archivio creati entro la fine del periodo. Quelli eliminati non si contano più.")

    def iscritti():
        v = _uno("select count(*) from contatti where stato='iscritto'")
        pass_ = _conta("eventi", "quando", da, fine, "and nome='stato_cambiato' and json_extract(dati,'$.stato')='iscritto'")
        return dict(valore=v, precedente=None, fotografia=True,
                    nota=f"{_n(pass_)} {'passaggio' if pass_ == 1 else 'passaggi'} a «iscritto» nel periodo",
                    come="Contatti che oggi hanno lo stato «iscritto». Lo stato di ieri non viene conservato, quindi qui non c'è confronto.")

    def nuovi():
        v, p = _due(P, "contatti", "creato")
        return dict(valore=v, precedente=p, spark=_serie(P, "contatti", "creato"), come="Contatti creati nel periodo (a mano, importati o registrati da soli).")

    def registrati():
        dove = "ruolo not in ('admin','team') and attivo=1"
        liv = righe("select coalesce(l.nome, 'Senza livello') k, count(*) n from utenti u left join livelli l on l.id=u.livello_id "
                    f"where {NON_TEAM} and u.attivo=1 and u.creato<? group by k order by n desc", (fine,))
        base = _uno(f"select count(*) from utenti where {dove} and creato<?", (da,))
        tot = []
        for x in _serie(P, "utenti", "creato", "and " + dove):
            base += x
            tot.append(base)
        return dict(valore=_uno(f"select count(*) from utenti where {dove} and creato<?", (fine,)),
                    precedente=_uno(f"select count(*) from utenti where {dove} and creato<?", (da,)) if pda else None, spark=tot,
                    nota=" · ".join(f"{x['k']} {_n(x['n'])}" for x in liv[:4]), livelli=liv,
                    come="Profili non del team, non sospesi, creati entro la fine del periodo.")

    def attivi():
        sp = {k: n for k, n in db().execute(
            f"select {_espr('e.quando', P['passo'])} k, count(distinct e.utente_id) n from eventi e join utenti u on u.id=e.utente_id "
            f"where e.quando>=? and e.quando<? and {NON_TEAM} group by k", (da, fine))}
        return dict(valore=_attivi(da, fine), precedente=_attivi(pda, da) if pda else None, spark=[sp.get(k, 0) for k in _secchi(P)], come=ATTIVO)

    def lezioni():
        v, p = _due(P, "corsi_progressi", "completata")
        return dict(valore=v, precedente=p, spark=_serie(P, "corsi_progressi", "completata"), come="Lezioni segnate come completate nel periodo.")

    def scritti():
        a, pa_ = _due(P, "community_post", "creato")
        b, pb = _due(P, "community_commenti", "creato")
        s1, s2 = _serie(P, "community_post", "creato"), _serie(P, "community_commenti", "creato")
        return dict(valore=a + b, precedente=pa_ + pb if pda else None, spark=[x + y for x, y in zip(s1, s2)],
                    nota=f"{_n(a)} post · {_n(b)} commenti", come="Post e commenti scritti nella community nel periodo (quelli cancellati non si contano).")

    def voti():
        v, p = _due(P, "sondaggi_votanti", "quando")
        return dict(valore=v, precedente=p, spark=_serie(P, "sondaggi_votanti", "quando"), come="Persone che hanno votato un sondaggio nel periodo: un voto per persona e per sondaggio.")

    def presenze():
        v, p = _due(P, "assemblee_presenze", "quando")
        return dict(valore=v, precedente=p, spark=_serie(P, "assemblee_presenze", "quando"), come="Presenze registrate nel periodo (QR, codice o a mano) in assemblee, riunioni e incontri.")

    def contenuti():
        v, p = _due(P, "regia_contenuti", "data_uscita", "and stato='pubblicato'")
        return dict(valore=v, precedente=p, spark=_serie(P, "regia_contenuti", "data_uscita", "and stato='pubblicato'"),
                    come="Contenuti della Regia nello stato «pubblicato» con data di uscita nel periodo.")

    elenco = [("archivio", "Persone in archivio", archivio, "contatti"), ("iscritti", "Iscritti al sindacato", iscritti, "contatti"),
              ("nuovi", "Nuovi contatti", nuovi, "contatti"), ("registrati", "Registrati sulla piattaforma", registrati, ""),
              ("attivi", "Persone attive", attivi, ""), ("lezioni", "Lezioni completate", lezioni, "corsi"),
              ("scritti", "Post e commenti", scritti, "community"), ("voti", "Voti ai sondaggi", voti, "sondaggi"),
              ("presenze", "Presenze alle assemblee", presenze, "assemblee"), ("contenuti", "Contenuti pubblicati", contenuti, "regia")]
    out = []
    for chiave, titolo, f, vista in elenco:
        try:
            x = f()
            x["delta"] = _delta(x["valore"], x.get("precedente"))
        except Exception:
            x = dict(valore=None, errore=True, nota="non disponibile")
        out.append(dict(chiave=chiave, titolo=titolo, vista=vista, **x))
    return out


def _attivita(P):
    """Eventi della cronologia per giorno (o settimana, o mese), impilati per famiglia."""
    x = _secchi(P)
    pos, serie, per_nome = {k: i for i, k in enumerate(x)}, {f[0]: [0] * len(x) for f in FAMIGLIE}, {}
    for k, nome, n in db().execute(f"select {_espr('quando', P['passo'])} k, nome, count(*) n from eventi where quando>=? and quando<? group by k, nome",
                                   (P["da"], P["fine"])):
        if k in pos:
            serie[_famiglia(nome)][pos[k]] += n
            per_nome[nome] = per_nome.get(nome, 0) + n
    prima = dict(db().execute("select nome, count(*) from eventi where quando>=? and quando<? group by nome", (P["pda"], P["da"])).fetchall()) if P["pda"] else {}
    nomi_fam = {f[0]: f[1] for f in FAMIGLIE}
    tab = [[_etichetta_evento(n), nomi_fam[_famiglia(n)], per_nome.get(n, 0), prima.get(n, 0) if P["pda"] else None]
           for n in sorted(set(per_nome) | set(prima), key=lambda n: -per_nome.get(n, 0))]
    totali = [sum(serie[f[0]][i] for f in FAMIGLIE) for i in range(len(x))]
    picco = max(range(len(x)), key=lambda i: totali[i]) if totali and max(totali) else None
    return dict(grafico=dict(tipo="tempo", titolo="Attività nel tempo", forma="barre", pila=True, passo=P["passo"], x=x, ambito="nel periodo",
                             serie=[dict(nome=f[1], colore=f[2], valori=serie[f[0]]) for f in FAMIGLIE if any(serie[f[0]])],
                             come="Ogni fatto registrato nella cronologia (iscrizioni, lezioni, post, voti, presenze, nuovi contatti…) conta uno. "
                                  "Comprende anche le azioni del team.",
                             vuoto="Nel periodo scelto la cronologia non ha registrato nessun fatto."),
                totale=sum(totali), totale_prima=sum(prima.values()) if P["pda"] else None,
                picco=dict(giorno=x[picco], n=totali[picco]) if picco is not None else None,
                tabella=_tabella("Fatti registrati, per tipo", [("Fatto", "testo"), ("Famiglia", "testo"), ("Nel periodo", "num"), ("Periodo precedente", "num")], tab))


def _panoramica(P):
    out = dict(periodo=P, cifre=_cifre(P), definizione_attivo=ATTIVO)
    try:
        out["attivita"] = _attivita(P)
        out["attivita"]["delta"] = _delta(out["attivita"]["totale"], out["attivita"]["totale_prima"])
    except Exception:
        out["attivita"] = dict(errore=True, messaggio=NON_DISPONIBILE)
    try:   # database appena creato: niente persone e niente fatti
        out["deserto"] = not _uno("select count(*) from contatti") and not _uno("select count(*) from eventi") \
            and _uno("select count(*) from utenti") <= 1
    except Exception:
        out["deserto"] = False
    return out


# ---------------------------------------------------------------- le schede

def _persone(P):
    if not _uno("select count(*) from contatti"):
        return _vuota("Non ci sono ancora persone in archivio", "Aggiungi i contatti a mano o importa un file dalla sezione Contatti: qui vedrai come cresce l'archivio.", "contatti")
    A, da, fine = _Area(), P["da"], P["fine"]
    tot = _uno("select count(*) from contatti")
    stati = dict(db().execute("select stato, count(*) from contatti group by stato").fetchall())
    isc, inte, ex = stati.get("iscritto", 0), stati.get("interessato", 0), stati.get("ex", 0)

    @A.pezzo()
    def _():
        nuovi, pn = _due(P, "contatti", "creato")
        A.numeri.extend([
            _numero("Persone in archivio", _uno("select count(*) from contatti where creato<?", (fine,)),
                    _uno("select count(*) from contatti where creato<?", (da,)) if P["pda"] else None),
            _numero("Nuove nel periodo", nuovi, pn),
            _numero("Iscritte al sindacato", isc, nota="fotografia di oggi", fotografia=True),
            _numero("Quota di iscritti", _perc(isc, tot), nota=f"{_n(isc)} su {_n(tot)}", unita="%", fotografia=True,
                    come="Contatti con stato «iscritto» diviso tutti i contatti in archivio, oggi.")])

    @A.pezzo("Crescita dell'archivio")
    def _():
        base, tot_ = _uno("select count(*) from contatti where creato<?", (da,)), []
        for x in _serie(P, "contatti", "creato"):
            base += x
            tot_.append(base)
        A.grafici.append(_tempo("Crescita dell'archivio", P, [("Persone in archivio", "verde", tot_)], forma="area", largo=True, cumulato=True,
                                come="Per ogni data, quanti dei contatti oggi in archivio erano già stati creati."))

    @A.pezzo("Dal contatto all'iscritto")
    def _():
        A.grafici.append(dict(tipo="imbuto", titolo="Dal contatto all'iscritto", ambito="fotografia di oggi",
                              passi=[dict(nome="In archivio", valore=tot), dict(nome="Interessati o iscritti", valore=inte + isc),
                                     dict(nome="Iscritti", valore=isc)],
                              come="Si guardano gli stati di oggi: chi è iscritto è contato anche nei passi prima. "
                                   + (f"I {_n(ex)} ex iscritti restano solo nel primo passo." if ex else "Non ci sono ex iscritti.")))

    def per_campo(campo, titolo, vuota, colore):
        @A.pezzo(titolo)
        def _():
            r = db().execute(f"select coalesce(trim({campo}),'') k, count(*) n from contatti group by k").fetchall()
            A.grafici.append(dict(tipo="barre", titolo=titolo, ambito="fotografia di oggi", voci=_voci(r, 10, vuota, colore),
                                  vuoto="Nessun contatto ha questo dato compilato."))
    per_campo("uo", "Per unità operativa", "Unità non indicata", "verde")
    per_campo("profilo", "Per profilo professionale", "Profilo non indicato", "blu")
    per_campo("fonte", "Per fonte (da dove arrivano)", "Fonte non indicata", "oro")

    @A.pezzo("Per etichetta")
    def _():
        r = db().execute("select e.nome, count(*) n from contatti_etichette ce join etichette e on e.id=ce.etichetta_id group by e.id").fetchall()
        A.grafici.append(dict(tipo="barre", titolo="Per etichetta", ambito="fotografia di oggi", voci=_voci(r, 12, "", "verde"),
                              come="Una persona può avere più etichette: la somma può superare il totale.",
                              vuoto="Nessun contatto ha un'etichetta. Le etichette si mettono dalla scheda del contatto o con le automazioni."))

    @A.pezzo("Registrati per livello")
    def _():
        r = db().execute("select coalesce(l.nome, 'Senza livello') k, count(*) n from utenti u left join livelli l on l.id=u.livello_id "
                         f"where {NON_TEAM} and u.attivo=1 group by k").fetchall()
        A.grafici.append(dict(tipo="ciambella", titolo="Registrati per livello", ambito="fotografia di oggi", centro="registrati",
                              voci=[dict(nome=k, valore=n) for k, n in sorted(r, key=lambda x: -x[1])],
                              vuoto="Nessuno si è ancora registrato. Manda il link d'invito dalla pagina del profilo."))

    @A.pezzo()
    def _():
        r = righe("select coalesce(trim(c.uo),'') uo, count(*) n, sum(c.stato='interessato') i, sum(c.stato='iscritto') s, "
                  "sum(c.creato>=? and c.creato<?) nuovi, count(u.contatto_id) reg from contatti c "
                  "left join (select distinct contatto_id from utenti where attivo=1 and contatto_id is not null) u on u.contatto_id=c.id "
                  "group by 1 order by n desc, 1", (da, fine))
        A.tabella = _tabella("Persone per unità operativa",
                             [("Unità operativa", "testo"), ("Persone", "num"), ("Interessate", "num"), ("Iscritte", "num"), ("% iscritte", "perc"),
                              ("Nuove nel periodo", "num"), ("Registrate sulla piattaforma", "num")],
                             [[x["uo"] or "Non indicata", x["n"], x["i"], x["s"], _perc(x["s"], x["n"]), x["nuovi"], x["reg"]] for x in r])
    return A.fine()


def _formazione(P):
    if not _uno("select count(*) from corsi"):
        return _vuota("Non c'è ancora nessun corso", "Crea il primo corso dalla sezione Corsi: qui vedrai iscrizioni, completamenti e dove le persone si fermano.", "corsi")
    A, da, fine = _Area(), P["da"], P["fine"]

    @A.pezzo()
    def _():
        A.numeri.append(_numero("Iscrizioni ai corsi", *_due(P, "corsi_iscrizioni", "quando")))
        A.numeri.append(_numero("Lezioni completate", *_due(P, "corsi_progressi", "completata")))
        A.numeri.append(_numero("Corsi completati", *_due(P, "corsi_iscrizioni", "completato")))
        cert = "and codice is not null and corso_id in (select id from corsi where certificato=1)"
        A.numeri.append(_numero("Certificati rilasciati", *_due(P, "corsi_iscrizioni", "completato", cert),
                                come="Corsi completati nel periodo, fra quelli che prevedono il certificato."))

    @A.pezzo("Iscrizioni e completamenti")
    def _():
        A.grafici.append(_tempo("Iscrizioni e completamenti", P, [("Iscrizioni", "verde", _serie(P, "corsi_iscrizioni", "quando")),
                                                                  ("Corsi completati", "oro", _serie(P, "corsi_iscrizioni", "completato"))],
                                forma="barre", pila=True, largo=True, vuoto="Nel periodo nessuno si è iscritto a un corso né ne ha completato uno."))

    corsi = righe("select c.id, c.titolo, c.stato, count(i.id) isc, coalesce(sum(i.completato is not null),0) comp from corsi c "
                  "left join corsi_iscrizioni i on i.corso_id=c.id group by c.id order by isc desc, c.id")

    @A.pezzo("Completamento per corso")
    def _():
        A.grafici.append(dict(tipo="barre", titolo="Completamento per corso", ambito="da sempre", unita="%", massimo=100,
                              voci=[dict(nome=c["titolo"], valore=_perc(c["comp"], c["isc"]), colore="verde",
                                         dettaglio=f"{_n(c['comp'])} su {_n(c['isc'])} iscritti") for c in corsi if c["isc"]][:12],
                              come="Persone che hanno completato il corso diviso persone iscritte, da quando il corso esiste.",
                              vuoto="Nessuno è ancora iscritto a un corso."))

    for c in [c for c in corsi if c["isc"]][:3]:
        @A.pezzo("Dove ci si ferma")
        def _(c=c):
            lez = righe("select l.titolo, (select count(*) from corsi_progressi p where p.lezione_id=l.id and p.completata is not null) n "
                        "from corsi_lezioni l join corsi_moduli m on m.id=l.modulo_id where l.corso_id=? order by m.ordine, m.id, l.ordine, l.id", (c["id"],))
            if not lez:
                return
            A.grafici.append(dict(tipo="colonne", titolo=f"Dove ci si ferma · {c['titolo']}", ambito="da sempre", largo=len(lez) > 8,
                                  voci=[dict(nome="Iscritti", breve="Iscr.", valore=c["isc"], colore="mut")]
                                  + [dict(nome=f"Lezione {i + 1}: {l['titolo']}", breve=str(i + 1), valore=l["n"], colore="verde") for i, l in enumerate(lez)],
                                  come="La prima colonna sono gli iscritti; poi, lezione per lezione nell'ordine del corso, quante persone l'hanno completata."))

    @A.pezzo("Media dei quiz")
    def _():
        r = righe("select q.titolo, c.titolo corso, count(*) n, avg(t.punteggio) m, sum(t.superato) s from corsi_tentativi t "
                  "join corsi_quiz q on q.id=t.quiz_id join corsi c on c.id=q.corso_id where t.quando>=? and t.quando<? "
                  "group by q.id order by n desc, q.id limit 12", (da, fine))
        A.grafici.append(dict(tipo="barre", titolo="Media dei quiz", ambito="nel periodo", unita="%", massimo=100,
                              voci=[dict(nome=f"{x['titolo']} · {x['corso']}", valore=round(x["m"], 1), colore="blu",
                                         dettaglio=f"{_n(x['n'])} tentativi, {_n(x['s'])} superati") for x in r],
                              come="Media dei punteggi (da 0 a 100) di tutti i tentativi fatti nel periodo, anche quelli ripetuti.",
                              vuoto="Nel periodo nessuno ha fatto un quiz."))

    @A.pezzo()
    def _():
        lez = dict(db().execute("select corso_id, count(*) from corsi_lezioni group by corso_id").fetchall())
        quiz = dict(db().execute("select q.corso_id, avg(t.punteggio) from corsi_tentativi t join corsi_quiz q on q.id=t.quiz_id group by q.corso_id").fetchall())
        cert = dict(db().execute("select i.corso_id, count(*) from corsi_iscrizioni i join corsi c on c.id=i.corso_id "
                                 "where i.completato is not null and i.codice is not null and c.certificato=1 group by i.corso_id").fetchall())
        stati = {"bozza": "Bozza", "pubblicato": "Pubblicato", "archiviato": "Archiviato"}
        A.tabella = _tabella("Corsi, da quando esistono",
                             [("Corso", "testo"), ("Stato", "testo"), ("Lezioni", "num"), ("Iscritti", "num"), ("Completati", "num"),
                              ("% completamento", "perc"), ("Media quiz", "perc"), ("Certificati", "num")],
                             [[c["titolo"], stati.get(c["stato"], c["stato"]), lez.get(c["id"], 0), c["isc"], c["comp"], _perc(c["comp"], c["isc"]),
                               round(quiz[c["id"]], 1) if quiz.get(c["id"]) is not None else None, cert.get(c["id"], 0)] for c in corsi])
    return A.fine()


def _community(P):
    if not _uno("select count(*) from community_spazi") and not _uno("select count(*) from community_post"):
        return _vuota("La community non è ancora aperta", "Crea gli spazi dalla sezione Community: qui vedrai chi scrive, dove e quanto.", "community")
    A, da, fine = _Area(), P["da"], P["fine"]
    scritti = ("(select utente_id, creato, spazio_id from community_post union all "
               "select k.utente_id, k.creato, p.spazio_id from community_commenti k join community_post p on p.id=k.post_id)")

    @A.pezzo()
    def _():
        A.numeri.append(_numero("Post", *_due(P, "community_post", "creato")))
        A.numeri.append(_numero("Commenti", *_due(P, "community_commenti", "creato")))
        A.numeri.append(_numero("Reazioni", *_due(P, "community_reazioni", "creato")))
        A.numeri.append(_numero("Persone che hanno scritto", *_due(P, scritti, "creato", conta="count(distinct utente_id)"),
                                come="Persone diverse (team compreso) che nel periodo hanno scritto almeno un post o un commento."))

    @A.pezzo("Post, commenti e reazioni")
    def _():
        A.grafici.append(_tempo("Post, commenti e reazioni", P, [("Post", "verde", _serie(P, "community_post", "creato")),
                                                                 ("Commenti", "blu", _serie(P, "community_commenti", "creato")),
                                                                 ("Reazioni", "oro", _serie(P, "community_reazioni", "creato"))],
                                forma="barre", pila=True, largo=True, vuoto="Nel periodo nessuno ha scritto o reagito nella community."))

    @A.pezzo("Spazi più attivi")
    def _():
        r = db().execute(f"select s.nome, count(*) n from {scritti} x join community_spazi s on s.id=x.spazio_id where x.creato>=? and x.creato<? group by s.id",
                         (da, fine)).fetchall()
        A.grafici.append(dict(tipo="barre", titolo="Spazi più attivi", ambito="nel periodo", voci=_voci(r, 10, "", "verde"),
                              come="Post più commenti scritti in ogni spazio.", vuoto="Nel periodo nessuno spazio ha ricevuto post o commenti."))

    @A.pezzo("Persone più attive")
    def _():
        r = db().execute(f"select coalesce(u.nome,'Profilo eliminato') k, count(*) n from {scritti} x left join utenti u on u.id=x.utente_id "
                         "where x.creato>=? and x.creato<? group by x.utente_id order by n desc limit 10", (da, fine)).fetchall()
        A.grafici.append(dict(tipo="barre", titolo="Persone più attive", ambito="nel periodo", voci=[dict(nome=k, valore=n, colore="blu") for k, n in r],
                              come="Post più commenti scritti da ogni persona. Si mostrano solo i nomi.", vuoto="Nel periodo nessuno ha scritto."))

    @A.pezzo()
    def _():
        r = righe("select s.nome, "
                  "(select count(*) from community_post p where p.spazio_id=s.id and p.creato>=:da and p.creato<:fine) post, "
                  "(select count(*) from community_commenti k join community_post p on p.id=k.post_id where p.spazio_id=s.id and k.creato>=:da and k.creato<:fine) commenti, "
                  "(select count(*) from community_reazioni r join community_post p on p.id=r.post_id where p.spazio_id=s.id and r.creato>=:da and r.creato<:fine) reazioni, "
                  f"(select count(distinct utente_id) from {scritti} x where x.spazio_id=s.id and x.creato>=:da and x.creato<:fine) persone "
                  "from community_spazi s order by post+commenti desc, s.ordine, s.id", dict(da=da, fine=fine))
        A.tabella = _tabella("Spazi della community, nel periodo",
                             [("Spazio", "testo"), ("Post", "num"), ("Commenti", "num"), ("Reazioni", "num"), ("Persone diverse", "num")],
                             [[x["nome"], x["post"], x["commenti"], x["reazioni"], x["persone"]] for x in r])
    return A.fine()


def _sondaggi(P):
    if not _uno("select count(*) from sondaggi where stato<>'bozza'"):
        return _vuota("Non è ancora stato aperto nessun sondaggio", "Crea e apri un sondaggio dalla sezione Sondaggi: qui vedrai quante persone partecipano.", "sondaggi")
    A = _Area()
    soci = _uno("select count(*) from utenti where ruolo='socio' and attivo=1")
    son = righe("select s.id, s.titolo, s.stato, s.aperto_il, s.chiuso_il, (select count(*) from sondaggi_votanti v where v.sondaggio_id=s.id) voti "
                "from sondaggi s where s.stato<>'bozza' order by coalesce(s.aperto_il, s.creato) desc, s.id desc")
    come = ("Persone che hanno votato diviso persone registrate oggi (non del team, non sospese). "
            "Per i sondaggi vecchi i registrati di allora potevano essere meno: la quota vera era più alta.")

    @A.pezzo()
    def _():
        A.numeri.append(_numero("Voti raccolti", *_due(P, "sondaggi_votanti", "quando")))
        A.numeri.append(_numero("Sondaggi aperti ora", sum(1 for s in son if s["stato"] == "aperto"), fotografia=True, nota="fotografia di oggi"))
        ultimo = son[0]
        A.numeri.append(_numero("Partecipazione all'ultimo", _perc(ultimo["voti"], soci), unita="%", fotografia=True,
                                nota=f"«{ultimo['titolo']}»: {_n(ultimo['voti'])} su {_n(soci)}", come=come))
        A.numeri.append(_numero("Persone che possono votare", soci, fotografia=True, nota="registrate oggi"))

    @A.pezzo("Partecipazione per sondaggio")
    def _():
        A.grafici.append(dict(tipo="barre", titolo="Partecipazione per sondaggio", ambito="gli ultimi 12", unita="%", massimo=100, largo=True,
                              voci=[dict(nome=s["titolo"], valore=_perc(s["voti"], soci), colore="verde",
                                         dettaglio=f"{_n(s['voti'])} votanti su {_n(soci)} registrati") for s in son[:12]] if soci else [],
                              come=come, vuoto="Non c'è ancora nessuna persona registrata che possa votare."))

    @A.pezzo("Voti nel tempo")
    def _():
        A.grafici.append(_tempo("Voti nel tempo", P, [("Voti", "verde", _serie(P, "sondaggi_votanti", "quando"))], forma="barre", largo=True,
                                vuoto="Nel periodo nessuno ha votato."))

    @A.pezzo()
    def _():
        stati = {"aperto": "Aperto", "chiuso": "Chiuso"}
        A.tabella = _tabella("Sondaggi aperti o chiusi",
                             [("Sondaggio", "testo"), ("Stato", "testo"), ("Aperto il", "data"), ("Chiuso il", "data"), ("Votanti", "num"),
                              ("Registrati oggi", "num"), ("Partecipazione", "perc")],
                             [[s["titolo"], stati.get(s["stato"], s["stato"]), (s["aperto_il"] or "")[:10], (s["chiuso_il"] or "")[:10], s["voti"], soci,
                               _perc(s["voti"], soci)] for s in son], nota=come)
    return A.fine()


def _tetto_ore():
    try:
        v = float(str(imp("assemblee_tetto_ore")).replace(",", "."))
        return v if v > 0 else 12.0
    except ValueError:
        try:
            from moduli import assemblee
            return float(assemblee.TETTO_PREDEFINITO)
        except Exception:
            return 12.0


def _assemblee(P):
    valide = "stato in ('pubblicata','conclusa')"
    if not _uno(f"select count(*) from assemblee_eventi where {valide}"):
        return _vuota("Non c'è ancora nessuna assemblea pubblicata", "Crea e pubblica un evento dalla sezione Assemblee: qui vedrai presenze e ore usate.", "assemblee")
    A, da, fine = _Area(), P["da"], P["fine"]
    ev = righe("select e.id, e.data, e.titolo, e.tipo, e.ore, "
               "(select count(*) from assemblee_adesioni a where a.evento_id=e.id and a.risposta='si') si, "
               "(select count(*) from assemblee_presenze p where p.evento_id=e.id) presenze "
               f"from assemblee_eventi e where e.{valide} and e.data>=? and e.data<? order by e.data, e.id", (da, fine))

    @A.pezzo()
    def _():
        A.numeri.append(_numero("Eventi nel periodo", *_due(P, "assemblee_eventi", "data", "and " + valide), nota="pubblicati o conclusi"))
        A.numeri.append(_numero("Presenze registrate", *_due(P, "assemblee_presenze", "quando")))
        A.numeri.append(_numero("Persone diverse presenti", *_due(P, "assemblee_presenze", "quando", conta="count(distinct contatto_id)")))
        fatti = [e for e in ev if e["data"] <= date.today().isoformat()]
        A.numeri.append(_numero("Presenze medie per evento", round(sum(e["presenze"] for e in fatti) / len(fatti), 1) if fatti else None, decimali=1,
                                nota=f"su {_n(len(fatti))} eventi già svolti" if fatti else "nessun evento già svolto nel periodo",
                                come="Somma delle presenze diviso il numero di eventi del periodo con data fino a oggi."))

    @A.pezzo("Presenze per evento")
    def _():
        tipi = {"assemblea": "assemblea", "riunione": "riunione", "formazione": "incontro formativo"}
        A.grafici.append(dict(tipo="barre", titolo="Presenze per evento", ambito="eventi con data nel periodo", largo=True,
                              voci=[dict(nome=f"{_data_it(e['data'], False)} · {e['titolo']}", valore=e["presenze"], colore="verde",
                                         dettaglio=f"{tipi.get(e['tipo'], e['tipo'])} · risposte «sì» all'invito: {_n(e['si'])}") for e in ev[-14:]],
                              zero=True, vuoto="Nessun evento pubblicato ha la data dentro questo periodo."))

    @A.pezzo("Ore di assemblea usate rispetto al tetto")
    def _():
        anno, tetto = P["a"][:4], _tetto_ore()
        ore = [r[0] for r in db().execute("select coalesce(sum(e.ore),0) from assemblee_presenze p join assemblee_eventi e on e.id=p.evento_id "
                                          f"where e.tipo='assemblea' and e.{valide} and substr(e.data,1,4)=? group by p.contatto_id", (anno,))]
        fasce = [("Fino a un quarto", "verde", lambda q: q < .25), ("Da un quarto a metà", "verde", lambda q: .25 <= q < .5),
                 ("Da metà all'80%", "blu", lambda q: .5 <= q < .8), ("Vicino al tetto", "oro", lambda q: .8 <= q < 1 - 1e-9),
                 ("Al tetto", "oro", lambda q: abs(q - 1) <= 1e-9), ("Oltre il tetto", "rosso", lambda q: q > 1 + 1e-9)]
        A.grafici.append(dict(tipo="colonne", titolo=f"Ore di assemblea usate nel {anno} rispetto al tetto", ambito=f"anno {anno}", largo=True,
                              voci=[dict(nome=n, valore=sum(1 for o in ore if f(o / tetto)), colore=c) for n, c, f in fasce], unita="persone",
                              come=f"Tetto impostato dal team: {_n(tetto, 1 if tetto % 1 else 0)} ore a persona nell'anno. Contano le ore delle assemblee "
                                   f"(non riunioni né incontri formativi) in cui la persona risulta presente. Persone con almeno una presenza: {_n(len(ore))}.",
                              vuoto=f"Nel {anno} nessuno risulta presente a un'assemblea."))

    @A.pezzo()
    def _():
        tipi = {"assemblea": "Assemblea", "riunione": "Riunione", "formazione": "Incontro formativo"}
        A.tabella = _tabella("Eventi con data nel periodo",
                             [("Data", "data"), ("Evento", "testo"), ("Tipo", "testo"), ("Ore riconosciute", "num"), ("Hanno detto sì", "num"), ("Presenti", "num")],
                             [[e["data"], e["titolo"], tipi.get(e["tipo"], e["tipo"]), e["ore"], e["si"], e["presenze"]] for e in reversed(ev)])
    return A.fine()


def _tavolo(P):
    if not _uno("select count(*) from tavolo_trattative"):
        return _vuota("Non c'è ancora nessuna trattativa", "Apri una trattativa dalla sezione Tavolo: qui vedrai a che punto sono le richieste e gli impegni presi.", "tavolo")
    A, oggi = _Area(), date.today().isoformat()
    stati_p = [("da_porre", "Da porre", "mut"), ("posto", "Posti", "blu"), ("discussione", "In discussione", "oro"),
               ("ottenuto", "Ottenuti", "verde"), ("parziale", "Ottenuti in parte", "verde3"), ("respinto", "Respinti", "rosso")]
    punti = dict(db().execute("select stato, count(*) from tavolo_punti group by stato").fetchall())
    imp_ = dict(db().execute("select case when stato='aperto' and scadenza is not null and scadenza<>'' and scadenza<? then 'scaduto' else stato end k, count(*) "
                             "from tavolo_impegni group by k", (oggi,)).fetchall())

    @A.pezzo()
    def _():
        tot, chiusi = sum(punti.values()), sum(punti.get(k, 0) for k in ("ottenuto", "parziale", "respinto"))
        A.numeri.append(_numero("Trattative aperte", _uno("select count(*) from tavolo_trattative where stato='aperta'"), fotografia=True, nota="fotografia di oggi"))
        A.numeri.append(_numero("Punti sul tavolo", tot, fotografia=True, nota=f"{_n(tot - chiusi)} ancora aperti"))
        A.numeri.append(_numero("Punti ottenuti", _perc(punti.get("ottenuto", 0) + punti.get("parziale", 0), chiusi), unita="%", fotografia=True,
                                nota=f"{_n(punti.get('ottenuto', 0) + punti.get('parziale', 0))} su {_n(chiusi)} punti chiusi",
                                come="Punti ottenuti, anche in parte, diviso i punti già chiusi (ottenuti, ottenuti in parte, respinti)."))
        A.numeri.append(_numero("Impegni scaduti", imp_.get("scaduto", 0), fotografia=True, tono="attenzione" if imp_.get("scaduto") else "",
                                nota="aperti con la scadenza passata"))

    @A.pezzo("Punti per stato")
    def _():
        A.grafici.append(dict(tipo="barre", titolo="Punti per stato", ambito="fotografia di oggi", zero=True,
                              voci=[dict(nome=n, valore=punti.get(k, 0), colore=c) for k, n, c in stati_p] if punti else [],
                              vuoto="Le trattative non hanno ancora punti."))

    @A.pezzo("Impegni presi al tavolo")
    def _():
        A.grafici.append(dict(tipo="ciambella", titolo="Impegni presi al tavolo", ambito="fotografia di oggi", centro="impegni",
                              voci=[dict(nome="Mantenuti", valore=imp_.get("mantenuto", 0), colore="verde"),
                                    dict(nome="Non mantenuti", valore=imp_.get("non_mantenuto", 0), colore="rosso"),
                                    dict(nome="Aperti e scaduti", valore=imp_.get("scaduto", 0), colore="oro"),
                                    dict(nome="Aperti, nei tempi", valore=imp_.get("aperto", 0), colore="blu")],
                              come="«Scaduto» è un impegno ancora aperto con la scadenza prima di oggi. Gli impegni senza scadenza restano «nei tempi».",
                              vuoto="Non è ancora stato registrato nessun impegno."))

    @A.pezzo()
    def _():
        r = righe("select t.titolo, t.controparte, t.stato, "
                  "(select count(*) from tavolo_punti p where p.trattativa_id=t.id) punti, "
                  "(select count(*) from tavolo_punti p where p.trattativa_id=t.id and p.stato in ('ottenuto','parziale')) ott, "
                  "(select count(*) from tavolo_punti p where p.trattativa_id=t.id and p.stato='respinto') resp, "
                  "(select count(*) from tavolo_punti p where p.trattativa_id=t.id and p.stato in ('da_porre','posto','discussione')) aperti, "
                  "(select count(*) from tavolo_incontri i where i.trattativa_id=t.id) incontri, "
                  "(select count(*) from tavolo_impegni i where i.trattativa_id=t.id and i.stato='mantenuto') mant, "
                  "(select count(*) from tavolo_impegni i where i.trattativa_id=t.id and i.stato='non_mantenuto') nonm, "
                  "(select count(*) from tavolo_impegni i where i.trattativa_id=t.id and i.stato='aperto' and i.scadenza is not null and i.scadenza<>'' and i.scadenza<?) scad "
                  "from tavolo_trattative t order by t.stato='aperta' desc, t.aggiornata desc", (oggi,))
        A.tabella = _tabella("Trattative",
                             [("Trattativa", "testo"), ("Controparte", "testo"), ("Stato", "testo"), ("Incontri", "num"), ("Punti", "num"), ("Aperti", "num"),
                              ("Ottenuti", "num"), ("Respinti", "num"), ("Impegni mantenuti", "num"), ("Non mantenuti", "num"), ("Scaduti", "num")],
                             [[x["titolo"], x["controparte"], x["stato"].capitalize(), x["incontri"], x["punti"], x["aperti"], x["ott"], x["resp"],
                               x["mant"], x["nonm"], x["scad"]] for x in r], nota="«Ottenuti» comprende i punti ottenuti in parte.")
    return A.fine()


def _documenti(P):
    if not _uno("select count(*) from documenti"):
        return _vuota("L'archivio dei documenti è vuoto", "Carica il primo documento dalla sezione Documenti: qui vedrai com'è fatto l'archivio e quanto cresce.", "documenti")
    A, da, fine = _Area(), P["da"], P["fine"]

    @A.pezzo()
    def _():
        tot = _uno("select count(*) from documenti")
        A.numeri.append(_numero("Documenti in archivio", _uno("select count(*) from documenti where creato<?", (fine,)),
                                _uno("select count(*) from documenti where creato<?", (da,)) if P["pda"] else None))
        A.numeri.append(_numero("File caricati nel periodo", *_due(P, "documenti_versioni", "caricato"), nota="nuovi documenti e nuove versioni"))
        A.numeri.append(_numero("Pagine in archivio", _uno("select coalesce(sum(pagine),0) from documenti_versioni where corrente=1"), fotografia=True,
                                nota="nelle versioni correnti"))
        vis = _uno("select count(*) from documenti where visibile_soci=1")
        A.numeri.append(_numero("Visibili ai soci", vis, fotografia=True, nota=f"su {_n(tot)} documenti"))

    @A.pezzo("Archivio per categoria")
    def _():
        r = db().execute("select coalesce(trim(categoria),'') k, count(*) n from documenti group by k").fetchall()
        A.grafici.append(dict(tipo="barre", titolo="Archivio per categoria", ambito="fotografia di oggi", voci=_voci(r, 10, "Senza categoria", "verde")))

    @A.pezzo("File caricati nel tempo")
    def _():
        A.grafici.append(_tempo("File caricati nel tempo", P, [("File caricati", "verde", _serie(P, "documenti_versioni", "caricato"))], forma="barre",
                                vuoto="Nel periodo non è stato caricato nessun file."))

    @A.pezzo()
    def _():
        r = righe("select d.categoria, count(distinct d.id) n, count(distinct case when d.visibile_soci=1 then d.id end) vis, "
                  "coalesce(sum(case when v.corrente=1 then v.pagine end),0) pagine, "
                  "coalesce(sum(v.caricato>=? and v.caricato<?),0) nuovi from documenti d left join documenti_versioni v on v.documento_id=d.id "
                  "group by d.categoria order by n desc, 1", (da, fine))
        A.tabella = _tabella("Documenti per categoria",
                             [("Categoria", "testo"), ("Documenti", "num"), ("Visibili ai soci", "num"), ("Pagine", "num"), ("File caricati nel periodo", "num")],
                             [[x["categoria"] or "Senza categoria", x["n"], x["vis"], x["pagine"], x["nuovi"]] for x in r])
    return A.fine()


def _contenuti(P):
    if not _uno("select count(*) from regia_contenuti"):
        return _vuota("La regia dei contenuti è vuota", "Aggiungi il primo contenuto dalla sezione Regia: qui vedrai quanto si pubblica, dove e con che risultati.", "regia")
    A, da, fine = _Area(), P["da"], P["fine"]
    pub = "and stato='pubblicato'"
    try:
        from moduli import regia
        nomi_tipo, metriche = dict(regia.TIPI), list(regia.METRICHE)
    except Exception:
        nomi_tipo, metriche = {}, [("visualizzazioni", "Visualizzazioni"), ("mi_piace", "Mi piace"), ("commenti", "Commenti"), ("clic", "Clic"), ("iscritti", "Iscritti portati")]
    metriche = [(k, n) for k, n in metriche if k.isidentifier()]

    @A.pezzo()
    def _():
        n, pn = _due(P, "regia_contenuti", "data_uscita", pub)
        A.numeri.append(_numero("Pubblicati nel periodo", n, pn))
        A.numeri.append(_numero("In preparazione", _uno("select count(*) from regia_contenuti where stato<>'pubblicato'"), fotografia=True, nota="fotografia di oggi"))
        for k, nome in metriche:
            v, pv = _due(P, "regia_contenuti", "data_uscita", pub, conta=f"coalesce(sum({k}),0)")
            con = _conta("regia_contenuti", "data_uscita", da, fine, f"{pub} and {k} is not null")
            A.numeri.append(_numero(nome, v if con else None, pv if con else None, nota=f"scritti a mano su {_n(con)} di {_n(n)} contenuti" if n else "nessun contenuto pubblicato",
                                    come="Somma dei risultati che il team ha scritto a mano nella Regia per i contenuti usciti nel periodo. Dove il dato non è stato scritto, non viene stimato."))

    passo = P["passo"] if P["passo"] == "mese" else "settimana"

    @A.pezzo("Contenuti pubblicati per settimana")
    def _():
        A.grafici.append(_tempo("Contenuti pubblicati per " + ("mese" if passo == "mese" else "settimana"), P,
                                [("Pubblicati", "verde", _serie(P, "regia_contenuti", "data_uscita", pub, passo=passo))], forma="barre", passo=passo, largo=True,
                                vuoto="Nel periodo non è uscito nessun contenuto."))

    @A.pezzo("Per tipo")
    def _():
        r = db().execute(f"select tipo, count(*) from regia_contenuti where data_uscita>=? and data_uscita<? {pub} group by tipo", (da, fine)).fetchall()
        A.grafici.append(dict(tipo="barre", titolo="Per tipo", ambito="nel periodo", voci=_voci([(nomi_tipo.get(k, k), n) for k, n in r], 10, "Tipo non indicato", "verde"),
                              vuoto="Nel periodo non è uscito nessun contenuto."))

    @A.pezzo("Per canale")
    def _():
        r = db().execute("select j.value, count(*) from regia_contenuti c, json_each(c.canali) j where c.data_uscita>=? and c.data_uscita<? and c.stato='pubblicato' "
                         "group by j.value", (da, fine)).fetchall()
        A.grafici.append(dict(tipo="barre", titolo="Per canale", ambito="nel periodo", voci=_voci(r, 10, "", "blu"),
                              come="Un contenuto uscito su più canali conta una volta per ogni canale.",
                              vuoto="I contenuti usciti nel periodo non hanno un canale indicato."))

    @A.pezzo()
    def _():
        somme = ", ".join(f"sum({k}) {k}" for k, _ in metriche)
        r = righe(f"select tipo, count(*) n, {somme} from regia_contenuti where data_uscita>=? and data_uscita<? {pub} group by tipo order by n desc", (da, fine))
        A.tabella = _tabella("Contenuti usciti nel periodo, per tipo", [("Tipo", "testo"), ("Pubblicati", "num")] + [(n, "num") for _, n in metriche],
                             [[nomi_tipo.get(x["tipo"], x["tipo"]), x["n"]] + [x[k] for k, _ in metriche] for x in r],
                             nota="I risultati sono quelli scritti a mano nella Regia: una casella vuota vuol dire «non ancora scritto», non zero.")
    return A.fine()


def _automazioni(P):
    if not _uno("select count(*) from automazioni"):
        return _vuota("Non c'è ancora nessuna automazione", "Accendi una ricetta dalla sezione Automazioni: qui vedrai quante volte lavora e com'è andata l'ultima volta.", "automazioni")
    A = _Area()
    aut = righe("select id, nome, innesco, attiva, eseguite, ultimo_esito from automazioni order by eseguite desc, id")
    for a in aut:
        quando, _s, esito = (a["ultimo_esito"] or "").partition(" · ")
        a["quando"], a["esito"] = (quando if esito else ""), (esito or quando)
        a["male"] = "errore" in a["esito"] or "non più disponibile" in a["esito"]

    @A.pezzo()
    def _():
        A.numeri.append(_numero("Automazioni accese", sum(1 for a in aut if a["attiva"]), fotografia=True, nota=f"su {_n(len(aut))} create"))
        A.numeri.append(_numero("Esecuzioni automatiche", sum(a["eseguite"] for a in aut), fotografia=True, nota="da quando esistono",
                                come="Il nucleo conta le esecuzioni ma non ne conserva la data: per questo il numero è «da sempre» e non segue il periodo."))
        A.numeri.append(_numero("Ultimo esito con un errore", sum(1 for a in aut if a["male"]), fotografia=True,
                                tono="attenzione" if any(a["male"] for a in aut) else "", nota="automazioni da controllare"))

    @A.pezzo(grafico=False)
    def _():
        A.numeri.append(_numero("Prove fatte a mano", *_due(P, "automazioni_log", "quando", "and modo='a mano'")))

    @A.pezzo("Esecuzioni per automazione")
    def _():
        A.grafici.append(dict(tipo="barre", titolo="Esecuzioni per automazione", ambito="da sempre", largo=True, zero=True,
                              voci=[dict(nome=a["nome"], valore=a["eseguite"], colore="verde" if a["attiva"] else "mut",
                                         dettaglio="accesa" if a["attiva"] else "spenta") for a in aut[:14]] if any(a["eseguite"] for a in aut) else [],
                              vuoto="Nessuna automazione è ancora scattata."))

    @A.pezzo()
    def _():
        A.tabella = _tabella("Automazioni e ultimo esito",
                             [("Automazione", "testo"), ("Quando scatta", "testo"), ("Accesa", "testo"), ("Esecuzioni", "num"), ("Ultima volta", "data"), ("Ultimo esito", "testo")],
                             [[a["nome"], _etichetta_evento(a["innesco"]), "sì" if a["attiva"] else "no", a["eseguite"], a["quando"][:10], a["esito"][:160]] for a in aut])
    return A.fine()


def _piattaforma(P):
    A, da, fine = _Area(), P["da"], P["fine"]
    reg = _uno(f"select count(*) from utenti u where {NON_TEAM} and u.attivo=1")
    if not reg:
        return _vuota("Nessuno si è ancora registrato", "Manda il link d'invito (lo trovi in Profilo e impostazioni): qui vedrai quante persone entrano e quante fanno qualcosa.", "profilo")
    eventi_soci = f"eventi e join utenti u on u.id=e.utente_id where e.quando>=? and e.quando<? and {NON_TEAM}"
    att = _attivi(da, fine)
    att_oggi = _uno(f"select count(distinct e.utente_id) from {eventi_soci} and u.attivo=1", (da, fine))    # senza i profili oggi sospesi

    @A.pezzo()
    def _():
        A.numeri.append(_numero("Persone attive", att, _attivi(P["pda"], da) if P["pda"] else None, come=ATTIVO))
        A.numeri.append(_numero("Quota di attive", _perc(att_oggi, reg), unita="%", nota=f"{_n(att_oggi)} su {_n(reg)} registrate oggi", fotografia=True,
                                come="Fra le persone registrate oggi (non del team, non sospese), quante sono state attive nel periodo."))
        pg = _uno(f"select count(*) from (select distinct substr(e.quando,1,10), e.utente_id from {eventi_soci})", (da, fine))
        A.numeri.append(_numero("Attive in un giorno, in media", round(pg / P["giorni"], 1), decimali=1, nota=f"su {_n(P['giorni'])} giorni",
                                come="Per ogni giorno si contano le persone attive; si sommano i giorni e si divide per i giorni del periodo, anche quelli senza nessuno."))
        A.numeri.append(_numero("Nuove registrazioni", *_due(P, "utenti", "creato", "and ruolo not in ('admin','team')")))

    @A.pezzo("Persone attive nel tempo")
    def _():
        sp = dict(db().execute(f"select {_espr('e.quando', P['passo'])} k, count(distinct e.utente_id) n from {eventi_soci} group by k", (da, fine)).fetchall())
        nomi = {"giorno": "giorno", "settimana": "settimana", "mese": "mese"}
        A.grafici.append(_tempo(f"Persone attive per {nomi[P['passo']]}", P, [("Persone attive", "verde", [sp.get(k, 0) for k in _secchi(P)])], forma="barre", largo=True,
                                come=ATTIVO + " Ogni colonna conta le persone diverse di quel " + nomi[P["passo"]] + ": le colonne non si possono sommare.",
                                vuoto="Nel periodo nessuna persona registrata ha fatto un'azione."))

    @A.pezzo("Registrati: chi fa qualcosa")
    def _():
        mossi = set(_mossi())
        mai = sum(1 for r in db().execute(f"select u.id from utenti u where {NON_TEAM} and u.attivo=1") if r[0] not in mossi)
        ora_ = att_oggi
        A.grafici.append(dict(tipo="ciambella", titolo="Registrati: chi fa qualcosa", ambito="registrati di oggi", centro="registrati",
                              voci=[dict(nome="Attivi nel periodo", valore=ora_, colore="verde"),
                                    dict(nome="Attivi solo in altri momenti", valore=max(reg - ora_ - mai, 0), colore="blu"),
                                    dict(nome="Mai un'azione", valore=mai, colore="mut2")],
                              come="Ogni persona registrata sta in una sola fetta. «Mai un'azione»: nella cronologia non c'è nessun fatto compiuto da lei."))

    @A.pezzo("Cosa fanno le persone")
    def _():
        r = db().execute(f"select e.nome, count(*) n from {eventi_soci} group by e.nome order by n desc limit 8", (da, fine)).fetchall()
        A.grafici.append(dict(tipo="barre", titolo="Cosa fanno le persone", ambito="nel periodo", voci=[dict(nome=_etichetta_evento(k), valore=n, colore="blu") for k, n in r],
                              come="Le azioni più frequenti compiute dalle persone registrate (non dal team).", vuoto="Nel periodo nessuna azione."))

    @A.pezzo("Nuove registrazioni")
    def _():
        A.grafici.append(_tempo("Nuove registrazioni", P, [("Registrazioni", "oro", _serie(P, "utenti", "creato", "and ruolo not in ('admin','team')"))], forma="barre",
                                largo=True, vuoto="Nel periodo nessuno si è registrato."))

    @A.pezzo()
    def _():
        mossi, nel = set(_mossi()), {r[0] for r in db().execute("select distinct utente_id from eventi where quando>=? and quando<? and utente_id is not null", (da, fine))}
        per = {}
        for uid, livello in db().execute(f"select u.id, coalesce(l.nome,'Senza livello') from utenti u left join livelli l on l.id=u.livello_id where {NON_TEAM} and u.attivo=1"):
            x = per.setdefault(livello, dict(livello=livello, reg=0, att=0, mai=0))
            x["reg"] += 1
            x["att"] += uid in nel
            x["mai"] += uid not in mossi
        r = sorted(per.values(), key=lambda x: -x["reg"])
        team = _uno("select count(distinct e.utente_id) from eventi e join utenti u on u.id=e.utente_id where e.quando>=? and e.quando<? and u.ruolo in ('admin','team')", (da, fine))
        A.tabella = _tabella("Registrati per livello", [("Livello", "testo"), ("Registrati", "num"), ("Attivi nel periodo", "num"), ("% attivi", "perc"), ("Mai un'azione", "num")],
                             [[x["livello"], x["reg"], x["att"], _perc(x["att"], x["reg"]), x["mai"]] for x in r],
                             nota=f"Persone del team che nel periodo hanno fatto almeno un'azione: {_n(team)} (non contate qui sopra).")
    return A.fine(definizione=ATTIVO)


AREE = {"persone": ("Persone", _persone), "formazione": ("Formazione", _formazione), "community": ("Community", _community),
        "sondaggi": ("Sondaggi", _sondaggi), "assemblee": ("Assemblee", _assemblee), "tavolo": ("Tavolo", _tavolo),
        "documenti": ("Documenti", _documenti), "contenuti": ("Contenuti", _contenuti), "automazioni": ("Automazioni", _automazioni),
        "piattaforma": ("Piattaforma", _piattaforma)}


def _area(nome, P, fresco=False):
    def calcola():
        try:
            out = AREE[nome][1](P)
        except Exception:
            out = dict(errore=True, messaggio=NON_DISPONIBILE)
        out["periodo"] = P
        return out
    return _memo(("area", nome, P["da"], P["a"], P["tipo"]), calcola, fresco)


# ---------------------------------------------------------------- coinvolgimento

def _pesi():
    pesi = {}
    for nome, _f, base in AZIONI:
        try:
            v = imp("stat_peso_" + nome)
            pesi[nome] = min(max(int(v), 0), 50) if str(v).strip() != "" else base
        except ValueError:
            pesi[nome] = base
    try:
        soglia = min(max(int(imp("stat_peso_soglia") or SOGLIA), 10), 1000)
    except ValueError:
        soglia = SOGLIA
    return pesi, soglia


def _punteggio(punti, soglia):
    return min(100, int(punti * 100 / soglia + 0.5))


def _coinvolgimento():
    """Punteggio 0–100 per ogni persona in archivio, dalle azioni degli ultimi 90 giorni. Restituisce tutto, liste complete comprese."""
    pesi, soglia = _pesi()
    adesso = datetime.now()
    d90, d30 = (adesso - timedelta(days=90)).isoformat(timespec="seconds"), (adesso - timedelta(days=30)).isoformat(timespec="seconds")
    segni = ",".join("?" * len(NOMI_AZIONI))
    punti, recenti, vecchie, ultima = {}, set(), set(), {}
    for cid, nome, n, n30, ult in db().execute(
            f"select contatto_id, nome, count(*), sum(quando>=?), max(quando) from eventi where quando>=? and contatto_id is not null and nome in ({segni}) "
            "group by contatto_id, nome", (d30, d90, *NOMI_AZIONI)):
        punti[cid] = punti.get(cid, 0) + pesi[nome] * n
        if n30:
            recenti.add(cid)
        if n - (n30 or 0) > 0:
            vecchie.add(cid)
        ultima[cid] = max(ultima.get(cid, ""), ult)
    mossi = {r[0] for r in db().execute(f"select distinct contatto_id from eventi where contatto_id is not null and nome in ({segni})", NOMI_AZIONI)}
    registrati = {r[0] for r in db().execute("select contatto_id from utenti where contatto_id is not null and attivo=1")}
    persone = []
    for c in db().execute("select id, nome, cognome, uo, stato from contatti order by cognome collate nocase, nome collate nocase, id"):
        persone.append(dict(id=c["id"], nome=f"{c['cognome']} {c['nome']}".strip() or f"Contatto {c['id']}", uo=c["uo"] or "", stato=c["stato"],
                            punti=punti.get(c["id"], 0), punteggio=_punteggio(punti.get(c["id"], 0), soglia), ultima=ultima.get(c["id"], "")[:10],
                            registrato=c["id"] in registrati))
    coinvolti = sorted([p for p in persone if p["punteggio"] >= 50], key=lambda p: (-p["punteggio"], -p["punti"], p["nome"].lower()))
    allontanano = sorted([p for p in persone if p["id"] in vecchie and p["id"] not in recenti], key=lambda p: (p["ultima"], p["nome"].lower()), reverse=True)
    mai = [p for p in persone if p["id"] not in mossi]
    return dict(pesi=pesi, soglia=soglia, persone=len(persone), con_punti=sum(1 for p in persone if p["punti"] > 0),
                fasce=[dict(nome=n, valore=sum(1 for p in persone if a <= p["punteggio"] <= b), colore=c) for n, a, b, c in FASCE],
                liste=dict(coinvolti=coinvolti, allontanano=allontanano, mai=mai), dal=d90[:10], dal30=d30[:10])


def _coinvolgimento_memo(fresco=False):
    return _memo(("coinvolgimento", date.today().isoformat()), _coinvolgimento, fresco)


DESCRIZIONI = {"coinvolti": "Punteggio da 50 in su: sono le persone su cui contare.",
               "allontanano": "Hanno fatto qualcosa fra 30 e 90 giorni fa e più niente negli ultimi 30.",
               "mai": "In archivio o registrate, ma senza nessuna azione loro nella cronologia, da sempre."}


# ---------------------------------------------------------------- rotte

def _con_periodo(f):
    try:
        return f(_periodo())
    except Sbagliato as e:
        return errore(str(e))


@bp.route("/api/statistiche/panoramica")
@solo_team
def api_panoramica():
    return _con_periodo(lambda P: jsonify(_memo(("panoramica", P["da"], P["a"], P["tipo"]), lambda: _panoramica(P), _fresco())))


@bp.route("/api/statistiche/area/<nome>")
@solo_team
def api_area(nome):
    if nome not in AREE:
        return errore("Questa scheda non esiste.", 404)
    return _con_periodo(lambda P: jsonify(_area(nome, P, _fresco())))


@bp.route("/api/statistiche/coinvolgimento")
@solo_team
def api_coinvolgimento():
    try:
        c = _coinvolgimento_memo(_fresco())
    except Exception:
        return jsonify(errore_sezione=True, messaggio=NON_DISPONIBILE)
    return jsonify(pesi=[dict(evento=n, etichetta=f, peso=c["pesi"][n], base=b) for n, f, b in AZIONI], soglia=c["soglia"], soglia_base=SOGLIA,
                   persone=c["persone"], con_punti=c["con_punti"], dal=c["dal"], dal30=c["dal30"], calcolato=c.get("calcolato"),
                   modificabile=g.utente["ruolo"] == "admin",
                   distribuzione=dict(tipo="colonne", titolo="Come si distribuiscono le persone", ambito="ultimi 90 giorni", voci=c["fasce"], unita="persone", largo=True,
                                      vuoto="Non ci sono persone in archivio." if not c["persone"] else ""),
                   liste=[dict(chiave=k, titolo=LISTE[k][0], etichetta=LISTE[k][1], descrizione=DESCRIZIONI[k], totale=len(c["liste"][k]),
                               righe=[{x: p[x] for x in ("nome", "uo", "punteggio", "ultima", "registrato")} for p in c["liste"][k][:50]]) for k in LISTE])


@bp.route("/api/statistiche/pesi", methods=["POST"])
@solo_team
def api_pesi():
    if g.utente["ruolo"] != "admin":
        return errore("I pesi del punteggio li cambia solo un amministratore.", 403)
    j = request.get_json(silent=True) or {}
    if j.get("ripristina"):
        nuovi, soglia = {n: b for n, _f, b in AZIONI}, SOGLIA
    else:
        nuovi, pesi = {}, j.get("pesi") or {}
        for nome, frase, _b in AZIONI:
            if nome in pesi:
                try:
                    v = int(pesi[nome])
                except (TypeError, ValueError):
                    return errore(f"Il peso di «{frase}» deve essere un numero intero da 0 a 50.")
                if not 0 <= v <= 50:
                    return errore(f"Il peso di «{frase}» deve stare fra 0 e 50.")
                nuovi[nome] = v
        soglia = None
        if "soglia" in j:
            try:
                soglia = int(j["soglia"])
            except (TypeError, ValueError):
                return errore("I punti che valgono 100 devono essere un numero intero da 10 a 1000.")
            if not 10 <= soglia <= 1000:
                return errore("I punti che valgono 100 devono stare fra 10 e 1000.")
    for nome, v in nuovi.items():
        metti_imp("stat_peso_" + nome, str(v))
    if soglia is not None:
        metti_imp("stat_peso_soglia", str(soglia))
    registro("statistiche: cambiati i pesi del coinvolgimento", ", ".join(f"{k}={v}" for k, v in nuovi.items()) + (f", soglia={soglia}" if soglia else ""))
    _svuota_memoria()
    return jsonify(ok=True)


@bp.route("/api/statistiche/etichetta", methods=["POST"])
@solo_team
def api_etichetta():
    """Trasforma una lista del coinvolgimento in un'etichetta sui contatti, così automazioni e campagne possono usarla."""
    j = request.get_json(silent=True) or {}
    lista = j.get("lista")
    if lista not in LISTE:
        return errore("Scegli una delle tre liste.")
    try:
        persone = _coinvolgimento()["liste"][lista]       # sempre ricalcolata adesso, mai presa dal browser
    except Exception:
        return errore(NON_DISPONIBILE, 503)
    if not persone:
        return errore("In questo momento la lista è vuota: non c'è nessuno a cui mettere l'etichetta.")
    nome = LISTE[lista][1]
    aggiunte = sum(1 for p in persone if nucleo.metti_etichetta(p["id"], nome))
    registro("statistiche: etichetta da una lista", f"«{nome}» su {len(persone)} persone ({aggiunte} nuove)")
    return jsonify(ok=True, etichetta=nome, persone=len(persone), aggiunte=aggiunte, gia=len(persone) - aggiunte)


# ---------------------------------------------------------------- CSV

def _cella(v):
    """Una cella sicura per Excel: i testi che cominciano con = + - @ (o tab e a capo) non devono diventare formule."""
    if v is None:
        return ""
    if isinstance(v, bool):
        return "sì" if v else "no"
    if isinstance(v, float):
        return (f"{v:.2f}".rstrip("0").rstrip(".")).replace(".", ",")
    if isinstance(v, int):
        return str(v)
    s = str(v).replace("\r", " ").replace("\n", " ")
    return "'" + s if s[:1] in ("=", "+", "-", "@", "\t") else s


def _csv(nome_file, colonne, righe_):
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";", lineterminator="\r\n")
    w.writerow([_cella(c) for c in colonne])
    for r in righe_:
        w.writerow([_cella(x) for x in r])
    return Response("﻿" + buf.getvalue(), mimetype="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{nome_file}"'})


@bp.route("/api/statistiche/csv/<nome>")
@solo_team
def api_csv(nome):
    if nome in LISTE:
        try:
            c = _coinvolgimento_memo(_fresco())
        except Exception:
            return errore(NON_DISPONIBILE, 503)
        registro("statistiche: scaricata una lista", LISTE[nome][0])
        return _csv(f"statistiche-{nome}-{date.today().isoformat()}.csv", ["Persona", "Unità operativa", "Stato", "Punteggio (0-100)", "Punti", "Ultima azione", "Registrata"],
                    [[p["nome"], p["uo"], nucleo.STATI_CONTATTO.get(p["stato"], p["stato"]), p["punteggio"], p["punti"], p["ultima"], p["registrato"]] for p in c["liste"][nome]])
    try:
        P = _periodo()
    except Sbagliato as e:
        return errore(str(e))
    coda = f"{P['da']}_{P['a']}.csv"
    if nome == "panoramica":
        pan = _memo(("panoramica", P["da"], P["a"], P["tipo"]), lambda: _panoramica(P), _fresco())
        return _csv("statistiche-panoramica-" + coda, ["Cifra", f"Valore ({P['etichetta']})", "Periodo precedente", "Variazione %", "Nota", "Come si calcola"],
                    [[x["titolo"], x["valore"], x.get("precedente"), (x.get("delta") or {}).get("perc") if (x.get("delta") or {}).get("tipo") != "nuovo" else "nuovo",
                      x.get("nota", ""), x.get("come", "")] for x in pan["cifre"]])
    if nome == "attivita":
        pan = _memo(("panoramica", P["da"], P["a"], P["tipo"]), lambda: _panoramica(P), _fresco())
        t = pan["attivita"].get("tabella")
    elif nome in AREE:
        t = _area(nome, P, _fresco()).get("tabella")
    else:
        return errore("Questa tabella non esiste.", 404)
    if not t:
        return errore("Per questo periodo la tabella non ha dati da scaricare.", 404)
    return _csv(f"statistiche-{nome}-{coda}", [c["nome"] for c in t["colonne"]], t["righe"])


# ---------------------------------------------------------------- rapporto PDF

def _frase_delta(d):
    if not d:
        return ""
    if d["tipo"] == "nuovo":
        return "nuovo: prima era zero"
    if d["tipo"] == "pari":
        return "come il periodo prima"
    return ("+" if d["perc"] > 0 else "−") + _n(abs(d["perc"]), 1) + "% sul periodo prima"


def _testo_rapporto(P, cifre, att):
    """Frasi costruite solo con i numeri: nessun giudizio."""
    c, f = {x["chiave"]: x for x in cifre}, []
    v = lambda k: c[k]["valore"] if c.get(k) and c[k].get("valore") is not None else None

    def prima(k):
        p = c[k].get("precedente")
        return f" (nel periodo precedente: {_n(p)})" if p is not None else ""
    if v("nuovi") is not None and v("archivio") is not None:
        f.append(f"Nel periodo sono entrati in archivio {_n(v('nuovi'))} nuovi contatti{prima('nuovi')}; a fine periodo le persone in archivio sono {_n(v('archivio'))}.")
    if v("iscritti") is not None and v("archivio"):
        tot = _uno("select count(*) from contatti")
        f.append(f"Oggi gli iscritti al sindacato sono {_n(v('iscritti'))}" + (f", il {_n(_perc(v('iscritti'), tot), 1)}% dei {_n(tot)} contatti di oggi." if tot else "."))
    if v("registrati") is not None and v("attivi") is not None:
        f.append(f"A fine periodo i profili registrati sulla piattaforma (non del team, non sospesi) sono {_n(v('registrati'))}. Nel periodo {_n(v('attivi'))} persone registrate hanno fatto almeno un'azione{prima('attivi')}.")
    pezzi = [(k, t) for k, t in (("lezioni", "lezioni completate"), ("scritti", "post e commenti"), ("voti", "voti ai sondaggi"),
                                 ("presenze", "presenze alle assemblee"), ("contenuti", "contenuti pubblicati")) if v(k) is not None]
    if pezzi:
        f.append("Nel periodo: " + ", ".join(f"{_n(v(k))} {t}" for k, t in pezzi) + ".")
    if att and not att.get("errore") and att.get("picco"):
        passo = {"giorno": "Il giorno", "settimana": "La settimana", "mese": "Il mese"}[P["passo"]]
        quando = _data_it(att["picco"]["giorno"]) if P["passo"] != "settimana" else "del " + _data_it(att["picco"]["giorno"])
        f.append(f"La cronologia ha registrato {_n(att['totale'])} fatti in tutto. {passo} con più attività è stato {quando}, con {_n(att['picco']['n'])} fatti.")
    mancano = [x["titolo"].lower() for x in cifre if x.get("valore") is None]
    if mancano:
        f.append("Dati non disponibili in questo momento: " + ", ".join(mancano) + ".")
    return f


def _pdf(P):
    from reportlab.graphics import renderPDF
    from reportlab.graphics.shapes import Drawing, Line, PolyLine, Polygon, Rect, String
    from reportlab.lib.colors import Color, HexColor, white
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.utils import simpleSplit
    from reportlab.pdfbase.pdfmetrics import stringWidth
    from reportlab.pdfgen import canvas

    pan = _memo(("panoramica", P["da"], P["a"], P["tipo"]), lambda: _panoramica(P))
    cifre, att = pan["cifre"], pan.get("attivita") or {}
    import re
    esa = lambda k, base: HexColor(imp(k).strip() if re.fullmatch(r"#[0-9a-fA-F]{6}", imp(k).strip() or "") else base)
    VERDE, ORO, BLU, ROSSO = esa("colore_principale", "#0f6b4a"), esa("colore_accento", "#e0a526"), HexColor("#2563a8"), HexColor("#c2412d")
    INK, MUT, BORDO, CHIARO = HexColor("#101815"), HexColor("#5f6b65"), HexColor("#e1e6e2"), HexColor("#f4f6f4")
    COL = {"verde": VERDE, "blu": BLU, "oro": ORO, "mut": MUT, "mut2": HexColor("#c3cbc6"), "rosso": ROSSO}
    L, H = A4
    M = 36
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setTitle(f"Rapporto statistico – {imp('nome_sede')}")
    c.setAuthor(imp("nome_app"))

    # testata
    c.setFillColor(VERDE)
    c.rect(0, H - 96, L, 96, stroke=0, fill=1)
    c.setFillColor(ORO)
    c.rect(0, H - 100, L, 4, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 21)
    c.drawString(M, H - 46, imp("nome_sede")[:48])
    c.setFont("Helvetica", 11)
    c.drawString(M, H - 66, "Rapporto statistico")
    c.setFont("Helvetica-Bold", 11)
    c.drawRightString(L - M, H - 46, P["etichetta"])
    c.setFont("Helvetica", 9)
    c.drawRightString(L - M, H - 62, f"{P['nome']} · {_n(P['giorni'])} giorni")
    if P["pda"]:
        c.drawRightString(L - M, H - 76, f"confronto con {P['etichetta_prima']}")

    # cifre: 5 per riga
    y, larg, alt, sp = H - 124, (L - 2 * M - 4 * 8) / 5, 58, 8
    for i, x in enumerate(cifre):
        cx, cy = M + (i % 5) * (larg + sp), y - (i // 5) * (alt + sp) - alt
        c.setFillColor(CHIARO)
        c.roundRect(cx, cy, larg, alt, 6, stroke=0, fill=1)
        c.setFillColor(MUT)
        c.setFont("Helvetica", 7.2)
        c.drawString(cx + 7, cy + alt - 13, x["titolo"])
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 18)
        c.drawString(cx + 7, cy + alt - 35, _n(x["valore"]) if x.get("valore") is not None else "n.d.")
        d = x.get("delta")
        c.setFont("Helvetica", 6.6)
        if x.get("valore") is None:
            c.setFillColor(MUT)
            c.drawString(cx + 7, cy + 8, "non disponibile")
        elif x.get("fotografia"):
            c.setFillColor(MUT)
            c.drawString(cx + 7, cy + 8, "fotografia di oggi")
        elif d:
            c.setFillColor(VERDE if d["tipo"] in ("su", "nuovo") else ROSSO if d["tipo"] == "giu" else MUT)
            c.drawString(cx + 7, cy + 8, _frase_delta(d))
        else:
            c.setFillColor(MUT)
            c.drawString(cx + 7, cy + 8, "senza confronto")
    y -= 2 * (alt + sp) + 10

    # quattro grafici piccoli, disegnati con reportlab.graphics
    gl, ga = (L - 2 * M - 14) / 2, 150

    def cornice(titolo, sotto=""):
        d = Drawing(gl, ga)
        d.add(Rect(0, 0, gl, ga, rx=6, ry=6, fillColor=white, strokeColor=BORDO, strokeWidth=.7))
        d.add(String(9, ga - 15, titolo, fontName="Helvetica-Bold", fontSize=8.5, fillColor=INK))
        if sotto:
            d.add(String(gl - 9, ga - 15, sotto, fontName="Helvetica", fontSize=6.8, fillColor=MUT, textAnchor="end"))
        return d

    def vuoto(d, testo="Nessun dato nel periodo"):
        d.add(String(gl / 2, ga / 2 - 8, testo, fontName="Helvetica", fontSize=8, fillColor=MUT, textAnchor="middle"))
        return d

    def assi(d, x, massimo, sopra=0):
        x0, y0, w, h = 30, 20, gl - 42, ga - 52 - sopra
        for q in (0, .5, 1):
            d.add(Line(x0, y0 + h * q, x0 + w, y0 + h * q, strokeColor=BORDO, strokeWidth=.5))
            d.add(String(x0 - 4, y0 + h * q - 2.4, _n(massimo * q), fontName="Helvetica", fontSize=6.3, fillColor=MUT, textAnchor="end"))
        if x:
            d.add(String(x0, 8, _data_it(x[0], False), fontName="Helvetica", fontSize=6.3, fillColor=MUT))
            d.add(String(x0 + w, 8, _data_it(x[-1], False), fontName="Helvetica", fontSize=6.3, fillColor=MUT, textAnchor="end"))
        return x0, y0, w, h

    def tetto(v):
        """Un massimo «tondo» per l'asse."""
        if v <= 4:
            return 4
        p = 10 ** (len(str(int(v))) - 1)
        for m in (1, 2, 2.5, 4, 5, 8, 10):
            if v <= m * p:
                return int(m * p)
        return int(v)

    def g_pila(titolo, x, serie, sotto=""):
        d = cornice(titolo, sotto)
        tot = [sum(s["valori"][i] for s in serie) for i in range(len(x))]
        if not serie or not max(tot or [0]):
            return vuoto(d)
        mass = tetto(max(tot))
        lx, ly = 9, ga - 29          # legenda: va a capo se non ci sta
        if len(serie) > 1:
            for s in serie:
                larg_ = 9 + stringWidth(s["nome"], "Helvetica", 6.3) + 8
                if lx + larg_ > gl - 6:
                    lx, ly = 9, ly - 9
                d.add(Rect(lx, ly, 5, 5, fillColor=COL.get(s["colore"], MUT), strokeColor=None))
                d.add(String(lx + 7, ly + .4, s["nome"], fontName="Helvetica", fontSize=6.3, fillColor=MUT))
                lx += larg_
        x0, y0, w, h = assi(d, x, mass, (ga - 29 - ly) + 8 if len(serie) > 1 else 0)
        passo = w / len(x)
        for i in range(len(x)):
            base = 0
            for s in serie:
                v = s["valori"][i]
                if v:
                    d.add(Rect(x0 + i * passo + passo * .12, y0 + h * base / mass, max(passo * .76, .6), h * v / mass, fillColor=COL.get(s["colore"], MUT), strokeColor=None))
                    base += v
        return d

    def g_linea(titolo, x, valori, sotto=""):
        d = cornice(titolo, sotto)
        if not valori or not max(valori):
            return vuoto(d)
        mass = tetto(max(valori))
        x0, y0, w, h = assi(d, x, mass)
        px = lambda i: x0 + (w * i / (len(valori) - 1) if len(valori) > 1 else w / 2)
        punti = [(px(i), y0 + h * v / mass) for i, v in enumerate(valori)]
        d.add(Polygon([x0 if len(valori) > 1 else px(0), y0] + [k for p in punti for k in p] + [punti[-1][0], y0], fillColor=Color(VERDE.red, VERDE.green, VERDE.blue, .13), strokeColor=None))
        d.add(PolyLine([k for p in punti for k in p], strokeColor=VERDE, strokeWidth=1.6))
        d.add(Rect(punti[-1][0] - 2.2, punti[-1][1] - 2.2, 4.4, 4.4, rx=2.2, ry=2.2, fillColor=VERDE, strokeColor=white, strokeWidth=.8))
        d.add(String(punti[-1][0] - 4, punti[-1][1] + 5, _n(valori[-1]), fontName="Helvetica-Bold", fontSize=7, fillColor=INK, textAnchor="end"))
        return d

    def g_imbuto(titolo, passi, sotto=""):
        d = cornice(titolo, sotto)
        if not passi or not passi[0]["valore"]:
            return vuoto(d, "Nessuna persona in archivio")
        w, top, riga = gl - 18, ga - 34, 34
        for i, p in enumerate(passi):
            yy = top - i * riga
            d.add(String(9, yy - 8, p["nome"], fontName="Helvetica", fontSize=7.2, fillColor=INK))
            quota = "" if i == 0 else f"  ·  {_n(_perc(p['valore'], passi[i - 1]['valore']) or 0, 1)}% del passo prima"
            d.add(String(gl - 9, yy - 8, _n(p["valore"]) + quota, fontName="Helvetica-Bold", fontSize=7.2, fillColor=INK, textAnchor="end"))
            d.add(Rect(9, yy - 20, w, 7, rx=3, ry=3, fillColor=CHIARO, strokeColor=None))
            if p["valore"]:
                d.add(Rect(9, yy - 20, max(w * p["valore"] / passi[0]["valore"], 3), 7, rx=3, ry=3, fillColor=[VERDE, BLU, ORO][i % 3], strokeColor=None))
        return d

    nomi_passo = {"giorno": "per giorno", "settimana": "per settimana", "mese": "per mese"}[P["passo"]]
    cf = {x["chiave"]: x for x in cifre}
    grafici = []
    if att.get("grafico"):
        grafici.append(g_pila("Attività nel tempo", att["grafico"]["x"], att["grafico"]["serie"], nomi_passo))
    else:
        grafici.append(vuoto(cornice("Attività nel tempo"), "non disponibile"))
    x = _secchi(P)
    grafici.append(g_linea("Persone in archivio", x, cf["archivio"].get("spark") or [], "totale a ogni data") if not cf["archivio"].get("errore") else vuoto(cornice("Persone in archivio"), "non disponibile"))
    try:
        stati = dict(db().execute("select stato, count(*) from contatti group by stato").fetchall())
        tot = sum(stati.values())
        grafici.append(g_imbuto("Dal contatto all'iscritto", [dict(nome="In archivio", valore=tot), dict(nome="Interessati o iscritti", valore=stati.get("interessato", 0) + stati.get("iscritto", 0)),
                                                              dict(nome="Iscritti", valore=stati.get("iscritto", 0))], "stati di oggi"))
    except Exception:
        grafici.append(vuoto(cornice("Dal contatto all'iscritto"), "non disponibile"))
    if cf["attivi"].get("errore"):
        grafici.append(vuoto(cornice("Persone attive"), "non disponibile"))
    else:
        grafici.append(g_pila("Persone attive", x, [dict(nome="Persone attive", colore="verde", valori=cf["attivi"].get("spark") or [])], nomi_passo))
    for i, d in enumerate(grafici):
        renderPDF.draw(d, c, M + (i % 2) * (gl + 14), y - ga - (i // 2) * (ga + 12))
    y -= 2 * (ga + 12) + 8

    # testo
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(M, y - 6, "In sintesi")
    y -= 22
    for frase in _testo_rapporto(P, cifre, att):
        for riga in simpleSplit(frase, "Helvetica", 9.3, L - 2 * M):
            c.setFont("Helvetica", 9.3)
            c.setFillColor(INK)
            c.drawString(M, y, riga)
            y -= 12.6
        y -= 3

    # piede: come si leggono i numeri
    c.setStrokeColor(BORDO)
    c.line(M, 74, L - M, 74)
    c.setFillColor(MUT)
    c.setFont("Helvetica", 6.8)
    yy = 63
    note = ("Come si leggono i numeri. " + ATTIVO + " Le variazioni confrontano il periodo con lo stesso numero di giorni subito prima; "
            "quando prima c'era zero si scrive «nuovo» invece di una percentuale. Nessun numero è stimato.")
    for riga in simpleSplit(note, "Helvetica", 6.8, L - 2 * M)[:4]:
        c.drawString(M, yy, riga)
        yy -= 8.6
    c.drawString(M, 22, f"{imp('nome_app')} · rapporto creato il {_data_it(date.today().isoformat())} alle {datetime.now().strftime('%H:%M')} da {g.utente['nome']}")
    c.drawRightString(L - M, 22, "pagina 1 di 1")
    c.showPage()
    c.save()
    return buf.getvalue()


@bp.route("/api/statistiche/rapporto.pdf")
@solo_team
def api_rapporto():
    try:
        P = _periodo()
    except Sbagliato as e:
        return errore(str(e))
    try:
        pdf = _pdf(P)
    except Exception as e:
        return errore(f"Il rapporto non si è potuto creare ({type(e).__name__}): riprova fra poco.", 500)
    registro("statistiche: creato il rapporto PDF", P["etichetta"])
    modo = "inline" if request.args.get("apri") == "1" else "attachment"
    return Response(pdf, mimetype="application/pdf", headers={"Content-Disposition": f'{modo}; filename="rapporto-statistico-{P["da"]}_{P["a"]}.pdf"'})


# ---------------------------------------------------------------- cruscotto

@riquadro
def _riquadri():
    def conta():
        da = (date.today() - timedelta(days=29)).isoformat()
        return dict(n=_attivi(da, (date.today() + timedelta(days=1)).isoformat()))
    try:
        n = _memo(("riquadro", date.today().isoformat()), conta)["n"]
    except Exception:
        return [dict(titolo="Persone attive", valore="—", nota="dato non disponibile", vista="statistiche")]
    return [dict(titolo="Persone attive", valore=n, nota="hanno fatto almeno un'azione negli ultimi 30 giorni", vista="statistiche", tono="bene" if n else "")]
