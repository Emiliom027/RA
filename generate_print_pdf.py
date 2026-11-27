#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera ficha técnica lista para imprimir (modo blanco/light)
Tamaño: ~18.5 x 12.5 cm (ajustable al contenido)
Papel: Carta (8.5 x 11")
"""
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import cm, mm, inch
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PIL import Image
import qrcode

# ─── Configuración ──────────────────────────────────────────────────────
PAGE_W, PAGE_H = letter  # 612 x 792 pt (8.5 x 11 in)
MARGIN = 0.8 * cm
CONTENT_W = PAGE_W - 2 * MARGIN

# Colores modo impresión (light)
WHITE = HexColor("#FFFFFF")
DARK = HexColor("#0B1220")
MID = HexColor("#334155")
ACCENT = HexColor("#0066CC")
ACCENT_LIGHT = HexColor("#E0F2FE")
BORDER = HexColor("#E2E8F0")
QR_BORDER = HexColor("#0B1220")

# Rutas
BASE = r"C:\Users\josee\Nextcloud\Documents\O&M\INTERACCION HUMANO COMPUTADOR\PRACTICA FINAL"
QR_PATH = os.path.join(BASE, "proyecto-ihc-ra", "qr_ihc_tema2.png")
OUT_PDF = os.path.join(BASE, "proyecto-ihc-ra", "ficha_entrega_ihc_print.pdf")
OUT_PNG = os.path.join(BASE, "proyecto-ihc-ra", "ficha_entrega_ihc_print.png")

# Datos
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

# ─── Funciones auxiliares ──────────────────────────────────────────────
def wrap_text(c, text, font, size, max_w):
    """Devuelve lista de líneas ajustadas."""
    c.setFont(font, size)
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = cur + (" " if cur else "") + w
        if c.stringWidth(test, font, size) <= max_w:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_qr(c, x, y, size_cm):
    """Dibuja QR con borde."""
    qr_img = ImageReader(QR_PATH)
    s = size_cm * cm
    c.setStrokeColor(QR_BORDER)
    c.setLineWidth(2)
    c.roundRect(x - 2, y - 2, s + 4, s + 4, 3, stroke=1, fill=0)
    c.drawImage(qr_img, x, y, width=s, height=s, preserveAspectRatio=True)

# ─── Generar PDF ───────────────────────────────────────────────────────
c = canvas.Canvas(OUT_PDF, pagesize=letter)

# Fondo blanco
c.setFillColor(WHITE)
c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)

# Área de contenido centrada verticalmente
y = PAGE_H - MARGIN

# ── Badge ──────────────────────────────────────────────────────────────
c.setFillColor(ACCENT_LIGHT)
c.setStrokeColor(ACCENT)
c.setLineWidth(1.5)
badge_h = 14
badge_text = BADGE
c.setFont("Helvetica-Bold", 7)
tw = c.stringWidth(badge_text, "Helvetica-Bold", 7)
bx = (PAGE_W - tw) / 2 - 10
by = y - badge_h
c.roundRect(bx, by, tw + 20, badge_h, 4, fill=1, stroke=1)
c.setFillColor(ACCENT)
c.drawCentredString(PAGE_W / 2, by + 3, badge_text)
y = by - 8

# ── Título principal ───────────────────────────────────────────────────
c.setFont("Helvetica-Bold", 18)
c.setFillColor(DARK)
lines = wrap_text(c, SUBTITLE, "Helvetica-Bold", 18, CONTENT_W)
for ln in lines:
    c.drawCentredString(PAGE_W / 2, y, ln)
    y -= 22

# ── Subtítulo / título del modelo ──────────────────────────────────────
c.setFont("Helvetica", 11)
c.setFillColor(MID)
c.drawCentredString(PAGE_W / 2, y, TITLE)
y -= 18

# ── Meta ───────────────────────────────────────────────────────────────
c.setFont("Helvetica", 8)
c.setFillColor(MID)
c.drawCentredString(PAGE_W / 2, y, META)
y -= 16

# ── Línea separadora ───────────────────────────────────────────────────
c.setStrokeColor(BORDER)
c.setLineWidth(0.8)
c.line(MARGIN + 2*cm, y, PAGE_W - MARGIN - 2*cm, y)
y -= 14

# ── Cuerpo ─────────────────────────────────────────────────────────────
c.setFont("Helvetica", 9.5)
c.setFillColor(DARK)
body_lines = wrap_text(c, BODY, "Helvetica", 9.5, CONTENT_W - 1*cm)
for ln in body_lines:
    c.drawCentredString(PAGE_W / 2, y, ln)
    y -= 13

# ── Estudiante ─────────────────────────────────────────────────────────
y -= 6
c.setFont("Helvetica-Bold", 10)
c.setFillColor(DARK)
c.drawCentredString(PAGE_W / 2, y, STUDENT)
y -= 13
c.setFont("Helvetica", 9)
c.setFillColor(MID)
c.drawCentredString(PAGE_W / 2, y, f"Matrícula: {MATRICULA}")
y -= 18

# ── QR Code centrado ───────────────────────────────────────────────────
qr_size = 4.5  # cm
qr_x = (PAGE_W - qr_size * cm) / 2
qr_y = y - qr_size * cm
draw_qr(c, qr_x, qr_y, qr_size)
y = qr_y - 8

# ── Pie opcional ───────────────────────────────────────────────────────
c.setFont("Helvetica", 6)
c.setFillColor(MID)
c.drawCentredString(PAGE_W / 2, y, "Escanea con tu móvil para ver en Realidad Aumentada")

c.showPage()
c.save()
print(f"PDF generado: {OUT_PDF}")

# ─── Generar PNG para vista previa ─────────────────────────────────────
import fitz
doc = fitz.open(OUT_PDF)
page = doc[0]
pix = page.get_pixmap(dpi=300)
pix.save(OUT_PNG)
print(f"PNG generado: {OUT_PNG}")