"""Disegna il «Modulo richiesta permessi sindacali» compilato, in PDF.

Il modulo è ridisegnato in vettoriale sulle misure di quello dell'Azienda
(le coordinate sono in pixel della scansione, larga 1060, e convertite in punti).
"""
import io

from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

K = A4[0] / 1060.0
N, B = "Helvetica", "Helvetica-Bold"
MESI = ["", "gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre",
        "ottobre", "novembre", "dicembre"]
TIPI = {
    "a10d": "art. 10 CCNQ 04/12/2017 – espletamento del mandato per Dirigenti sindacali",
    "a10r": "art. 10 CCNQ 04/12/2017 – R.S.U.",
    "a13": "art. 13 CCNQ 04/12/2017 – permessi per le riunioni di organismi direttivi statutari",
    "a15": "art. 15 CCNQ 04/12/2017 – permessi non retribuiti",
}
TIPI_BREVI = {"a10d": "Art. 10 – Dirigenti sindacali", "a10r": "Art. 10 – R.S.U.",
              "a13": "Art. 13 – Organismi statutari", "a15": "Art. 15 – Non retribuiti"}


def hmm(minuti):
    """390 -> '6.30' (ore.minuti, come si scrive sul modulo)."""
    return f"{minuti // 60}.{minuti % 60:02d}"


def crea(d, firma=None):
    """d: azione, tipo, nome, matricola, categoria, cf, uo, giorni, mese, anno, dalle, alle,
    minuti, data (gg/mm/aaaa), os_nome, firmatario, luogo. firma: percorso dell'immagine o None.
    -> bytes del PDF"""
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setTitle("Modulo richiesta permessi sindacali")
    c.setAuthor(d.get("os_nome", ""))
    X = lambda px: px * K
    Y = lambda px: A4[1] - px * K

    def t(x, y, s, f=N, size=10.6):
        c.setFont(f, size)
        c.drawString(X(x), Y(y), s)

    def linea(x1, x2, y):
        c.setLineWidth(0.7)
        c.line(X(x1), Y(y), X(x2), Y(y))

    def valore(x1, x2, y, s, size=12.5):
        """Scrive il valore centrato sopra la riga, rimpicciolendo se non ci sta."""
        s = str(s or "")
        larg = X(x2) - X(x1) - 4
        while size > 5.5 and stringWidth(s, N, size) > larg:
            size -= 0.5
        c.setFont(N, size)
        c.drawCentredString((X(x1) + X(x2)) / 2, Y(y) + 2.5, s)

    def cerchio(x, y, pieno):
        c.setLineWidth(1.2)
        c.circle(X(x), Y(y), 6.9, stroke=1, fill=0)
        if pieno:
            c.circle(X(x), Y(y), 4.1, stroke=0, fill=1)

    # titolo
    c.setLineWidth(1)
    c.rect(X(261), Y(121), X(818) - X(261), (121 - 77) * K)
    c.setFont(B, 12.2)
    c.drawCentredString(X(539.5), Y(104), "MODULO RICHIESTA PERMESSI SINDACALI")

    t(128, 212, f"{d.get('luogo') or 'Padova'},")
    linea(207, 430, 215)
    valore(207, 430, 215, d.get("data"))

    t(601, 280, "Al Responsabile", B)
    t(601, 304, "U.O.", B)
    linea(647, 928, 305)
    valore(647, 928, 305, d.get("uo"), 10)
    t(601, 349, "Azienda Ospedaliera di Padova", B)
    t(601, 420, "Al Responsabile", B)
    t(601, 443, "U.O.C. Risorse Umane", B)
    t(601, 489, "Azienda Ospedaliera di Padova", B)

    t(128, 585, "OGGETTO: richiesta permessi sindacali.", B)
    t(128, 632, "La scrivente Organizzazione Sindacale")
    linea(486, 776, 634)
    valore(486, 776, 634, d.get("os_nome"))

    cerchio(135, 670, d.get("azione") != "revoca")
    t(152, 678, "richiede")
    cerchio(270, 670, d.get("azione") == "revoca")
    t(289, 678, "revoca")
    t(415, 677, "il permesso sindacale di seguito indicato:")
    for (k, testo), y in zip(TIPI.items(), (732, 779, 826, 870)):
        cerchio(137, y, d.get("tipo") == k)
        t(188, y + 3, testo)

    t(128, 922, "per il/la dipendente:")
    linea(312, 713, 923)
    valore(312, 713, 923, d.get("nome"))
    t(724, 922, "matricola")
    linea(813, 935, 923)
    valore(813, 935, 923, d.get("matricola"))

    t(128, 969, "categoria")
    linea(218, 375, 970)
    valore(218, 375, 970, d.get("categoria"))
    t(418, 969, "codice fiscale")
    linea(547, 936, 970)
    valore(547, 936, 970, d.get("cf"))

    t(128, 1016, "nel/i giorno/i")
    linea(244, 525, 1017)
    valore(244, 525, 1017, d.get("giorni"))
    t(545, 1016, "mese")
    linea(601, 768, 1017)
    valore(601, 768, 1017, MESI[int(d["mese"])] if d.get("mese") else "")
    t(780, 1016, "anno")
    linea(832, 935, 1017)
    valore(832, 935, 1017, d.get("anno"))

    t(128, 1061, "dalle ore")
    linea(213, 402, 1062)
    valore(213, 402, 1062, d.get("dalle") or "------")
    t(408, 1061, "alle ore")
    linea(481, 670, 1062)
    valore(481, 670, 1062, d.get("alle") or "------")
    t(675, 1061, ": totale ore")
    linea(777, 936, 1062)
    valore(777, 936, 1062, hmm(int(d.get("minuti") or 0)))

    # due righe, la prima giustificata come nell'originale
    r1 = "La scrivente Organizzazione Sindacale è consapevole di quanto previsto dal C.C.N.Q. e"
    c.setFont(N, 10.6)
    spazio = (X(938) - X(128) - stringWidth(r1, N, 10.6)) / r1.count(" ")
    to = c.beginText(X(128), Y(1131))
    to.setFont(N, 10.6)
    to.setWordSpace(spazio)
    to.textLine(r1)
    to.setWordSpace(0)
    c.drawText(to)
    t(128, 1155, "dal C.C.I. aziendale sulle modalità di richiesta, utilizzo e diniego dei permessi.")
    t(128, 1202, "Cordiali saluti.")
    t(697, 1224, "La segreteria dell’O.S.")
    linea(666, 935, 1272)
    valore(666, 935, 1272, d.get("firmatario"))
    if firma:
        try:
            img = ImageReader(firma)
            w, h = img.getSize()
            larg = X(935) - X(640)
            alt = min(larg * h / w, 62)
            larg = alt * w / h
            c.drawImage(img, (X(666) + X(935)) / 2 - larg / 2, Y(1272) - 6 - alt, larg, alt, mask="auto")
        except Exception:
            pass  # una firma illeggibile non deve bloccare il permesso
    t(129, 1329, "U.O.C. RISORSE UMANE", N, 8)
    if d.get("protocollo"):
        c.setFont(N, 7)
        c.setFillGray(0.45)
        c.drawString(X(129), Y(1352), f"Rif. {d['protocollo']}")
    c.showPage()
    c.save()
    return buf.getvalue()
