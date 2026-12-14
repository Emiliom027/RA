#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fix definitivo de color en RA para docs/modelo.glb (rostro intacto):
  - Parchea el GLB ya fusionado: añade emissiveFactor = baseColor a TODOS los
    materiales del mapa/panel (los iluminan en WebXR/Scene Viewer/Quick Look
    aunque la iluminación AR sea pobre). El panel pasa a blanco pleno.
  - NO reconstruye la geometría: preserva el layout actual.
"""
import os, struct, json

BASE = r"C:\Users\josee\Nextcloud\Documents\O&M\INTERACCION HUMANO COMPUTADOR\PRACTICA FINAL"
GLB = os.path.join(BASE, "docs", "modelo.glb")

C = dict(cyan=(0, 229, 255), pink=(244, 114, 182), amber=(250, 204, 21),
         violet=(167, 139, 250), green=(52, 211, 153))
def lin(rgb):
    return [round((v / 255.0) ** 2.2, 4) for v in rgb] + [1.0]

EXPECTED = {
    4: lin(C["cyan"]), 5: lin(C["pink"]), 6: lin(C["amber"]),
    7: lin(C["violet"]), 8: lin(C["green"]),
    9: lin(C["amber"]), 10: lin(C["pink"]), 11: lin(C["violet"]), 12: lin(C["green"]),
}

data = bytearray(open(GLB, "rb").read())
assert data[:4] == b"glTF", data[:4]
json_len = struct.unpack("<I", data[12:16])[0]
gltf = json.loads(data[20:20 + json_len])
mats = gltf.get("materials", [])
print("materiales:", len(mats))

for idx, ef in EXPECTED.items():
    if idx < len(mats):
        mats[idx]["emissiveFactor"] = ef
        # fuerza la emisión a color pleno (al menos el baseColor)
        bc = mats[idx].get("pbrMetallicRoughness", {}).get("baseColorFactor")
        if bc:
            mats[idx]["emissiveFactor"] = [max(a, b) for a, b in zip(bc[:3], ef[:3])] + [1.0]
        print(f"mat {idx}: emissiveFactor={mats[idx]['emissiveFactor']}")

# Panel (índice 13): textura visible en RA -> factor blanco y leve emisivo
if len(mats) > 13:
    mats[13].setdefault("pbrMetallicRoughness", {})["baseColorFactor"] = [1.0, 1.0, 1.0, 1.0]
    mats[13]["emissiveFactor"] = [0.25, 0.25, 0.25]
    print("mat 13 (panel): blanco + emissive 0.25")

new_json = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
# Alinear a 4 bytes con espacios (JSON chunk)
while len(new_json) % 4 != 0:
    new_json += b" "
bin_start = 20 + json_len  # inicio del chunk BIN (sin tocar el binario)
new_data = data[:12] + struct.pack("<I", len(new_json)) + b"JSON" + new_json + data[bin_start:]
# Reescribir longitud total
struct.pack_into("<I", new_data, 8, len(new_data))
open(GLB, "wb").write(new_data)
print("GLB parcheado:", len(new_data), "bytes")
