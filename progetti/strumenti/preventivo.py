#!/usr/bin/env python3
"""Preventivo di un progetto su tutti i connettori, SEMPRE con almeno otto combinazioni di qualità.

Uso:
  python3 preventivo.py --immagini 7 --clip 6 --voce 1 [--avatar 0.5] [--eroi 2] [--solo higgsfield,heygen1]
                        [--saldi higgsfield=46,heygen1=1020,...] [--dettaglio]
  python3 preventivo.py registra <via> <modello> <costo> <progetto> [nota]

--clip = clip da 5 s; --voce e --avatar = minuti; --eroi = clip "di copertina" che nel pacchetto Equilibrio
vanno in qualità piena (di default un terzo). Senza --saldi usa gli ultimi saldi letti (listino.json).

Dal 13/12/2026 (Achille) per lo stesso contenuto si presentano ALMENO OTTO pacchetti, mai sotto la qualità 2:
  1 CINEMA                tutte le clip su una strada «pregiata» del listino (Seedance 2.5), immagini q3
  2 CINEMA SULLE COPERTINE clip di copertina sulla più pregiata, le altre q3 economica
  3 QUALITÀ PIENA         tutto q3, sulla strada che pesa meno
  4 EQUILIBRIO ALTO       copertine sulla più pregiata, le altre q2
  5 EQUILIBRIO            copertine q3 economica, le altre q2
  6 MEZZE CLIP            metà delle clip q3, l'altra metà diventa immagini q3 animate al montaggio (zoom, gratis)
  7 RISPARMIO             tutto q2
  8 MEZZE CLIP RISPARMIO  metà clip q2, il resto immagini q2 animate al montaggio
  9 SOLO IMMAGINI         nessuna clip: un'immagine q3 per ogni clip, animata al montaggio
--solo limita le strade a quelle piattaforme (es. tutto su Higgsfield).
--matrice (da usare sempre, Achille 13/12: «i preventivi devono riguardare anche gli altri connettori») ripete i nove
pacchetti con le clip su ogni connettore, le immagini su ogni connettore e la voce su ogni strada.
"Pesa meno" = percentuale più bassa del saldo di quella piattaforma (i crediti non sono confrontabili tra loro).
Le qualità stanno in listino.json e si aggiornano con le scelte alla cieca di Achille.
"""
import argparse, csv, datetime, json, math, os, sys

QUI = os.path.dirname(os.path.abspath(__file__))
LISTINO = json.load(open(os.path.join(QUI, "listino.json")))
CSV = os.path.join(QUI, "costi.csv")
NOMI = {"immagine": "Immagini", "clip_5s": "Clip 5 s", "voce_al_minuto": "Voce (min)", "avatar_al_minuto": "Avatar (min)"}


def registra(via, modello, costo, progetto, nota=""):
    nuovo = not os.path.exists(CSV)
    with open(CSV, "a", newline="") as f:
        w = csv.writer(f)
        if nuovo:
            w.writerow(["data", "via", "modello", "costo", "progetto", "nota"])
        w.writerow([datetime.date.today().isoformat(), via, modello, costo, progetto, nota])
    print("registrato in", CSV)


FILTRO = {}   # categoria -> piattaforme ammesse (per la matrice: "clip solo su HeyGen" ecc.)


def scegli(cat, q, qmin, saldi, gia, top=False):
    """Strada con qualità >= qmin che pesa meno sul saldo, tenendo conto di quanto già impegnato (gia)."""
    migliori = []
    for r in LISTINO[cat]:
        if cat in FILTRO and r["via"] not in FILTRO[cat]:
            continue
        if r["qualita"] < qmin:
            continue
        s = saldi.get(r["via"])
        if r["costo"] is None:
            migliori.append((9e9, r, None))           # costo ignoto (dollari): solo se non c'è altro
            continue
        tot = r["costo"] * q
        if s is None or s - gia.get(r["via"], 0) < tot:
            continue                                  # non basta il saldo
        migliori.append((tot / s, r, tot))
    if not migliori:
        return None, None
    if top:                                           # solo strade "pregiata" (listino), quella che pesa meno sul saldo
        migliori = [m for m in migliori if m[1].get("pregiata")] or migliori
    _, r, tot = min(migliori, key=lambda m: m[0])
    return r, tot


def pacchetto(nome, voci, saldi, zitto=False):
    """Assegna un'unità per volta (una clip, un'immagine, un minuto) alla strada che pesa meno sul saldo:
    se un saldo non basta per tutto, il resto passa da solo alla piattaforma successiva."""
    gia, righe, stato = {}, [], {"manca": 0, "scesa": False, "dollari": False}
    for v in voci:
        cat, q, qmin = v[:3]
        top = len(v) > 3 and v[3]
        if q <= 0:
            continue
        unita = [1.0] * int(q) + ([q - int(q)] if q != int(q) else [])
        scelte, manca = {}, 0
        for u in unita:
            r, tot = scegli(cat, u, qmin, saldi, gia, top)
            if r is None and qmin > 2:                # nessuna strada q3 disponibile: si scende a q2, mai sotto
                r, tot = scegli(cat, u, 2, saldi, gia, top)
                stato["scesa"] |= r is not None
            if r is None:
                manca += u
                continue
            if tot is not None:
                gia[r["via"]] = gia.get(r["via"], 0) + tot
            else:
                stato["dollari"] = True
            k = (r["via"], r["modello"], r["qualita"])
            scelte[k] = (scelte.get(k, (0, 0))[0] + u, scelte.get(k, (0, 0))[1] + (tot or 0))
        for (via, mod, ql), (n, tot) in scelte.items():
            c = "in dollari" if via == "openai" else f"{tot:g} crediti {via}"
            righe.append(f"    {NOMI[cat]:<13}{n:>5g}  {via} · {mod} (qualità {ql})  = {c}")
        stato["manca"] += manca
        if manca:
            righe.append(f"    {NOMI[cat]:<13}{manca:>5g}  NESSUNA strada di qualità {qmin} con saldo sufficiente")
    if zitto:
        return gia, stato
    print(f"\n  {nome}")
    print("\n".join(righe))
    tot = ", ".join(f"{v}: {g:g} su {saldi[v]:g} ({100 * g / saldi[v]:.0f}%)" for v, g in gia.items())
    print(f"    TOTALE  {tot or '-'}")
    return gia, stato


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "registra":
        a = sys.argv[2:]
        registra(a[0], a[1], a[2], a[3], a[4] if len(a) > 4 else "")
        return
    p = argparse.ArgumentParser()
    p.add_argument("--immagini", type=int, default=0)
    p.add_argument("--clip", type=int, default=0)
    p.add_argument("--voce", type=float, default=0)
    p.add_argument("--avatar", type=float, default=0)
    p.add_argument("--eroi", type=int, default=None)
    p.add_argument("--saldi", default="")
    p.add_argument("--solo", default="")
    p.add_argument("--matrice", action="store_true", help="ogni pacchetto con clip, immagini e voce su ogni connettore")
    p.add_argument("--dettaglio", action="store_true")
    a = p.parse_args()
    saldi = {k: v for k, v in LISTINO["saldi_ultimi"].items() if not k.startswith("_")}
    saldi.update((k, float(v)) for k, v in (x.split("=") for x in a.saldi.split(",") if x))
    eroi = a.eroi if a.eroi is not None else math.ceil(a.clip / 3)

    if a.solo:
        saldi = {k: v for k, v in saldi.items() if k in a.solo.split(",")}
    print(f"PREVENTIVO · saldi: " + ", ".join(f"{k} {v:g}" for k, v in saldi.items()))
    I, C, V, A, E = a.immagini, a.clip, a.voce, a.avatar, eroi
    meta = C // 2
    fissi = lambda q: [("voce_al_minuto", V, q), ("avatar_al_minuto", A, q)]
    PACCHETTI = [
        ("1 CINEMA", [("immagine", I, 3), ("clip_5s", C, 3, True)] + fissi(3)),
        (f"2 CINEMA SULLE COPERTINE ({E} clip)", [("immagine", I, 3), ("clip_5s", E, 3, True), ("clip_5s", C - E, 3)] + fissi(3)),
        ("3 QUALITÀ PIENA", [("immagine", I, 3), ("clip_5s", C, 3)] + fissi(3)),
        (f"4 EQUILIBRIO ALTO ({E} copertine pregiate)", [("immagine", I, 3), ("clip_5s", E, 3, True), ("clip_5s", C - E, 2)] + fissi(3)),
        (f"5 EQUILIBRIO ({E} copertine q3)", [("immagine", I, 3), ("clip_5s", E, 3), ("clip_5s", C - E, 2)] + fissi(3)),
        (f"6 MEZZE CLIP ({C - meta} clip q3 + {meta} immagini animate)", [("immagine", I + meta, 3), ("clip_5s", C - meta, 3)] + fissi(3)),
        ("7 RISPARMIO", [("immagine", I, 2), ("clip_5s", C, 2)] + fissi(2)),
        (f"8 MEZZE CLIP RISPARMIO ({C - meta} clip q2 + {meta} immagini animate)", [("immagine", I + meta, 2), ("clip_5s", C - meta, 2)] + fissi(2)),
        (f"9 SOLO IMMAGINI ({I + C} immagini animate al montaggio)", [("immagine", I + C, 3)] + fissi(3)),
    ]
    riepilogo = []
    for nome, voci in PACCHETTI:
        riepilogo.append((nome, pacchetto(nome, voci, saldi, a.matrice)[0]))
    if not a.matrice:
        print("\n  RIEPILOGO")
        for nome, gia in riepilogo:
            print(f"    {nome:<58}" + ", ".join(f"{g:g} {v}" for v, g in gia.items()))
    else:
        # Matrice: ogni pacchetto per ogni combinazione di strumenti (clip, immagini, voce su piattaforme diverse)
        vie = lambda cat: sorted({r["via"] for r in LISTINO[cat] if r["via"] in saldi or r["via"] == "openai"})
        combo = [("migliore combinazione", {})]
        combo += [(f"clip su {v}", {"clip_5s": {v}}) for v in vie("clip_5s")]
        combo += [(f"immagini su {v}", {"immagine": {v}}) for v in vie("immagine")]
        combo += [(f"voce su {v}", {"voce_al_minuto": {v}}) for v in vie("voce_al_minuto")]
        print("\n  MATRICE · ogni pacchetto con gli strumenti di ogni connettore (* = scende a qualità 2 dove "
              "quello strumento non ha la 3; $ = parte in dollari; ! = saldo insufficiente)")
        for etichetta, filtro in combo:
            FILTRO.clear(); FILTRO.update(filtro)
            print(f"\n  {etichetta.upper()}")
            for nome, voci in PACCHETTI:
                gia, st = pacchetto(nome, voci, saldi, zitto=True)
                segni = ("*" if st["scesa"] else "") + ("$" if st["dollari"] else "") + ("!" if st["manca"] else "")
                print(f"    {nome:<58}{', '.join(f'{g:g} {v}' for v, g in gia.items()) or '-'} {segni}")
        FILTRO.clear()

    if a.dettaglio:
        for cat, q in (("immagine", a.immagini), ("clip_5s", a.clip), ("voce_al_minuto", a.voce), ("avatar_al_minuto", a.avatar)):
            if q:
                print(f"\n  tutte le strade · {NOMI[cat]} x{q:g}")
                for r in sorted(LISTINO[cat], key=lambda r: (-r["qualita"], r["costo"] or 9e9)):
                    c = "?" if r["costo"] is None else f"{r['costo'] * q:g}"
                    print(f"    q{r['qualita']}  {r['via']:<11}{r['modello']:<34}{c:>8}")
    print("\nRisparmio senza perdere qualità (gratis, valgono per tutti i pacchetti): metodo/RISPARMIO.md §2")


if __name__ == "__main__":
    main()
