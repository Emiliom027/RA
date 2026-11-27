import socket
import json
import sys

code = """
import bpy

def mat(name, color, metallic=0.0, rough=0.5, emis=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if emis:
        b.inputs["Emission Color"].default_value = (*emis, 1)
        b.inputs["Emission Strength"].default_value = 4.0
    return m

m_bust = mat("Ceramica_Blanca", (0.92, 0.92, 0.90), 0.0, 0.55)
m_tech = mat("Negro_Tecnico", (0.02, 0.02, 0.02), 0.3, 0.6)
m_cyan = mat("Cian_Emisivo", (0.0, 0.8, 1.0), 0.0, 0.2, emis=(0.0, 0.8, 1.0))

o = bpy.data.objects["Busto_BCI_Base"]
o.data.materials.clear()
o.data.materials.append(m_bust)

o = bpy.data.objects["BCI_Diadema"]
o.data.materials.clear()
o.data.materials.append(m_tech)

for n in ["BCI_Halo", "BCI_Lineas_Cognitivas"]:
    o = bpy.data.objects[n]
    o.data.materials.clear()
    o.data.materials.append(m_cyan)

for i in range(1, 6):
    o = bpy.data.objects[f"BCI_Sensor_{i}"]
    o.data.materials.clear()
    o.data.materials.append(m_cyan)

print("MATERIALS_OK")
"""

try:
    with socket.create_connection(("localhost", 9876), timeout=60) as s:
        s.sendall(json.dumps({"type": "execute_code", "params": {"code": code}}).encode("utf-8"))
        buf = b""
        while True:
            chunk = s.recv(8192)
            if not chunk:
                break
            buf += chunk
            try:
                resp = json.loads(buf.decode("utf-8"))
                break
            except json.JSONDecodeError:
                continue
        print(resp)
except Exception as e:
    print(f"Error: {e}", file=sys.stderr)