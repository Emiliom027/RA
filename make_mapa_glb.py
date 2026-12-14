#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera mapa_conceptual.glb (visible en RA):
  - Nodo central "Tema II" conectado a TODOS los ítems
  - Panel plano con la textura del cuadro de información (estudiante + QR + título)
Medidas en metros. En glTF el eje vertical es Y (arriba); en Blender (Z-up) la
base quedará en Z=0 al importarlo. El panel mira hacia +Y (hacia la cámara).
"""
import os
import numpy as np
import trimesh
from trimesh.visual import ColorVisuals
from PIL import Image, ImageDraw, ImageFont

BASE = r"C:\Users\josee\Nextcloud\Documents\O&M\INTERACCION HUMANO COMPUTADOR\PRACTICA FINAL"
DOCS = os.path.join(BASE, "docs")
OUT = os.path.join(DOCS, "mapa_conceptual.glb")
QR_PATH = os.path.join(DOCS, "qr_ihc_tema2.png")

# ── Textura del cuadro de información ──────────────────────────────────
W, H = 1024, 1400
img = Image.new("RGB", (W, H), (18, 24, 38))
d = ImageDraw.Draw(img)
try:
    f_title = ImageFont.truetype("arialbd.ttf", 52)
    f_meta = ImageFont.truetype("arial.ttf", 30)
    f_body = ImageFont.truetype("arial.ttf", 34)
    f_stu = ImageFont.truetype("arialbd.ttf", 38)
    f_small = ImageFont.truetype("arial.ttf", 28)
except Exception:
    f_title = f_meta = f_body = f_stu = f_small = ImageFont.load_default()

def text_wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = cur + (" " if cur else "") + w
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

d.rounded_rectangle([18, 18, W - 18, H - 18], radius=28, outline=(0, 229, 255), width=6)
x0, y = 64, 70
for ln in text_wrap(d, "Neuro-Córtex BCI: Mente y Máquina en Simbiosis Cognitiva", f_title, W - 2 * x0):
    d.text((x0, y), ln, font=f_title, fill=(241, 245, 249)); y += 62
y += 10
d.text((x0, y), "Casco BCI no invasivo · 11 electrodos sistema 10-20", font=f_meta, fill=(125, 211, 252)); y += 52
body = ("El modelo representa la convergencia entre el procesamiento cognitivo humano "
        "y las interfaces emergentes. La diadema BCI, con once nodos EEG y pistas "
        "luminosas cian, simboliza la lectura de impulsos neuronales en tiempo real.")
for ln in text_wrap(d, body, f_body, W - 2 * x0):
    d.text((x0, y), ln, font=f_body, fill=(203, 213, 225)); y += 46
y += 18
d.line([x0, y, W - x0, y], fill=(100, 116, 139), width=3); y += 26
d.text((x0, y), "Jose Emilio Marte Navarro", font=f_stu, fill=(241, 245, 249)); y += 52
d.text((x0, y), "Matrícula 22-EISM-1-051", font=f_meta, fill=(148, 163, 184)); y += 46
d.text((x0, y), "Interacción Humano-Computadora · Tema II", font=f_small, fill=(148, 163, 184)); y += 64
qr = Image.open(QR_PATH).convert("RGB").resize((300, 300), Image.LANCZOS)
img.paste(qr, ((W - 300) // 2, y))

# ── Datos del mapa (los mismos que el mapa web; todo al núcleo) ────────
C = dict(cyan=(0, 229, 255), pink=(244, 114, 182), amber=(250, 204, 21),
         violet=(167, 139, 250), green=(52, 211, 153))

# glTF Y-up: X = horizontal, Y = vertical (arriba), Z = profundidad (frente +Z)
NODES = [
    ("Tema_II",             C["cyan"],   (0.00, 0.55, 0.00), 0.16),
    ("Cognicion",           C["pink"],   (-0.85, 1.10, 0.00), 0.105),
    ("Interfaces_BCI",      C["amber"],  (0.85, 1.10, 0.00), 0.105),
    ("Psicologia",          C["violet"], (-0.85, -0.05, 0.00), 0.105),
    ("Objetivo",            C["green"],  (0.85, -0.05, 0.00), 0.105),
    ("Atencion",            C["pink"],   (-1.35, 1.50, 0.00), 0.075),
    ("Memoria",             C["pink"],   (-1.30, 0.65, 0.00), 0.075),
    ("EEG_10_20",           C["amber"],  (1.35, 1.50, 0.00), 0.075),
    ("WebAR",               C["amber"],  (1.30, 0.65, 0.00), 0.075),
    ("Privacidad_Mental",   C["violet"], (-1.35, -0.50, 0.00), 0.075),
    ("Extension_Cognicion", C["violet"], (-0.45, -0.65, 0.00), 0.075),
    ("Escultura_3D",        C["green"],  (1.35, -0.50, 0.00), 0.075),
    ("Entrega_GitHub_QR",   C["green"],  (0.45, -0.65, 0.00), 0.075),
]

scene = trimesh.Scene()

def add_sphere(name, center, radius, color, subdiv=3):
    m = trimesh.creation.icosphere(subdivisions=subdiv, radius=radius)
    m.apply_translation(center)
    rgba = np.array([*color, 255], dtype=np.uint8)
    m.visual = ColorVisuals(m, face_colors=np.tile(rgba, (len(m.faces), 1)))
    scene.add_geometry(m, node_name=name, transform=np.eye(4))
    return np.array(center, float)

def add_link(name, a, b, radius, color):
    # cilindro recto entre dos puntos (segmento)
    tube = trimesh.creation.cylinder(radius=radius, sections=10, segment=[a, b])
    rgba = np.array([*color, 255], dtype=np.uint8)
    tube.visual = ColorVisuals(tube, face_colors=np.tile(rgba, (len(tube.faces), 1)))
    scene.add_geometry(tube, node_name=name, transform=np.eye(4))

centers = {}
for name, color, pos, r in NODES:
    centers[name] = add_sphere(name, pos, r, color)

for name, color, pos, r in NODES[1:]:
    mix = tuple(int(v * 0.45 + 255 * 0.55) for v in color)
    add_link("Link_" + name, centers["Tema_II"], centers[name], 0.012, mix)

# ── Panel del cuadro de información (mira hacia el frente, +Z) ─────────
# Plano en el plano XY (ancho X, alto Y), apoyado en Y=0 (base del modelo).
pw, ph = 0.72, 0.98
plane = trimesh.creation.box(extents=[pw, ph, 0.012])
# UVs de la cara frontal (+Z): textura completa
uv = np.zeros((len(plane.vertices), 2))
zmax = plane.vertices[:, 2].max()
for i, v in enumerate(plane.vertices):
    if abs(v[2] - zmax) < 1e-9:
        uv[i] = [(v[0] / pw) + 0.5, (v[1] / ph) + 0.5]
plane.visual = trimesh.visual.TextureVisuals(image=img, uv=uv)
plane.apply_translation([0, ph / 2.0, -0.42])  # base en Y=0, detrás del núcleo
scene.add_geometry(plane, node_name="Cuadro_Informacion", transform=np.eye(4))

# Marco cian detrás del panel
frame = trimesh.creation.box(extents=[pw + 0.03, ph + 0.03, 0.008])
frame.apply_translation([0, ph / 2.0, -0.432])
rgba = np.array([0, 229, 255, 255], dtype=np.uint8)
frame.visual = ColorVisuals(frame, face_colors=np.tile(rgba, (len(frame.faces), 1)))
scene.add_geometry(frame, node_name="Marco_Panel", transform=np.eye(4))

scene.export(OUT, file_type="glb")
print("GLB:", OUT, os.path.getsize(OUT), "bytes")
print("Geometrías:", len(scene.geometry))
