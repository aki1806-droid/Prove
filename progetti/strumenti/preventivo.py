#!/usr/bin/env python3
"""Preventivo di un progetto su tutti i connettori, SEMPRE con tre alternative di qualità.

Uso:
  python3 preventivo.py --immagini 7 --clip 6 --voce 1 [--avatar 0.5] [--eroi 2] [--saldi higgsfield=46,heygen1=1020,...] [--dettaglio]
  python3 preventivo.py registra <via> <modello> <costo> <progetto> [nota]

--clip = clip da 5 s; --voce e --avatar = minuti; --eroi = clip "di copertina" che nel pacchetto Equilibrio
vanno in qualità piena (di default un terzo). Senza --saldi usa gli ultimi saldi letti (listino.json).

I tre pacchetti:
  QUALITÀ PIENA  tutto sulla strada di qualità 3 che pesa meno sul saldo
  EQUILIBRIO     clip di copertina in qualità 3, le altre in qualità 2; immagini, voce e avatar in qualità 3
  RISPARMIO      tutto sulla strada di qualità almeno 2 che pesa meno sul saldo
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


def scegli(cat, q, qmin, saldi, gia):
    """Strada con qualità >= qmin che pesa meno sul saldo, tenendo conto di quanto già impegnato (gia)."""
    migliori = []
    for r in LISTINO[cat]:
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
    _, r, tot = min(migliori, key=lambda m: m[0])
    return r, tot


def pacchetto(nome, voci, saldi):
    """Assegna un'unità per volta (una clip, un'immagine, un minuto) alla strada che pesa meno sul saldo:
    se un saldo non basta per tutto, il resto passa da solo alla piattaforma successiva."""
    gia, righe = {}, []
    for cat, q, qmin in voci:
        if q <= 0:
            continue
        unita = [1.0] * int(q) + ([q - int(q)] if q != int(q) else [])
        scelte, manca = {}, 0
        for u in unita:
            r, tot = scegli(cat, u, qmin, saldi, gia)
            if r is None:
                manca += u
                continue
            if tot is not None:
                gia[r["via"]] = gia.get(r["via"], 0) + tot
            k = (r["via"], r["modello"], r["qualita"])
            scelte[k] = (scelte.get(k, (0, 0))[0] + u, scelte.get(k, (0, 0))[1] + (tot or 0))
        for (via, mod, ql), (n, tot) in scelte.items():
            c = "in dollari" if via == "openai" else f"{tot:g} crediti {via}"
            righe.append(f"    {NOMI[cat]:<13}{n:>5g}  {via} · {mod} (qualità {ql})  = {c}")
        if manca:
            righe.append(f"    {NOMI[cat]:<13}{manca:>5g}  NESSUNA strada di qualità {qmin} con saldo sufficiente")
    print(f"\n  {nome}")
    print("\n".join(righe))
    tot = ", ".join(f"{v}: {g:g} su {saldi[v]:g} ({100 * g / saldi[v]:.0f}%)" for v, g in gia.items())
    print(f"    TOTALE  {tot or '-'}")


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
    p.add_argument("--dettaglio", action="store_true")
    a = p.parse_args()
    saldi = {k: v for k, v in LISTINO["saldi_ultimi"].items() if not k.startswith("_")}
    saldi.update((k, float(v)) for k, v in (x.split("=") for x in a.saldi.split(",") if x))
    eroi = a.eroi if a.eroi is not None else math.ceil(a.clip / 3)

    print(f"PREVENTIVO · saldi: " + ", ".join(f"{k} {v:g}" for k, v in saldi.items()))
    pacchetto("QUALITÀ PIENA", [("immagine", a.immagini, 3), ("clip_5s", a.clip, 3),
                                ("voce_al_minuto", a.voce, 3), ("avatar_al_minuto", a.avatar, 3)], saldi)
    pacchetto(f"EQUILIBRIO ({eroi} clip di copertina in qualità piena)",
              [("immagine", a.immagini, 3), ("clip_5s", eroi, 3), ("clip_5s", a.clip - eroi, 2),
               ("voce_al_minuto", a.voce, 3), ("avatar_al_minuto", a.avatar, 3)], saldi)
    pacchetto("RISPARMIO", [("immagine", a.immagini, 2), ("clip_5s", a.clip, 2),
                            ("voce_al_minuto", a.voce, 2), ("avatar_al_minuto", a.avatar, 2)], saldi)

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
