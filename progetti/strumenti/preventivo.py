#!/usr/bin/env python3
"""Preventivo di un progetto su tutti i connettori, prima di generare.

Uso:
  python3 preventivo.py --immagini 7 --clip 6 --voce 1 [--avatar 0.5] [--saldi higgsfield=244,heygen1=1020,...]
  python3 preventivo.py registra <via> <modello> <costo> <progetto> [nota]   # aggiunge una riga a costi.csv

--clip è il numero di clip da 5 s; --voce e --avatar sono minuti.
Per ogni voce mostra la strada più economica e quella di qualità piena, con il saldo che resta.
I prezzi stanno in listino.json (misurati il 13/12/2026): aggiornarli lì, non qui.
"""
import argparse, csv, datetime, json, os, sys

QUI = os.path.dirname(os.path.abspath(__file__))
LISTINO = json.load(open(os.path.join(QUI, "listino.json")))
CSV = os.path.join(QUI, "costi.csv")

# Qualità piena = la strada scelta finora per i finali. Economica = la più bassa accettata
# dalla prova alla cieca (aggiornare quando Achille sceglie).
PIENA = {"clip_5s": ("higgsfield", "seedance_2_5"), "immagine": ("openai", "gpt-image-2.6-flare")}


def registra(via, modello, costo, progetto, nota=""):
    nuovo = not os.path.exists(CSV)
    with open(CSV, "a", newline="") as f:
        w = csv.writer(f)
        if nuovo:
            w.writerow(["data", "via", "modello", "costo", "progetto", "nota"])
        w.writerow([datetime.date.today().isoformat(), via, modello, costo, progetto, nota])
    print("registrato in", CSV)


def righe(categoria, quantita):
    out = []
    for r in LISTINO[categoria]:
        if r.get("costo") is None:
            out.append((r["via"], r["modello"], None, r.get("nota", "")))
        else:
            out.append((r["via"], r["modello"], round(r["costo"] * quantita, 1),
                        ("stima" if r.get("stima") else "misurato") + ("; " + r["nota"] if r.get("nota") else "")))
    return out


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
    p.add_argument("--saldi", default="", help="via=saldo,... letti subito prima")
    a = p.parse_args()
    saldi = dict((k, float(v)) for k, v in (x.split("=") for x in a.saldi.split(",") if x))

    for cat, q, nome in (("immagine", a.immagini, "IMMAGINI"), ("clip_5s", a.clip, "CLIP da 5 s"),
                         ("voce_al_minuto", a.voce, "VOCE (minuti)"), ("avatar_al_minuto", a.avatar, "AVATAR (minuti)")):
        if not q:
            continue
        print(f"\n== {nome}: {q}   (costi nei crediti di ciascuna piattaforma: non confrontabili tra loro)")
        for via, mod, costo, nota in sorted(righe(cat, q), key=lambda r: (r[2] is None, r[2] or 0)):
            resta = ""
            if costo is not None and via in saldi:
                resta = f"  -> restano {saldi[via] - costo:.0f}" + ("  NON BASTA" if saldi[via] < costo else "")
            piena = "  [qualità piena]" if PIENA.get(cat) == (via, mod) else ""
            c = "  ?" if costo is None else f"{costo:>8}"
            print(f"  {via:<11}{mod:<34}{c}{resta}{piena}   ({nota})")
    print("\nRegole: metodo/RISPARMIO.md. Dopo ogni generazione: preventivo.py registra ...")


if __name__ == "__main__":
    main()
