import socket
import json
import math
import time

def send_cmd(cmd_type, params=None):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(60)
            s.connect(('localhost', 9876))
            msg = {"type": cmd_type, "params": params or {}}
            s.sendall(json.dumps(msg).encode('utf-8'))
            buf = b""
            while True:
                chunk = s.recv(8192)
                if not chunk:
                    break
                buf += chunk
                try:
                    resp = json.loads(buf.decode('utf-8'))
                    return resp
                except json.JSONDecodeError:
                    continue
            return {"status": "error", "message": "No response"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

print("1. Pinging Blender...")
print(send_cmd("ping"))

print("2. Clearing scene...")
print(send_cmd("execute_code", {"code": "import bpy; bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(); print('Cleared')"}))

print("3. Creating Bust (Head + Neck)...")
code_bust = """
import bpy
import math

# Head (UV Sphere)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.105)
head = bpy.context.active_object
head.name = "Busto_Cabeza"
head.scale = (0.8, 0.95, 1.15)
head.location = (0, 0, 0.235)

# Neck (Cylinder)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.035, depth=0.13, location=(0, 0, 0.065))
neck = bpy.context.active_object
neck.name = "Busto_Cuello"

# Apply transforms to head before join
bpy.context.view_layer.objects.active = head
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# Join
bpy.ops.object.select_all(action='DESELECT')
head.select_set(True)
neck.select_set(True)
bpy.context.view_layer.objects.active = head
bpy.ops.object.join()
head.name = "Busto_BCI_Base"

# Ensure Z=0 is at base of neck (neck center is 0.065, depth is 0.13, so base is 0.0)
# Origin is already at 0,0,0 by default for cylinder.

# Add Subdivision Surface for smoothness
mod = head.modifiers.new(name="Subdivision", type='SUBSURF')
mod.levels = 2
mod.render_levels = 2

# Shade smooth
bpy.ops.object.shade_smooth()
print("Bust created successfully")
"""
print(send_cmd("execute_code", {"code": code_bust}))

print("4. Creating BCI Headband and Details...")
code_details = """
import bpy
import math

# Headband (Torus)
bpy.ops.mesh.primitive_torus_add(major_radius=0.09, minor_radius=0.006, major_segments=48, minor_segments=12, location=(0, 0, 0.27), rotation=(math.radians(10), 0, 0))
band = bpy.context.active_object
band.name = "BCI_Diadema"
band.scale = (0.85, 0.95, 1.0)
bpy.ops.object.shade_smooth()

# 5 Sensors (UV Spheres)
sensor_positions = [
    (0.0, 0.085, 0.30),   # Frontal Center
    (0.06, 0.06, 0.32),   # Frontal Right
    (-0.06, 0.06, 0.32),  # Frontal Left
    (0.04, -0.04, 0.35),  # Parietal Right
    (-0.04, -0.04, 0.35)  # Parietal Left
]

for i, pos in enumerate(sensor_positions):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.009, location=pos)
    sensor = bpy.context.active_object
    sensor.name = f"BCI_Sensor_{i+1}"
    bpy.ops.object.shade_smooth()

# Halo (Torus)
bpy.ops.mesh.primitive_torus_add(major_radius=0.055, minor_radius=0.002, location=(0, 0, 0.38))
halo = bpy.context.active_object
halo.name = "BCI_Halo"
bpy.ops.object.shade_smooth()

# Cognitive lines (Curves)
curve_data = bpy.data.curves.new('Cognitive_Lines', type='CURVE')
curve_data.dimensions = '3D'
curve_data.resolution_u = 12

# Create polyline spline
spline = curve_data.splines.new('POLY')
points = [
    (0.0, 0.086, 0.30),
    (0.03, 0.075, 0.32),
    (0.06, 0.061, 0.32),
    (0.02, 0.05, 0.34),
    (-0.02, 0.05, 0.34),
    (-0.06, 0.061, 0.32),
    (-0.03, 0.075, 0.32),
    (0.0, 0.086, 0.30)
]
spline.points.add(len(points)-1)
for p, co in zip(spline.points, points):
    p.co = (*co, 1)

line_obj = bpy.data.objects.new("BCI_Lineas_Cognitivas", curve_data)
bpy.context.collection.objects.link(line_obj)

# Give curve bevel depth for relief
curve_data.bevel_depth = 0.001
curve_data.bevel_resolution = 2

print("Details created successfully")
"""
print(send_cmd("execute_code", {"code": code_details}))

print("5. Exporting GLB...")
export_path = r"C:\Users\josee\Nextcloud\Documents\O&M\INTERACCION HUMANO COMPUTADOR\PRACTICA FINAL\proyecto-ihc-ra\modelo_base.glb"
res = send_cmd("export_scene", {"filepath": export_path, "format": "glb"})
print(res)