"""Genera gli elenchi PDF per lo smistamento dei calendari."""
import io
from datetime import datetime
from itertools import groupby

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

BLU = colors.HexColor("#1f3a68")
GRIGIO = colors.HexColor("#eef1f6")

st_titolo = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=15, textColor=BLU, spaceAfter=2)
st_sotto = ParagraphStyle("s", fontName="Helvetica", fontSize=9, textColor=colors.grey, spaceAfter=8)
st_sede = ParagraphStyle("r", fontName="Helvetica-Bold", fontSize=11.5, textColor=BLU,
                         spaceBefore=8, spaceAfter=4)
st_cella = ParagraphStyle("c", fontName="Helvetica", fontSize=8.3, leading=10)


def _qual_breve(q):
    q = (q or "").replace("AREA PROF. SALUTE ", "").replace("AREA DEGLI OPERATORI ", "")
    return q.replace("AREA DEGLI ASSISTENTI ", "").replace("AREA DEL PERS. SUPPORTO ", "")


def genera(iscritti, titolo, filtri_txt="", raggruppa=True, nuova_pagina=False,
           colonna_firma=True, mostra_qualifica=True):
    buf = io.BytesIO()
    pagesize = landscape(A4)
    doc = SimpleDocTemplate(buf, pagesize=pagesize, leftMargin=12 * mm, rightMargin=12 * mm,
                            topMargin=12 * mm, bottomMargin=14 * mm,
                            title=titolo, author="Smistamento Calendari")
    larg = pagesize[0] - 24 * mm

    def piede(canvas, d):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(colors.grey)
        canvas.drawString(12 * mm, 8 * mm,
                          f"Smistamento Calendari — generato il {datetime.now():%d/%m/%Y %H:%M}"
                          " — documento riservato, contiene dati personali")
        canvas.drawRightString(pagesize[0] - 12 * mm, 8 * mm, f"Pagina {d.page}")
        canvas.restoreState()

    intest = ["#", "Matricola", "Cognome", "Nome"]
    w = [10 * mm, 20 * mm, 45 * mm, 40 * mm]
    if mostra_qualifica:
        intest.append("Qualifica")
        w.append(48 * mm)
    if not raggruppa:
        intest.append("Reparto / sede")
        w.append(60 * mm)
    intest.append("Consegnato")
    w.append(22 * mm)
    if colonna_firma:
        intest.append("Firma / note")
        w.append(None)
    fissi = sum(x for x in w if x)
    w = [x if x else max(larg - fissi, 25 * mm) for x in w]
    if not colonna_firma:
        scala = larg / sum(w)
        w = [x * scala for x in w]

    def tabella(righe):
        dati = [intest]
        for i, r in enumerate(righe, 1):
            riga = [str(i), r["matricola"], Paragraph(r["cognome"] or "", st_cella),
                    Paragraph(r["nome"] or "", st_cella)]
            if mostra_qualifica:
                riga.append(Paragraph(_qual_breve(r["qualifica"]), st_cella))
            if not raggruppa:
                riga.append(Paragraph(r["sede"] or "", st_cella))
            riga.append("[X] " + (r["consegnato_il"] or "")[:10] if r["consegnato_il"] else "[  ]")
            if colonna_firma:
                riga.append("")
            dati.append(riga)
        t = Table(dati, colWidths=w, repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), BLU),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8.3),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, GRIGIO]),
            ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#b8c2d3")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 1), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 4),
        ]))
        return t

    story = [Paragraph(titolo, st_titolo),
             Paragraph(f"{len(iscritti)} iscritti" + (f" — {filtri_txt}" if filtri_txt else ""), st_sotto)]
    if not iscritti:
        story.append(Paragraph("Nessun iscritto corrisponde ai filtri scelti.", st_cella))
    elif raggruppa:
        primo = True
        for sede, gruppo in groupby(iscritti, key=lambda r: r["sede"] or "—"):
            gruppo = list(gruppo)
            cons = sum(1 for r in gruppo if r["consegnato_il"])
            if nuova_pagina and not primo:
                story.append(PageBreak())
            primo = False
            testa = Paragraph(f"{sede} &nbsp;<font size=8 color='grey'>({len(gruppo)} iscritti,"
                              f" {cons} consegnati)</font>", st_sede)
            if len(gruppo) <= 12:
                story.append(KeepTogether([testa, tabella(gruppo)]))
            else:
                story += [testa, tabella(gruppo)]
            story.append(Spacer(1, 4))
    else:
        story.append(tabella(iscritti))
    doc.build(story, onFirstPage=piede, onLaterPages=piede)
    return buf.getvalue()
