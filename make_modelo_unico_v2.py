#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reconstruye docs/modelo.glb ÚNICO con correcciones:
  - Mapa/panel con MATERIALES PBR reales (baseColorFactor) → color visible en RA
    (antes: COLOR_0 sin material → blanco/gris en AR)
  - Layout sin solape: rostro en origen, mapa arriba a la derecha,
    panel del cuadro de información DEBAJO del mapa (no detrás)
  - Base común en Y=0 (Z=0 en Blender)
"""
import os, shutil, subprocess
import numpy as np
import trimesh
from trimesh.visual.material import SimpleMaterial
from PIL import Image, ImageDraw, ImageFont

BASE = r"C:\Users\josee\Nextcloud\Documents\O&M\INTERACCION HUMANO COMPUTADOR\PRACTICA FINAL"
DOCS = os.path.join(BASE, "docs")
OUT = os.path.join(DOCS, "modelo.glb")
QR_PATH = os.path.join(DOCS, "qr_ihc_tema2.png")
BAK = os.path.join(BASE, "_rostro_backup.glb")

# ── 0. Rostro limpio desde Git (commit bbf6934 = antes de fusionar) ────
data = subprocess.check_output(["git", "show", "bbf6934:docs/modelo.glb"], cwd=BASE)
open(BAK, "wb").write(data)
face = trimesh.load(BAK)
print("Rostro bounds:", face.bounds.tolist(), "| geoms:", len(face.geometry))

# ── 1. Textura del cuadro de información ───────────────────────────────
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

# ── 2. Materiales PBR reales para el mapa (color garantizado en RA) ────
def pbr_mat(name, rgb, metallic=0.1, roughness=0.6):
    return SimpleMaterial(name=name, diffuse=np.array([*rgb, 255], dtype=np.uint8),
                          metallic=metallic, roughness=roughness)

C = dict(cyan=(0, 229, 255), pink=(244, 114, 182), amber=(250, 204, 21),
         violet=(167, 139, 250), green=(52, 211, 153))

# Leyenda: (nombre, color, posición, radio) — núcleo primero
NODES = [
    ("Tema_II",             "cyan",   (0.00, 0.55, 0.00), 0.16),
    ("Cognicion",           "pink",   (-0.85, 1.10, 0.00), 0.105),
    ("Interfaces_BCI",      "amber",  (0.85, 1.10, 0.00), 0.105),
    ("Psicologia",          "violet", (-0.85, -0.05, 0.00), 0.105),
    ("Objetivo",            "green",  (0.85, -0.05, 0.00), 0.105),
    ("Atencion",            "pink",   (-1.35, 1.50, 0.00), 0.075),
    ("Memoria",             "pink",   (-1.30, 0.65, 0.00), 0.075),
    ("EEG_10_20",           "amber",  (1.35, 1.50, 0.00), 0.075),
    ("WebAR",               "amber",  (1.30, 0.65, 0.00), 0.075),
    ("Privacidad_Mental",   "violet", (-1.35, -0.50, 0.00), 0.075),
    ("Extension_Cognicion", "violet", (-0.45, -0.65, 0.00), 0.075),
    ("Escultura_3D",        "green",  (1.35, -0.50, 0.00), 0.075),
    ("Entrega_GitHub_QR",   "green",  (0.45, -0.65, 0.00), 0.075),
]

MAP_X = 0.95    # centro del mapa a la derecha del rostro
MAP_S = 0.42    # escala (~1.2 m de ancho)
MAP_TOP = 1.85  # altura superior del mapa (m) — deja espacio al panel debajo
# La base del mapa (Y mínima) queda en MAP_TOP + min_local*MAP_S; el panel va DEBAJO

aux = trimesh.Scene()
centers = {}
local_min_y = min(p[1] for _, _, p, _ in NODES)

def map_pos(p):
    return np.array([MAP_X + p[0] * MAP_S,
                     MAP_TOP - (p[1] - local_min_y) * MAP_S * 0 + (p[1] - 0.55) * MAP_S + 0.55 * MAP_S,
                     0.0])
# Más claro: Y = MAP_TOP - (maxY - y)*MAP_S  → el nodo más alto toca MAP_TOP
max_y = max(p[1] for _, _, p, _ in NODES)
def to_world(p):
    return np.array([MAP_X + p[0] * MAP_S, MAP_TOP - (max_y - p[1]) * MAP_S, 0.0])

for name, ckey, pos, r in NODES:
    m = trimesh.creation.icosphere(subdivisions=3, radius=r * MAP_S)
    c = to_world(pos)
    m.apply_translation(c)
    m.visual.material = pbr_mat("Mat_" + name, C[ckey])
    centers[name] = c
    aux.add_geometry(m, node_name=name, transform=np.eye(4))

for name, ckey, pos, r in NODES[1:]:
    rgb = C[ckey]
    mix = tuple(int(v * 0.45 + 255 * 0.55) for v in rgb)
    tube = trimesh.creation.cylinder(radius=0.012 * MAP_S, sections=10,
                                      segment=[centers["Tema_II"], centers[name]])
    tube.visual.material = pbr_mat("Link_" + name, mix)
    aux.add_geometry(tube, node_name="Link_" + name, transform=np.eye(4))

map_bottom_y = MAP_TOP - (max_y - local_min_y) * MAP_S
print("Mapa Y: arriba", MAP_TOP, "abajo", round(float(map_bottom_y), 3))

# ── 3. Panel DEBAJO del mapa (no detrás): base en Y=0, sin solape ──────
pw, ph = 0.62, 0.85
panel_top = map_bottom_y - 0.08
plane = trimesh.creation.box(extents=[pw, ph, 0.012])
uv = np.zeros((len(plane.vertices), 2))
zmax = plane.vertices[:, 2].max()
for i, v in enumerate(plane.vertices):
    if abs(v[2] - zmax) < 1e-9:
        uv[i] = [(v[0] / pw) + 0.5, (v[1] / ph) + 0.5]
from trimesh.visual import TextureVisuals
plane.visual = TextureVisuals(image=img, uv=uv)
plane_center_y = panel_top - ph / 2.0
plane.apply_translation([MAP_X, plane_center_y, 0.0])  # mismo frente Z=0 que el mapa
aux.add_geometry(plane, node_name="Cuadro_Informacion", transform=np.eye(4))

frame = trimesh.creation.box(extents=[pw + 0.03, ph + 0.03, 0.008])
frame.apply_translation([MAP_X, plane_center_y, -0.012])
frame.visual.material = pbr_mat("Marco_Panel", C["cyan"])
aux.add_geometry(frame, node_name="Marco_Panel", transform=np.eye(4))

print("Aux bounds:", aux.bounds.tolist())
print("Panel Y:", round(float(plane_center_y - ph / 2), 3), "..", round(float(plane_center_y + ph / 2), 3))

# ── 4. Fusionar con el rostro (origen intacto) ─────────────────────────
for node_name in list(aux.graph.nodes_geometry):
    T, geom_name = aux.graph[node_name]
    face.add_geometry(aux.geometry[geom_name], node_name=node_name, transform=T)

print("Fusionado bounds:", face.bounds.tolist())
face.export(OUT, file_type="glb")
print("GLB unico:", OUT, os.path.getsize(OUT), "bytes | geoms:", len(face.geometry))
