"""Legge un elenco «Deleghe <mese> <anno>» in PDF e restituisce le righe.

Usa `pdftotext -bbox` (poppler): ogni parola arriva con la sua posizione, e le
colonne si riconoscono dalla distanza dalle intestazioni. Così i nomi e le
qualifiche scritti su due o tre righe tornano interi.
"""
import re
import subprocess
from xml.etree import ElementTree as ET

KEYS = ["COGNOME", "NOME", "QUALIFICA", "SEDE"]
HDR = KEYS + ["NUMERO", "MATRICOLA", "SINDACATO", "TRATTENUTA"]
MESI = ["GENNAIO", "FEBBRAIO", "MARZO", "APRILE", "MAGGIO", "GIUGNO", "LUGLIO",
        "AGOSTO", "SETTEMBRE", "OTTOBRE", "NOVEMBRE", "DICEMBRE"]
PROFILI = {
    "AREA PROF. SALUTE FUNZION.Prof.San.Infer": "Infermieri",
    "AREA DEGLI OPERATORI Op. Socio Sanitario": "OSS",
    "AREA DEGLI ASSISTENTI Assist. Amm.vo": "Assistenti amministrativi",
    "AREA PROF. SALUTE FUNZION.Prof.tecn.san": "Tecnici sanitari",
    "AREA PROF. SALUTE FUNZION.Coll.Amm.Prof.": "Collaboratori amministrativi",
    "AREA PROF. SALUTE FUNZION.Prof. San.Ost.": "Ostetriche",
    "AREA DEL PERS. SUPPORTO Oper. Tecn.": "Operatori tecnici",
    "AREA PROF. SALUTE FUNZION.Coll.Tecn.Prof": "Collaboratori tecnici",
    "AREA DEGLI OPERATORI Coad.Amm.vo Senior": "Coadiutori amm. senior",
    "AREA PROF. SALUTE FUNZION. P.San.Riabili": "Professioni della riabilitazione",
    "AREA DEL PERS. SUPPORTO Coad. Amm.vo": "Coadiutori amministrativi",
    "AREA DEGLI OPERATORI Op. Tecn. Special.": "Operatori tecnici specializzati",
    "AREA DEGLI ASSISTENTI Pers. Tecnico(Es.)": "Personale tecnico (ad esaurimento)",
    "AREA DEL PERS. SUPPORTO Aus. Spec. (Es.)": "Ausiliari specializzati (ad esaurimento)",
    "AREA DEGLI ASSISTENTI Assist. Tecnico": "Assistenti tecnici",
    "AREA DEGLI ASSISTENTI Assist.Informatico": "Assistenti informatici",
    "AREA DEL PERS. SUPPORTO Commesso (Es.)": "Commessi (ad esaurimento)",
}


class ErroreElenco(Exception):
    pass


def profilo(qualifica):
    if qualifica in PROFILI:
        return PROFILI[qualifica]
    q = re.sub(r"^AREA (PROF\. SALUTE|DEGLI OPERATORI|DEGLI ASSISTENTI|DEL PERS\. SUPPORTO)\s*", "", qualifica).strip()
    return (q or qualifica).capitalize() if q.isupper() else (q or qualifica)


def _importo(t):
    return float(t.replace(".", "").replace(",", "."))


def leggi(percorso):
    """-> dict(anno, mese, righe, totale_dichiarato, somma)"""
    try:
        x = subprocess.run(["pdftotext", "-bbox", percorso, "-"], capture_output=True, text=True, timeout=120).stdout
        root = ET.fromstring(re.sub(r'xmlns="[^"]+"', "", x))
    except Exception as e:  # PDF rovinato o non leggibile
        raise ErroreElenco("Il file non è un PDF leggibile.") from e
    righe, cols, sx, totale, anno, mese = [], None, None, None, None, None
    for page in root.iter("page"):
        W = [(float(w.get("xMin")), float(w.get("xMax")), (float(w.get("yMin")) + float(w.get("yMax"))) / 2, w.text or "")
             for w in page.iter("word")]
        if mese is None:
            for i, w in enumerate(W):
                if w[3].upper() in MESI:
                    dopo = [v[3] for v in W[i + 1:i + 3] if re.fullmatch(r"20\d\d", v[3])]
                    if dopo:
                        mese, anno = MESI.index(w[3].upper()) + 1, int(dopo[0])
                        break
        h = {t: (a, b) for a, b, y, t in W if t in HDR and y < 90}
        if len(h) == 8:
            cols = {k: (v[0] + v[1]) / 2 for k, v in h.items()}
            sx = h["SINDACATO"][0] - 18
            yh = max(y for a, b, y, t in W if t in HDR and y < 90)
            W = [w for w in W if not (w[3] in HDR and w[2] <= yh + 1)]
        if cols is None:
            continue
        for a, b, y, t in W:
            if t == "Totale":
                dx = [w[3] for w in W if abs(w[2] - y) < 2 and w[0] > b and re.fullmatch(r"[\d.]+,\d\d", w[3])]
                if dx:
                    totale = _importo(dx[0])
        ancore = sorted((y, t) for a, b, y, t in W
                        if re.fullmatch(r"\d{3,7}", t) and abs((a + b) / 2 - cols["MATRICOLA"]) < 14)
        for y0, m in ancore:
            r = {k: [] for k in KEYS}
            t_, sind, linee = 0.0, [], {}
            for a, b, y, t in W:
                if abs(y - y0) >= 10.4:
                    continue
                c = (a + b) / 2
                sulla_riga = abs(y - y0) < 1.5
                if sulla_riga and c < cols["MATRICOLA"] + 14:
                    continue  # numero progressivo e matricola
                if a >= sx:
                    if sulla_riga:
                        if re.fullmatch(r"[\d.]+,\d\d", t):
                            t_ = _importo(t)
                        elif t not in ("€", "_", "-"):
                            sind.append(t)
                    continue
                linee.setdefault(round(y, 1), []).append((a, b, t))
            for y in sorted(linee):
                gruppi = []
                for a, b, t in sorted(linee[y]):
                    if gruppi and a - gruppi[-1][1] < 4.6:
                        gruppi[-1][1] = b
                        gruppi[-1][2].append(t)
                    else:
                        gruppi.append([a, b, [t]])
                for a, b, ts in gruppi:
                    k = min(KEYS, key=lambda k: abs(cols[k] - (a + b) / 2))
                    r[k] += ts
            q = " ".join(r["QUALIFICA"])
            righe.append({"matricola": m, "cognome": " ".join(r["COGNOME"]), "nome": " ".join(r["NOME"]),
                          "qualifica": q, "profilo": profilo(q), "sede": " ".join(r["SEDE"]),
                          "sindacato": " ".join(sind), "trattenuta": t_})
    if not righe:
        raise ErroreElenco("Nel PDF non ho trovato l'elenco delle deleghe (mancano le colonne MATRICOLA, COGNOME, NOME…).")
    doppie = len(righe) - len({r["matricola"] for r in righe})
    if doppie:
        raise ErroreElenco(f"Nel PDF ci sono {doppie} matricole ripetute: controlla il file.")
    return {"anno": anno, "mese": mese, "righe": righe, "totale_dichiarato": totale,
            "somma": round(sum(r["trattenuta"] for r in righe), 2)}


if __name__ == "__main__":
    import sys
    d = leggi(sys.argv[1])
    print(d["mese"], d["anno"], len(d["righe"]), d["somma"], d["totale_dichiarato"])
