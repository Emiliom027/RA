import json
import socket

def call_blender_mcp(code):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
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
import bmesh
import math

# Clear existing objects
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# --- 1. Anatomical Bust (Stylized) ---
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.1)
bust = bpy.context.active_object
bust.name = 'Bust'
bust.scale = (0.8, 0.9, 1.1)

# Basic sculpting via modifiers
sub = bust.modifiers.new(name='Subdivision', type='SUBSURF')
sub.levels = 2

# Shade Smooth
bpy.ops.object.shade_smooth()

# --- 2. Headband with Shrinkwrap ---
bpy.ops.mesh.primitive_torus_add(major_radius=0.08, minor_radius=0.01)
headband = bpy.context.active_object
headband.name = 'BCI_Headband'
headband.rotation_euler = (math.pi/2, 0, 0)
headband.location = (0, 0.05, 0.1)

# Modifiers
sw = headband.modifiers.new(name='Shrinkwrap', type='SHRINKWRAP')
sw.target = bust
sw.offset = 0.002
sw.wrap_method = 'PROJECT'

sol = headband.modifiers.new(name='Solidify', type='SOLIDIFY')
sol.thickness = 0.008
sol.offset = 1.0

bev = headband.modifiers.new(name='Bevel', type='BEVEL')
bev.width = 0.002
bev.segments = 2

# --- 3. Sensors (7 Nodes) ---
sensor_locs = [
    (0, 0.08, 0.12), (0.05, 0.06, 0.08), (-0.05, 0.06, 0.08), # Fp1, Fp2, Front
    (0.07, -0.02, 0.05), (-0.07, -0.02, 0.05), # T3, T4
    (0.04, -0.05, 0.14), (-0.04, -0.05, 0.14)  # C3, C4
]
for i, loc in enumerate(sensor_locs):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.01, depth=0.005, location=loc)
    s = bpy.context.active_object
    s.name = f'Sensor_{i+1}'
    s.rotation_euler = (math.pi/2, 0, 0)
    
# --- 4. Materials ---
def create_mat(name, color, emission=None):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = color
    if emission:
        bsdf.inputs['Emission Strength'].default_value = 4.5
        bsdf.inputs['Emission Color'].default_value = emission
    return mat

mat_bust = create_mat('Mat_Busto_Porcelana', (0.9, 0.9, 0.9, 1))
mat_tech = create_mat('Mat_Casco_FibraNegra', (0.05, 0.05, 0.05, 1))
mat_cyan = create_mat('Mat_Nodos_CianEmisivo', (0, 0.5, 0.6, 1), emission=(0, 0.8, 1, 1))

bust.data.materials.append(mat_bust)
headband.data.materials.append(mat_tech)
for obj in bpy.data.objects:
    if 'Sensor' in obj.name:
        obj.data.materials.append(mat_cyan)
"""

call_blender_mcp(code)