# -*- coding: utf-8 -*-
import os
import sys
import subprocess

try:
    import qrcode
    from PIL import Image, ImageDraw, ImageFont
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
except ImportError:
    print("Installing missing libraries...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "qrcode[pil]", "Pillow", "reportlab"])
    import qrcode
    from PIL import Image, ImageDraw, ImageFont
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter

# 1. Generate QR Code
# Placeholder URL - User will provide actual URL later
url = "https://example-ihc-model.vercel.app"
qr = qrcode.QRCode(
    version=1,
    error_correction=qrcode.constants.ERROR_CORRECT_L,
    box_size=10,
    border=4,
)
qr.add_data(url)
qr.make(fit=True)

qr_img = qr.make_image(fill_color="black", back_color="white").convert('RGB')
qr_path = "C:\\Users\\josee\\Nextcloud\\Documents\\O&M\\INTERACCION HUMANO COMPUTADOR\\PRACTICA FINAL\\proyecto-ihc-ra\\qr_ihc_tema2.png"
qr_img.save(qr_path)
print(f"QR saved to {qr_path}")

# 2. Generate PDF and PNG Ficha
output_pdf = "C:\\Users\\josee\\Nextcloud\\Documents\\O&M\\INTERACCION HUMANO COMPUTADOR\\PRACTICA FINAL\\proyecto-ihc-ra\\ficha_entrega_ihc.pdf"
output_png = "C:\\Users\\josee\\Nextcloud\\Documents\\O&M\\INTERACCION HUMANO COMPUTADOR\\PRACTICA FINAL\\proyecto-ihc-ra\\ficha_entrega_ihc.png"

# Data
title = "INTERACCION HUMANO COMPUTADOR (Practica Final)"
subtitle = "TEMA II: Aspectos Psicológicos de la IHC E Interfaces Emergentes"
nombre = "NOMBRE:      Jose Emilio Marte Navarro"
matricula = "MATRICULA:   22-EISM-1-051"
model_title = "NEURO-CÓRTEX: Interfaz Cerebro-Computadora y el Futuro de la Cognición Aumentada"
explanation = (
    "Este busto minimalista representa la convergencia entre la mente humana y las interfaces emergentes. "
    "Equipado con una diadema BCI no invasiva, el modelo simboliza la decodificación de impulsos cognitivos "
    "en tiempo real. Los nodos emisivos y las líneas de luz ilustran cómo la tecnología puede leer e interpretar "
    "la actividad cerebral, abriendo debates psicológicos fundamentales sobre la privacidad mental, la extensión "
    "de la cognición humana y la simbiosis entre el usuario y la máquina en el marco de la Interacción Humano-Computadora."
)

# Create PDF using reportlab
c = canvas.Canvas(output_pdf, pagesize=letter)
width, height = letter

# Draw text
c.setFont("Helvetica-Bold", 16)
c.drawCentredString(width/2, height - 60, title)

c.setFont("Helvetica-Bold", 12)
c.drawCentredString(width/2, height - 85, subtitle)

c.setFont("Helvetica", 12)
c.drawString(60, height - 130, nombre)
c.drawString(60, height - 150, matricula)

c.setFont("Helvetica-Bold", 14)
# Split title if too long
c.drawCentredString(width/2, height - 200, model_title)

c.setFont("Helvetica", 11)
# Simple text wrapping for explanation
text_obj = c.beginText(60, height - 240)
text_obj.setFont("Helvetica", 11)
max_width = width - 120
words = explanation.split()
line = ""
for word in words:
    if c.stringWidth(line + word, "Helvetica", 11) < max_width:
        line += word + " "
    else:
        text_obj.textLine(line)
        line = word + " "
text_obj.textLine(line)
c.drawText(text_obj)

# Draw QR Code
qr_img_pdf = qr_path
c.drawImage(qr_img_pdf, width/2 - 100, 100, width=200, height=200)

c.save()
print(f"PDF saved to {output_pdf}")

# Create PNG (simulated using PIL)
img_width, img_height = 1240, 1754 # A4 at 150dpi
img = Image.new('RGB', (img_width, img_height), color='white')
d = ImageDraw.Draw(img)

try:
    font_bold = ImageFont.truetype("arialbd.ttf", 32)
    font_reg = ImageFont.truetype("arial.ttf", 24)
    font_small = ImageFont.truetype("arial.ttf", 20)
except:
    font_bold = ImageFont.load_default()
    font_reg = ImageFont.load_default()
    font_small = ImageFont.load_default()

d.text((img_width/2, 100), title, fill='black', font=font_bold, anchor="mm")
d.text((img_width/2, 150), subtitle, fill='black', font=font_reg, anchor="mm")
d.text((100, 220), nombre, fill='black', font=font_reg)
d.text((100, 260), matricula, fill='black', font=font_reg)
d.text((img_width/2, 340), model_title, fill='black', font=font_bold, anchor="mm")

# Explanation text wrap
y_text = 400
for line in [explanation[i:i+80] for i in range(0, len(explanation), 80)]:
    d.text((100, y_text), line, fill='black', font=font_small)
    y_text += 30

# Paste QR
qr_img_pil = qr_img.resize((300, 300))
img.paste(qr_img_pil, (int(img_width/2 - 150), img_height - 450))

img.save(output_png)
print(f"PNG saved to {output_png}")