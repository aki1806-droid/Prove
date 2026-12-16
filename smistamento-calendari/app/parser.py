"""Estrae gli iscritti dal PDF mensile delle deleghe (export Excel -> PDF)."""
import re
import pdfplumber

NUM_RE = re.compile(r"^\d+$")


def _clusters(words, gap=7):
    """Raggruppa parole vicine sulla stessa riga (gap orizzontale in punti)."""
    out = []
    for w in sorted(words, key=lambda w: w["x0"]):
        if out and w["x0"] - out[-1][-1]["x1"] <= gap:
            out[-1].append(w)
        else:
            out.append([w])
    return [" ".join(x["text"] for x in c) for c in out], out


def parse_pdf(path):
    righe, titolo = [], ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            words = page.extract_words(keep_blank_chars=False, use_text_flow=False)
            head = {w["text"]: w for w in words if w["top"] < 70}
            if not titolo:
                t = [w["text"] for w in words if 30 <= w["top"] < 45]
                titolo = " ".join(t)
            if "SEDE" not in head or "SINDACATO" not in head:
                continue
            x_sede = head["SEDE"]["x0"]
            x_sind = head["SINDACATO"]["x0"] - 15
            x_tratt = head["TRATTENUTA"]["x0"] - 15
            x_cogn = head["COGNOME"]["x0"] - 15
            x_qual = head["QUALIFICA"]["x0"] - 40
            x_nome = head["NOME"]["x0"]
            body = [w for w in words if w["top"] >= 70]
            starts = [w for w in body if w["x1"] < 92 and NUM_RE.match(w["text"])]
            for s in starts:
                top = s["top"]
                same = [w for w in body if abs(w["top"] - top) < 2.5]
                near = [w for w in body if 2.5 <= abs(w["top"] - top) < 9]
                matr = [w["text"] for w in same if 90 <= w["x0"] < x_cogn]
                name_zone = [w for w in same if x_cogn <= w["x0"] < x_qual + 10]
                txt, cl = _clusters(name_zone)
                if len(txt) >= 2:
                    cognome, nome = txt[0], " ".join(txt[1:])
                else:
                    ws = cl[0] if cl else []
                    cognome = " ".join(w["text"] for w in ws if w["x0"] < x_nome - 12)
                    nome = " ".join(w["text"] for w in ws if w["x0"] >= x_nome - 12)
                qual_same = [w for w in same if x_qual + 10 <= w["x0"] and w["x1"] < x_sede - 60]
                qual_near = sorted([w for w in near if x_qual - 20 <= w["x0"] < x_sind - 60],
                                   key=lambda w: (round(w["top"]), w["x0"]))
                qualifica = " ".join(w["text"] for w in qual_near + qual_same)
                sede_ws = [w for w in same if w not in qual_same and x_qual + 10 <= w["x0"] < x_sind]
                sede = " ".join(w["text"] for w in sorted(sede_ws, key=lambda w: w["x0"]))
                sind = " ".join(w["text"] for w in same if x_sind <= w["x0"] < x_tratt)
                tr = " ".join(w["text"] for w in same if w["x0"] >= x_tratt).replace("€", "").strip()
                try:
                    tratt = float(tr.replace(".", "").replace(",", "."))
                except ValueError:
                    tratt = None
                righe.append({
                    "numero": int(s["text"]),
                    "matricola": " ".join(matr),
                    "cognome": cognome.strip(), "nome": nome.strip(),
                    "qualifica": re.sub(r"\s+", " ", qualifica).strip(),
                    "sede": re.sub(r"\s+", " ", sede).strip(),
                    "sindacato": sind.strip(), "trattenuta": tratt,
                })
    return titolo.strip(), righe
