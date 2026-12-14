#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fusiona en UN solo docs/modelo.glb:
  1. Rostro (docs/modelo.glb actual, intacto, centrado y apoyado)
  2. Mapa conceptual 3D (núcleo Tema II + 12 ítems conectados)
  3. Cuadro de información (panel con textura: estudiante + QR + título)

Layout (glTF Y-up, metros, base en Y=0):
  - Rostro: en el origen (0.377 x 0.393 x 0.228 m, Y 0..0.393)
  - Mapa: a la derecha, en plano XZ~XY, a ~0.85 m del eje, ~1.0 m de ancho
    Todos los ítems conectados directamente al núcleo.
  - Panel: detrás del mapa (~0.28 m detrás), mirando al frente (+Z)
Único link, único visor, único botón RA.
"""
import os
import numpy as np
import trimesh
from trimesh.visual import ColorVisuals
from PIL import Image, ImageDraw, ImageFont

BASE = r"C:\Users\josee\Nextcloud\Documents\O&M\INTERACCION HUMANO COMPUTADOR\PRACTICA FINAL"
DOCS = os.path.join(BASE, "docs")
OUT = os.path.join(DOCS, "modelo.glb")
QR_PATH = os.path.join(DOCS, "qr_ihc_tema2.png")
BAK = os.path.join(BASE, "_modelo_rostro_backup.glb")

# ── 1. Textura del cuadro de información (panel 3D) ────────────────────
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
body_txt = ("El modelo representa la convergencia entre el procesamiento cognitivo humano "
            "y las interfaces emergentes. La diadema BCI, con once nodos EEG y pistas "
            "luminosas cian, simboliza la lectura de impulsos neuronales en tiempo real.")
for ln in text_wrap(d, body_txt, f_body, W - 2 * x0):
    d.text((x0, y), ln, font=f_body, fill=(203, 213, 225)); y += 46
y += 18
d.line([x0, y, W - x0, y], fill=(100, 116, 139), width=3); y += 26
d.text((x0, y), "Jose Emilio Marte Navarro", font=f_stu, fill=(241, 245, 249)); y += 52
d.text((x0, y), "Matrícula 22-EISM-1-051", font=f_meta, fill=(148, 163, 184)); y += 46
d.text((x0, y), "Interacción Humano-Computadora · Tema II", font=f_small, fill=(148, 163, 184)); y += 64
qr = Image.open(QR_PATH).convert("RGB").resize((300, 300), Image.LANCZOS)
img.paste(qr, ((W - 300) // 2, y))

# ── 2. Cargar escena del rostro (respaldo antes de sobrescribir) ───────
if os.path.exists(OUT) and not os.path.exists(BAK):
    import shutil
    shutil.copy2(OUT, BAK)
    print("Respaldo del rostro:", BAK)

face = trimesh.load(OUT)  # Scene
print("Rostro bounds:", face.bounds.tolist())

# ── 3. Construir mapa + panel en una escena auxiliar ───────────────────
C = dict(cyan=(0, 229, 255), pink=(244, 114, 182), amber=(250, 204, 21),
         violet=(167, 139, 250), green=(52, 211, 153))
MAP_X = 0.92   # mapa a la derecha del rostro
MAP_S = 0.62   # escala del mapa (~1.75 m de ancho -> ~1.08 m)
MAP_Y = 0.46   # elevación: el mapa va de Y=-0.45.. a Y=0.. (base en Y=0)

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

aux = trimesh.Scene()

def add_sphere(name, center, radius, color, subdiv=3):
    m = trimesh.creation.icosphere(subdivisions=subdiv, radius=radius)
    c = np.array(center, float) * MAP_S + np.array([MAP_X, MAP_Y, 0.0])
    m.apply_translation(c)
    rgba = np.array([*color, 255], dtype=np.uint8)
    m.visual = ColorVisuals(m, face_colors=np.tile(rgba, (len(m.faces), 1)))
    aux.add_geometry(m, node_name=name, transform=np.eye(4))
    return c

def add_link(name, a, b, radius, color):
    tube = trimesh.creation.cylinder(radius=radius * MAP_S, sections=10, segment=[a, b])
    rgba = np.array([*color, 255], dtype=np.uint8)
    tube.visual = ColorVisuals(tube, face_colors=np.tile(rgba, (len(tube.faces), 1)))
    aux.add_geometry(tube, node_name=name, transform=np.eye(4))

centers = {}
for name, color, pos, r in NODES:
    centers[name] = add_sphere(name, pos, r * MAP_S, color)

for name, color, pos, r in NODES[1:]:
    mix = tuple(int(v * 0.45 + 255 * 0.55) for v in color)
    add_link("Link_" + name, centers["Tema_II"], centers[name], 0.012, mix)

# Panel del cuadro de información: detrás del núcleo, mirando al frente (+Z)
pw, ph = 0.72 * MAP_S / MAP_S, 0.98  # dimensiones finales (m)
pw, ph = 0.55, 0.75
plane = trimesh.creation.box(extents=[pw, ph, 0.012])
uv = np.zeros((len(plane.vertices), 2))
zmax = plane.vertices[:, 2].max()
for i, v in enumerate(plane.vertices):
    if abs(v[2] - zmax) < 1e-9:
        uv[i] = [(v[0] / pw) + 0.5, (v[1] / ph) + 0.5]
plane.visual = trimesh.visual.TextureVisuals(image=img, uv=uv)
plane.apply_translation([MAP_X, ph / 2.0 + MAP_Y, -0.30])
aux.add_geometry(plane, node_name="Cuadro_Informacion", transform=np.eye(4))

frame = trimesh.creation.box(extents=[pw + 0.03, ph + 0.03, 0.008])
frame.apply_translation([MAP_X, ph / 2.0 + MAP_Y, -0.312])
rgba = np.array([0, 229, 255, 255], dtype=np.uint8)
frame.visual = ColorVisuals(frame, face_colors=np.tile(rgba, (len(frame.faces), 1)))
aux.add_geometry(frame, node_name="Marco_Panel", transform=np.eye(4))

print("Auxiliar (mapa) bounds:", aux.bounds.tolist())

# ── 4. Fusionar: rostro intacto + mapa/panel a la derecha ──────────────
for node_name in list(aux.graph.nodes_geometry):
    T, geom_name = aux.graph[node_name]
    geom = aux.geometry[geom_name]
    face.add_geometry(geom, node_name=node_name, transform=T)

print("Fusionado bounds:", face.bounds.tolist())
face.export(OUT, file_type="glb")
print("GLB único:", OUT, os.path.getsize(OUT), "bytes")
print("Geometrías totales:", len(face.geometry))
