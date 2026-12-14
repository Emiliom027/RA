#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenera QR y ficha técnica apuntando al mapa conceptual 3D."""
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import qrcode

PAGE_W, PAGE_H = letter
MARGIN = 0.8 * cm
CONTENT_W = PAGE_W - 2 * MARGIN

WHITE = HexColor("#FFFFFF")
DARK = HexColor("#0B1220")
MID = HexColor("#334155")
ACCENT = HexColor("#0066CC")
ACCENT_LIGHT = HexColor("#E0F2FE")
BORDER = HexColor("#E2E8F0")
QR_BORDER = HexColor("#0B1220")

BASE = r"C:\Users\josee\Nextcloud\Documents\O&M\INTERACCION HUMANO COMPUTADOR\PRACTICA FINAL"
DOCS = os.path.join(BASE, "docs")
QR_URL = "https://emiliom027.github.io/RA/mapa-conceptual.html"
QR_PATH = os.path.join(DOCS, "qr_ihc_tema2.png")
OUT_PDF = os.path.join(DOCS, "ficha_entrega_ihc_print.pdf")
OUT_PNG = os.path.join(DOCS, "ficha_entrega_ihc_print.png")

TITLE = "Neuro-Córtex BCI"
SUBTITLE = "Mente y Máquina en Simbiosis Cognitiva"
BADGE = "IHC · Tema II · Interfaces Emergentes"
META = "Busto escultórico · Casco BCI no invasivo · 11 electrodos sistema 10-20"
BODY = (
    "El modelo representa la convergencia entre el procesamiento cognitivo humano "
    "y las interfaces emergentes. La diadema BCI, con once nodos EEG y pistas "
    "luminosas cian, simboliza la lectura de impulsos neuronales en tiempo real "
    "y plantea los debates psicológicos del Tema II: privacidad mental, extensión "
    "de la cognición y simbiosis usuario-máquina."
)
STUDENT = "Jose Emilio Marte Navarro"
MATRICULA = "22-EISM-1-051"

def wrap_text(c, text, font, size, max_w):
    c.setFont(font, size)
    lines, cur = [], ""
    for w in text.split():
        test = cur + (" " if cur else "") + w
        if c.stringWidth(test, font, size) <= max_w:
            cur = test
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

# 1. QR con URL final del mapa
qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=10, border=4)
qr.add_data(QR_URL); qr.make(fit=True)
qr.make_image(fill_color="black", back_color="white").convert('RGB').save(QR_PATH)
print(f"QR actualizado -> {QR_URL}")

# 2. PDF ficha (modo blanco)
c = canvas.Canvas(OUT_PDF, pagesize=letter)
c.setFillColor(WHITE); c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
y = PAGE_H - MARGIN
c.setFillColor(ACCENT_LIGHT); c.setStrokeColor(ACCENT); c.setLineWidth(1.5)
c.setFont("Helvetica-Bold", 7)
tw = c.stringWidth(BADGE, "Helvetica-Bold", 7)
bx = (PAGE_W - tw) / 2 - 10; by = y - 14
c.roundRect(bx, by, tw + 20, 14, 4, fill=1, stroke=1)
c.setFillColor(ACCENT); c.drawCentredString(PAGE_W / 2, by + 3, BADGE)
y = by - 8
c.setFont("Helvetica-Bold", 18); c.setFillColor(DARK)
for ln in wrap_text(c, SUBTITLE, "Helvetica-Bold", 18, CONTENT_W):
    c.drawCentredString(PAGE_W / 2, y, ln); y -= 22
c.setFont("Helvetica", 11); c.setFillColor(MID)
c.drawCentredString(PAGE_W / 2, y, TITLE); y -= 18
c.setFont("Helvetica", 8); c.setFillColor(MID)
c.drawCentredString(PAGE_W / 2, y, META); y -= 16
c.setStrokeColor(BORDER); c.setLineWidth(0.8)
c.line(MARGIN + 2*cm, y, PAGE_W - MARGIN - 2*cm, y); y -= 14
c.setFont("Helvetica", 9.5); c.setFillColor(DARK)
for ln in wrap_text(c, BODY, "Helvetica", 9.5, CONTENT_W - 1*cm):
    c.drawCentredString(PAGE_W / 2, y, ln); y -= 13
y -= 6
c.setFont("Helvetica-Bold", 10); c.setFillColor(DARK)
c.drawCentredString(PAGE_W / 2, y, STUDENT); y -= 13
c.setFont("Helvetica", 9); c.setFillColor(MID)
c.drawCentredString(PAGE_W / 2, y, f"Matrícula: {MATRICULA}"); y -= 18
qr_size = 4.5; s = qr_size * cm
qr_x = (PAGE_W - s) / 2; qr_y = y - s
c.setStrokeColor(QR_BORDER); c.setLineWidth(2)
c.roundRect(qr_x - 2, qr_y - 2, s + 4, s + 4, 3, stroke=1, fill=0)
c.drawImage(ImageReader(QR_PATH), qr_x, qr_y, width=s, height=s, preserveAspectRatio=True)
y = qr_y - 8
c.setFont("Helvetica", 6); c.setFillColor(MID)
c.drawCentredString(PAGE_W / 2, y, "Escanea con tu móvil para ver el mapa conceptual 3D")
c.showPage(); c.save()
print(f"PDF generado: {OUT_PDF}")

import fitz
doc = fitz.open(OUT_PDF)
doc[0].get_pixmap(dpi=300).save(OUT_PNG)
print(f"PNG generado: {OUT_PNG}")