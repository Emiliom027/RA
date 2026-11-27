import json
import socket

def call_blender_mcp(code):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(120)
            s.connect(('localhost', 9876))
            request = {
                'type': 'execute_code',
                'params': {'code': code}
            }
            s.sendall(json.dumps(request).encode('utf-8'))
            
            # Receive response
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

code = """
import bpy
import math

# Clear
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for block in (bpy.data.meshes, bpy.data.materials, bpy.data.curves):
    for b in list(block):
        if b.users == 0:
            block.remove(b)

# 1. Busto: esfera deformada
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0)
bust = bpy.context.active_object
bust.name = "Busto_BCI"
bust.scale = (0.05, 0.058, 0.075)
bust.location = (0, 0, 0.175)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# Cuello
bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=0.06, location=(0, 0, 0.07))
neck = bpy.context.active_object

# Unir
bpy.ops.object.select_all(action='DESELECT')
bust.select_set(True)
neck.select_set(True)
bpy.context.view_layer.objects.active = bust
bpy.ops.object.join()
bpy.ops.object.shade_smooth()

# 2. Casco
bpy.ops.mesh.primitive_torus_add(major_radius=0.095, minor_radius=0.008, location=(0, 0, 0.2))
band = bpy.context.active_object
band.name = "BCI_Casco"
band.scale = (0.85, 1.0, 0.6)

# 3. Sensores
sensor_positions = [
    (-0.045, 0.075, 0.105), (0.045, 0.075, 0.105),
    (-0.095, 0.0, 0.05), (0.095, 0.0, 0.05),
    (-0.055, 0.0, 0.135), (0.055, 0.0, 0.135),
    (0.0, -0.045, 0.085)
]

for i, pos in enumerate(sensor_positions):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.01, location=pos)
    sensor = bpy.context.active_object
    sensor.name = f"Sensor_{i+1}"

# 4. Halo
bpy.ops.mesh.primitive_torus_add(major_radius=0.055, minor_radius=0.0015, location=(0, 0, 0.28))
halo1 = bpy.context.active_object
halo1.rotation_euler.x = math.radians(5)

bpy.ops.mesh.primitive_torus_add(major_radius=0.062, minor_radius=0.0015, location=(0, 0, 0.29))
halo2 = bpy.context.active_object
halo2.rotation_euler.x = math.radians(-5)

# 5. Materiales
def mat(name, color, metallic=0, rough=0.5, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = 4.5
    return m

m1 = mat("Porcelana", (0.91, 0.925, 0.937), 0, 0.35)
m2 = mat("FibraNegra", (0.078, 0.086, 0.098), 0.7, 0.25)
m3 = mat("CianEmisivo", (0.0, 0.898, 1.0), 0, 0.1, (0.0, 0.898, 1.0))

bust.data.materials.append(m1)
band.data.materials.append(m2)
for obj in bpy.data.objects:
    if 'Sensor' in obj.name or 'Halo' in obj.name:
        obj.data.materials.append(m3)

# 6. Escala 35cm y origen Z=0
bpy.ops.object.select_all(action='SELECT')
bpy.context.view_layer.objects.active = bust
bpy.ops.object.join()
bust.name = "Escultura_BCI_Final"

dim_z = bust.dimensions.z
bust.scale = (0.35/dim_z,)*3
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

# Exportar
export_path = r"C:\\Users\\josee\\Nextcloud\\Documents\\O&M\\INTERACCION HUMANO COMPUTADOR\\PRACTICA FINAL\\proyecto-ihc-ra\\modelo.glb"
bpy.ops.export_scene.gltf(filepath=export_path, export_format='GLB')
print(f"EXPORTED {export_path}")
print(f"POLYS {sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH')}")
"""

call_blender_mcp(code)