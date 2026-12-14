#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reconstruye docs/modelo.glb ÚNICO (rostro intacto desde _rostro_backup.glb):
  - Rostro en el origen (intacto)
  - Mapa conceptual como ÓRBITA 3D en volumen (NO plano):
      núcleo Tema II + 2 anillos inclinados, 12 nodos en 3D conectados al núcleo,
      cada nodo con su etiqueta de texto (título) en placa frente a +Z
  - Panel del cuadro de información DEBAJO de la órbita, sin solape con nodos
  - Materiales PBR con baseColor + emissiveFactor parcheado (color visible en RA)
Base común en Y=0 (Z=0 en Blender). Un solo link, un solo visor, un solo botón RA.
"""
import os, struct, json, math
import numpy as np
import trimesh
from trimesh.visual import TextureVisuals
from trimesh.visual.material import SimpleMaterial
from PIL import Image, ImageDraw, ImageFont

BASE = r"C:\Users\josee\Nextcloud\Documents\O&M\INTERACCION HUMANO COMPUTADOR\PRACTICA FINAL"
DOCS = os.path.join(BASE, "docs")
OUT = os.path.join(DOCS, "modelo.glb")
FACE_GLB = os.path.join(BASE, "_rostro_backup.glb")
QR_PATH = os.path.join(DOCS, "qr_ihc_tema2.png")

# ── Fuentes ────────────────────────────────────────────────────────────
def font(sz, bold=False):
    name = "arialbd.ttf" if bold else "arial.ttf"
    try:
        return ImageFont.truetype(name, sz)
    except Exception:
        return ImageFont.load_default()

# ── 1. Rostro intacto ──────────────────────────────────────────────────
face = trimesh.load(FACE_GLB)
print("Rostro bounds:", face.bounds.tolist(), "| geoms:", len(face.geometry))

# ── 2. Textura del panel (cuadro de información) ───────────────────────
W, H = 1024, 1400
img = Image.new("RGB", (W, H), (18, 24, 38))
d = ImageDraw.Draw(img)
f_title, f_meta, f_body = font(52, True), font(30), font(34)
f_stu, f_small = font(38, True), font(28)

def text_wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = cur + (" " if cur else "") + w
        if draw.textlength(t, font=fnt) <= max_w:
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

# ── 3. Etiqueta de texto por nodo (placa oscura, borde de color) ───────
def label_texture(text, rgb):
    LW, LH = 512, 150
    im = Image.new("RGB", (LW, LH), (8, 14, 26))
    dd = ImageDraw.Draw(im)
    dd.rounded_rectangle([6, 6, LW - 7, LH - 7], radius=26, outline=rgb, width=7)
    fnt = font(46, True)
    lines = text_wrap(dd, text, fnt, LW - 60)[:2]
    th = len(lines) * 56
    ty = (LH - th) // 2
    for ln in lines:
        tw = dd.textlength(ln, font=fnt)
        dd.text(((LW - tw) / 2, ty), ln, font=fnt, fill=(241, 245, 249))
        ty += 56
    return im

def pbr(name, rgb, metallic=0.1, roughness=0.55):
    return SimpleMaterial(name=name, diffuse=np.array([*rgb, 255], dtype=np.uint8),
                          metallic=metallic, roughness=roughness)

# ── 4. Órbita 3D del mapa conceptual ───────────────────────────────────
C = dict(cyan=(0, 229, 255), pink=(244, 114, 182), amber=(250, 204, 21),
         violet=(167, 139, 250), green=(52, 211, 153))

CENTER = np.array([1.00, 1.84, 0.0])   # núcleo Tema II (elevado: panel + órbita sobre la base)
R1, R2 = 0.46, 0.78                    # radios de anillos (órbitas)

def rot_basis(ax_deg, az_deg):
    """Base (u,v) de un plano inclinado: rota XY por X=ax y luego por Z=az."""
    ax, az = math.radians(ax_deg), math.radians(az_deg)
    u = np.array([math.cos(az), math.sin(az), 0.0])
    v = np.array([-math.sin(az) * math.cos(ax), math.cos(az) * math.cos(ax), math.sin(ax)])
    return u, v

# (nombre, color, etiqueta, anillo(0=núcleo,1,2), ángulo°, radio del nodo)
ITEMS = [
    ("Tema_II",             "cyan",   "Tema II",               0, 0,   0.125),
    ("Cognicion",           "pink",   "Cognición",             1, 45,  0.082),
    ("Interfaces_BCI",      "amber",  "Interfaces BCI",        1, 135, 0.082),
    ("Psicologia",          "violet", "Psicología",            1, 225, 0.082),
    ("Objetivo",            "green",  "Objetivo",              1, 315, 0.082),
    ("Atencion",            "pink",   "Atención",              2, 20,  0.062),
    ("Memoria",             "pink",   "Memoria",               2, 65,  0.062),
    ("EEG_10_20",           "amber",  "EEG 10-20",             2, 110, 0.062),
    ("WebAR",               "amber",  "WebAR",                 2, 155, 0.062),
    ("Privacidad_Mental",   "violet", "Privacidad mental",     2, 200, 0.062),
    ("Extension_Cognicion", "violet", "Extensión cognición",   2, 245, 0.062),
    ("Escultura_3D",        "green",  "Escultura 3D",          2, 290, 0.062),
    ("Entrega_GitHub_QR",   "green",  "Entrega · QR",          2, 335, 0.062),
]
RINGS = {1: (R1, rot_basis(55, 15)), 2: (R2, rot_basis(-32, -12))}

aux = trimesh.Scene()
centers = {}

# Anillos orbitales (toros inclinados siguiendo cada plano)
for ring_id, (R, (u, v)) in RINGS.items():
    torus = trimesh.creation.torus(major_radius=R, minor_radius=0.010,
                                    major_segments=64, minor_segments=10)
    n = np.cross(u, v)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2] = u, v, n
    M[:3, 3] = CENTER
    torus.apply_transform(M)
    torus.visual.material = pbr(f"Orbita_{ring_id}", C["cyan"])
    aux.add_geometry(torus, node_name=f"Orbita_{ring_id}", transform=np.eye(4))

for name, ckey, label, ring, ang, r in ITEMS:
    if ring == 0:
        c = CENTER.copy()
    else:
        R, (u, v) = RINGS[ring]
        a = math.radians(ang)
        c = CENTER + R * (math.cos(a) * u + math.sin(a) * v)
    centers[name] = c
    sph = trimesh.creation.icosphere(subdivisions=3, radius=r)
    sph.apply_translation(c)
    sph.visual.material = pbr("Mat_" + name, C[ckey])
    aux.add_geometry(sph, node_name=name, transform=np.eye(4))

    # Etiqueta legible frente a +Z, justo encima del nodo
    lw = 0.34 if ring == 1 else 0.27
    lh = lw * 150 / 512
    tex = label_texture(label, C[ckey])
    lab = trimesh.creation.box(extents=[lw, lh, 0.006])
    uv = np.zeros((len(lab.vertices), 2))
    zm = lab.vertices[:, 2].max()
    for i, vv in enumerate(lab.vertices):
        if abs(vv[2] - zm) < 1e-9:
            uv[i] = [(vv[0] / lw) + 0.5, (vv[1] / lh) + 0.5]
    lab.visual = TextureVisuals(image=tex, uv=uv)
    lab.apply_translation([c[0], c[1] + r + lh / 2 + 0.015, c[2] + 0.02])
    aux.add_geometry(lab, node_name="Etiqueta_" + name, transform=np.eye(4))

# Enlaces: TODOS los ítems al núcleo (cilindros 3D)
for name, ckey, label, ring, ang, r in ITEMS[1:]:
    rgb = C[ckey]
    mix = tuple(int(v * 0.45 + 255 * 0.55) for v in rgb)
    tube = trimesh.creation.cylinder(radius=0.010, sections=10,
                                      segment=[centers["Tema_II"], centers[name]])
    tube.visual.material = pbr("Link_" + name, mix)
    aux.add_geometry(tube, node_name="Link_" + name, transform=np.eye(4))

print("Mapa bounds:", aux.bounds.tolist())

# ── 5. Panel DEBAJO de la órbita (sin solape) ──────────────────────────
pw, ph = 0.72, 0.98
panel_top = CENTER[1] - 0.82  # debajo de la órbita, con aire
plane = trimesh.creation.box(extents=[pw, ph, 0.012])
uv = np.zeros((len(plane.vertices), 2))
zm = plane.vertices[:, 2].max()
for i, vv in enumerate(plane.vertices):
    if abs(vv[2] - zm) < 1e-9:
        uv[i] = [(vv[0] / pw) + 0.5, (vv[1] / ph) + 0.5]
plane.visual = TextureVisuals(image=img, uv=uv)
cy = panel_top - ph / 2.0
plane.apply_translation([CENTER[0], cy, 0.05])
aux.add_geometry(plane, node_name="Cuadro_Informacion", transform=np.eye(4))

frame = trimesh.creation.box(extents=[pw + 0.03, ph + 0.03, 0.008])
frame.apply_translation([CENTER[0], cy, 0.038])
frame.visual.material = pbr("Marco_Panel", C["cyan"])
aux.add_geometry(frame, node_name="Marco_Panel", transform=np.eye(4))

print("Panel Y:", round(float(cy - ph / 2), 3), "..", round(float(cy + ph / 2), 3))

# ── 6. Fusionar sobre el rostro (origen intacto) ───────────────────────
for node_name in list(aux.graph.nodes_geometry):
    T, geom_name = aux.graph[node_name]
    face.add_geometry(aux.geometry[geom_name], node_name=node_name, transform=T)

face.export(OUT, file_type="glb")
print("Exportado temporal:", OUT, os.path.getsize(OUT), "bytes | geoms:", len(face.geometry))

# ── 7. Parche de color RA: emissiveFactor = color (3 componentes) ──────
COLOR_NODES = {n for n, *_ in ITEMS} | {"Marco_Panel"} | {f"Link_{n}" for n, *_ in ITEMS[1:]}
data = bytearray(open(OUT, "rb").read())
assert data[:4] == b"glTF"
ln = struct.unpack("<I", data[12:16])[0]
j = json.loads(data[20:20 + ln])
mats, meshes, nodes = j["materials"], j["meshes"], j["nodes"]
patched = set()

def set_emissive(mat_idx, rgb, strength=1.0):
    if mat_idx is None or mat_idx in patched:
        return
    patched.add(mat_idx)
    mats[mat_idx]["emissiveFactor"] = [round((v / 255.0) * strength, 4) for v in rgb]

for n in nodes:
    name = n.get("name", "")
    if n.get("mesh") is None:
        continue
    prims = meshes[n["mesh"]]["primitives"]
    base = None
    for p in prims:
        mi = p.get("material")
        if mi is None:
            continue
        m = mats[mi]
        bc = m.get("pbrMetallicRoughness", {}).get("baseColorFactor")
        if name in COLOR_NODES and bc:
            set_emissive(mi, [bc[0] * 255, bc[1] * 255, bc[2] * 255], 1.0)
        elif name.startswith("Etiqueta_"):
            # No pisar colores de nodo: solo blanco si es material exclusivo de etiqueta
            if mi not in patched:
                m["pbrMetallicRoughness"]["baseColorFactor"] = [1.0, 1.0, 1.0, 1.0]
                m["emissiveFactor"] = [0.35, 0.35, 0.35]
                patched.add(mi)
        elif name == "Cuadro_Informacion":
            m["pbrMetallicRoughness"]["baseColorFactor"] = [1.0, 1.0, 1.0, 1.0]
            m["emissiveFactor"] = [0.25, 0.25, 0.25]
            patched.add(mi)

print("materiales parcheados:", sorted(patched))
new_json = json.dumps(j, separators=(",", ":")).encode("utf-8")
while len(new_json) % 4 != 0:
    new_json += b" "
bin_off = 20 + ln
out = data[:12] + struct.pack("<I", len(new_json)) + b"JSON" + new_json + data[bin_off:]
struct.pack_into("<I", out, 8, len(out))
open(OUT, "wb").write(out)
print("GLB final:", OUT, len(out), "bytes")
