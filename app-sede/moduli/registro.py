"""Registro: chi ha fatto cosa. Solo per gli amministratori, sola lettura.

Legge tre cose che la piattaforma scrive già da sola:
- la tabella `registro` del nucleo (le operazioni del team: quando, chi, cosa, dettaglio);
- la tabella `eventi` (quello che succede ai contatti: iscrizioni, voti, presenze, inviti…);
- gli accessi: `utenti.ultimo` e, se c'è il modulo «Portale», le giornate di presenza (`portale_accessi`).

Questo modulo non ha tabelle sue e non scrive mai niente: nemmeno l'esportazione lascia traccia.
"""
import csv
import io
import json
import re

from flask import Blueprint, Response, jsonify, request

import nucleo
from nucleo import errore, oggi, righe, solo_admin, una

bp = Blueprint("registro", __name__)

PER_PAGINA = 50
MAX_ESPORTA = 50000
DATA = re.compile(r"\d{4}-\d{2}-\d{2}")
RUOLI = {"admin": "Amministratore", "team": "Team", "socio": "Socio"}


def _simile(q):
    return "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def _filtri():
    a = request.args
    dal, al = a.get("dal") or "", a.get("al") or ""
    pagina = a.get("pagina") or "1"
    return dict(dal=dal if DATA.fullmatch(dal) else "", al=al if DATA.fullmatch(al) else "",
                chi=nucleo.testo(a, "chi", 80), q=nucleo.testo(a, "q", 80), nome=nucleo.testo(a, "nome", 60),
                pagina=min(max(int(pagina), 1), 100000) if pagina.isdigit() else 1)


def _periodo(f, colonna, dove, par):
    if f["dal"]:
        dove.append(f"{colonna} >= ?")
        par.append(f["dal"])
    if f["al"]:
        dove.append(f"{colonna} < ?")
        par.append(f["al"] + "U")  # «U» viene dopo «T»: comprende tutta la giornata finale


def _c_azioni(f):
    dove, par = ["1=1"], []
    _periodo(f, "quando", dove, par)
    if f["chi"]:
        dove.append("coalesce(chi,'') like ? escape '\\'")
        par.append(_simile(f["chi"]))
    if f["q"]:
        dove.append("(cosa like ? escape '\\' or coalesce(dettaglio,'') like ? escape '\\')")
        par += [_simile(f["q"])] * 2
    return "from registro where " + " and ".join(dove), par


def _azioni(f, limite, salta=0):
    comune, par = _c_azioni(f)
    return (righe("select rowid id, quando, coalesce(chi,'') chi, cosa, coalesce(dettaglio,'') dettaglio " + comune + " order by rowid desc limit ? offset ?", par + [limite, salta]),
            una("select count(*) n " + comune, par)["n"])


def _c_eventi(f):
    dove, par = ["1=1"], []
    _periodo(f, "e.quando", dove, par)
    if f["chi"]:  # la persona può essere chi ha fatto l'operazione oppure il contatto a cui è successa
        dove.append("(coalesce(u.nome,'') like ? escape '\\' or trim(coalesce(c.nome,'') || ' ' || coalesce(c.cognome,'')) like ? escape '\\' "
                    "or coalesce(c.email,'') like ? escape '\\')")
        par += [_simile(f["chi"])] * 3
    if f["nome"]:
        dove.append("e.nome = ?")
        par.append(f["nome"])
    if f["q"]:
        nomi = [k for k, v in nucleo.INNESCHI.items() if f["q"].lower() in v["etichetta"].lower()]
        dove.append("(e.nome like ? escape '\\' or coalesce(e.dati,'') like ? escape '\\'" + (f" or e.nome in ({','.join('?' * len(nomi))})" if nomi else "") + ")")
        par += [_simile(f["q"])] * 2 + nomi
    return "from eventi e left join contatti c on c.id=e.contatto_id left join utenti u on u.id=e.utente_id where " + " and ".join(dove), par


def _dati(t):
    try:
        d = json.loads(t or "{}")
    except ValueError:
        return str(t or "")[:300]
    if not isinstance(d, dict):
        return str(d)[:300]
    return " · ".join(f"{k}: {v}" for k, v in d.items() if v not in ("", None))[:300]


def _eventi(f, limite, salta=0):
    comune, par = _c_eventi(f)
    out = righe("select e.id, e.quando, e.nome, e.contatto_id, e.dati, coalesce(u.nome,'') chi, "
                "trim(coalesce(c.nome,'') || ' ' || coalesce(c.cognome,'')) contatto " + comune + " order by e.id desc limit ? offset ?", par + [limite, salta])
    for x in out:
        x["etichetta"] = nucleo.INNESCHI.get(x["nome"], {}).get("etichetta", x["nome"])
        x["dettaglio"] = _dati(x.pop("dati"))
    return out, una("select count(*) n " + comune, par)["n"]


def _giornate():
    """True se c'è la tabella delle presenze giornaliere (la tiene il modulo «Portale»)."""
    return bool(una("select 1 from sqlite_master where type='table' and name='portale_accessi'"))


def _c_accessi(f):
    dove, par = ["1=1"], []
    _periodo(f, "a.giorno", dove, par)
    if f["chi"]:
        dove.append("(u.nome like ? escape '\\' or u.email like ? escape '\\')")
        par += [_simile(f["chi"])] * 2
    if f["q"]:
        dove.append("(u.nome like ? escape '\\' or u.email like ? escape '\\' or u.ruolo like ? escape '\\')")
        par += [_simile(f["q"])] * 3
    return "from portale_accessi a join utenti u on u.id=a.utente_id where " + " and ".join(dove), par


def _accessi(f, limite, salta=0):
    if not _giornate():
        return [], 0
    comune, par = _c_accessi(f)
    return (righe("select a.giorno, a.prima, a.ultima, a.volte, u.nome chi, u.email, u.ruolo " + comune + " order by a.giorno desc, a.ultima desc limit ? offset ?", par + [limite, salta]),
            una("select count(*) n " + comune, par)["n"])


def _profili(f):
    """Un rigo per profilo: ultimo accesso noto. Senza periodo (è una fotografia di adesso)."""
    dove, par = ["1=1"], []
    for chiave in ("chi", "q"):
        if f[chiave]:
            dove.append("(u.nome like ? escape '\\' or u.email like ? escape '\\' or u.ruolo like ? escape '\\')")
            par += [_simile(f[chiave])] * 3
    extra = ", (select max(a.ultima) from portale_accessi a where a.utente_id=u.id) visto, (select count(*) from portale_accessi a where a.utente_id=u.id and a.giorno >= date('now','localtime','-30 day')) giorni_30" if _giornate() else ", null visto, null giorni_30"
    out = righe(f"select u.id, u.nome chi, u.email, u.ruolo, u.attivo, u.creato, u.ultimo{extra} from utenti u where " + " and ".join(dove) +
                " order by coalesce(u.ultimo,'') desc, u.id limit 2000", par)
    for x in out:
        x["ultimo"] = max(x["ultimo"] or "", x.pop("visto") or "")
    out.sort(key=lambda x: x["ultimo"], reverse=True)
    return out


def _pagine(totale, f):
    return dict(totale=totale, pagina=f["pagina"], pagine=max((totale + PER_PAGINA - 1) // PER_PAGINA, 1), per_pagina=PER_PAGINA)


@bp.route("/api/registro")
@solo_admin
def api_registro():
    """Quanto c'è da leggere e i nomi per i filtri."""
    n = lambda sql: una(sql)["n"]
    persone = [r["chi"] for r in righe("select chi, count(*) n from registro where chi is not null and chi<>'' group by chi order by n desc limit 200")]
    presenti = {r["nome"] for r in righe("select distinct nome from eventi")}
    return jsonify(azioni=n("select count(*) n from registro"), eventi=n("select count(*) n from eventi"),
                   accessi=n("select count(*) n from utenti where ultimo is not null"), giornate=_giornate(),
                   primo=(una("select min(quando) q from registro") or {}).get("q") or "", oggi=oggi(), persone=persone,
                   tipi=sorted(([k, nucleo.INNESCHI.get(k, {}).get("etichetta", k)] for k in presenti), key=lambda x: x[1].lower()))


@bp.route("/api/registro/azioni")
@solo_admin
def api_azioni():
    f = _filtri()
    elenco, totale = _azioni(f, PER_PAGINA, (f["pagina"] - 1) * PER_PAGINA)
    return jsonify(righe=elenco, **_pagine(totale, f))


@bp.route("/api/registro/eventi")
@solo_admin
def api_eventi():
    f = _filtri()
    elenco, totale = _eventi(f, PER_PAGINA, (f["pagina"] - 1) * PER_PAGINA)
    return jsonify(righe=elenco, **_pagine(totale, f))


@bp.route("/api/registro/accessi")
@solo_admin
def api_accessi():
    f = _filtri()
    elenco, totale = _accessi(f, PER_PAGINA, (f["pagina"] - 1) * PER_PAGINA)
    return jsonify(righe=elenco, giornate=_giornate(), profili=_profili(f) if f["pagina"] == 1 else None, **_pagine(totale, f))


def _cella(v):
    """Una cella che comincia con = + - @ potrebbe essere letta come formula da Excel: la si rende testo."""
    v = "" if v is None else str(v).replace("\r", " ").replace("\n", " ")
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t") else v


@bp.route("/api/registro/esporta.csv")
@solo_admin
def api_esporta():
    f, tipo = _filtri(), request.args.get("tipo") or "azioni"
    if tipo == "azioni":
        testa, corpo = ["Quando", "Chi", "Cosa", "Dettaglio"], [[x["quando"], x["chi"], x["cosa"], x["dettaglio"]] for x in _azioni(f, MAX_ESPORTA)[0]]
    elif tipo == "eventi":
        testa = ["Quando", "Evento", "Contatto", "Fatto da", "Dettaglio"]
        corpo = [[x["quando"], x["etichetta"], x["contatto"], x["chi"], x["dettaglio"]] for x in _eventi(f, MAX_ESPORTA)[0]]
    elif tipo == "accessi":
        testa = ["Giorno", "Chi", "Mail", "Ruolo", "Prima volta", "Ultima volta", "Volte"]
        corpo = [[x["giorno"], x["chi"], x["email"], RUOLI.get(x["ruolo"], x["ruolo"]), x["prima"][11:16], x["ultima"][11:16], x["volte"]] for x in _accessi(f, MAX_ESPORTA)[0]]
    elif tipo == "profili":
        testa = ["Chi", "Mail", "Ruolo", "Attivo", "Creato", "Ultimo accesso", "Giorni di presenza negli ultimi 30"]
        corpo = [[x["chi"], x["email"], RUOLI.get(x["ruolo"], x["ruolo"]), "sì" if x["attivo"] else "no", x["creato"], x["ultimo"],
                  "" if x["giorni_30"] is None else x["giorni_30"]] for x in _profili(f)]
    else:
        return errore("Si possono esportare: azioni, eventi, accessi, profili.")
    b = io.StringIO()
    w = csv.writer(b, delimiter=";", lineterminator="\r\n")
    w.writerow(testa)
    w.writerows([_cella(c) for c in riga] for riga in corpo)
    return Response("﻿" + b.getvalue(), mimetype="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="registro-{tipo}-{oggi()}.csv"'})
