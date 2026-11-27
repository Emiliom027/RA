import json
import socket

def call_blender_mcp(code):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(10)
            s.connect(('localhost', 9876))
            request = {
                'type': 'execute_code',
                'params': {'code': code}
            }
            s.sendall(json.dumps(request).encode('utf-8'))
            
            buf = b''
            while True:
                chunk = s.recv(8192)
                if not chunk:
                    break
                buf += chunk
                try:
                    resp = json.loads(buf.decode('utf-8'))
                    break
                except json.JSONDecodeError:
                    continue
            print(json.dumps(resp, indent=2))
    except Exception as e:
        print(f'Error: {e}')

code = r"""
import bpy
import bmesh
import math

# 1. Limpiar escena
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# 2. Crear Busto Realista (Maniquí)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0)
bust = bpy.context.active_object
bust.name = "Busto_Maniqui"

# Deformación anatómica básica
bm = bmesh.new()
bm.from_mesh(bust.data)
for v in bm.verts:
    # Escala para forma de cabeza
    v.co.x *= 0.75
    v.co.z *= 1.15
    # Volumen occipital (atrás)
    if v.co.y < 0:
        v.co.x *= (1.0 + abs(v.co.y)*0.2)
    # Mandíbula y mentón
    if v.co.z < 0 and v.co.y > 0:
        v.co.x *= (1.0 - abs(v.co.z)*0.3)
        v.co.y += 0.05
bm.to_mesh(bust.data)
bm.free()

# Cuello y hombros (pedestal)
bpy.ops.mesh.primitive_cylinder_add(radius=0.4, depth=1.2, location=(0, 0, -1.0))
neck = bpy.context.active_object
neck.name = "Pedestal_Cuello"

# Unir y aplicar Shade Smooth
bpy.ops.object.select_all(action='DESELECT')
bust.select_set(True)
neck.select_set(True)
bpy.context.view_layer.objects.active = bust
bpy.ops.object.join()
bpy.ops.object.shade_smooth()

# Ajustar escala final a ~35cm y origen en base
bpy.context.object.dimensions = (0.25, 0.25, 0.35)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
# Mover para que la base esté en Z=0
bbox = [v.co for v in bust.data.verts]
min_z = min(v.z for v in bbox)
bust.location.z -= min_z
bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)

# 3. Casco / Diadema (Arco Frontal y Superior)
bpy.ops.mesh.primitive_torus_add(major_radius=0.12, minor_radius=0.01, location=(0,0,0.25))
headband = bpy.context.active_object
headband.name = "BCI_Casco"
# Shrinkwrap
sw = headband.modifiers.new(name="Shrink", type='SHRINKWRAP')
sw.target = bust
sw.offset = 0.005
# Solidify
sol = headband.modifiers.new(name="Solid", type='SOLIDIFY')
sol.thickness = 0.01
# Bevel
bev = headband.modifiers.new(name="Bevel", type='BEVEL')
bev.width = 0.002

# 4. Sensores y Vías (7 Nodos)
sensor_data = [
    ("Fp1", (0.05, 0.1, 0.28)), ("Fp2", (-0.05, 0.1, 0.28)),
    ("T3", (0.09, 0.0, 0.22)), ("T4", (-0.09, 0.0, 0.22)),
    ("C3", (0.06, -0.05, 0.32)), ("C4", (-0.06, -0.05, 0.32)),
    ("Pz", (0, -0.08, 0.34))
]
for name, loc in sensor_data:
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.008, location=loc)
    s = bpy.context.active_object
    s.name = f"Sensor_{name}"
    # Orientar normal (aproximado)
    s.rotation_euler = (math.atan2(loc[1], loc[2]), 0, -math.atan2(loc[0], loc[1]))

# 5. Halo superior
bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.002, location=(0,0,0.38))
halo1 = bpy.context.active_object
halo1.rotation_euler.x = math.radians(5)
bpy.ops.mesh.primitive_torus_add(major_radius=0.05, minor_radius=0.002, location=(0,0,0.39))
halo2 = bpy.context.active_object
halo2.rotation_euler.x = math.radians(-5)

# 6. Materiales
def setup_mat(name, color, emit=0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Roughness'].default_value = 0.35
    if emit > 0:
        bsdf.inputs['Emission Strength'].default_value = emit
        bsdf.inputs['Emission Color'].default_value = (0, 0.89, 1, 1)
    return mat

m1 = setup_mat("Mat_Busto_Porcelana", (0.9, 0.92, 0.94, 1))
m2 = setup_mat("Mat_Casco_FibraNegra", (0.02, 0.02, 0.03, 1))
m3 = setup_mat("Mat_Nodos_CianEmisivo", (0, 0.8, 1, 1), emit=4.5)

bust.data.materials.append(m1)
headband.data.materials.append(m2)
for o in bpy.data.objects:
    if "Sensor" in o.name or "Torus" in o.name:
        o.data.materials.append(m3)

# Exportar
path = r"C:\Users\josee\Nextcloud\Documents\O&M\INTERACCION HUMANO COMPUTADOR\PRACTICA FINAL\proyecto-ihc-ra\modelo.glb"
bpy.ops.export_scene.gltf(filepath=path, export_format='GLB')
print(f"Exportado: {path}")
"""

call_blender_mcp(code)
