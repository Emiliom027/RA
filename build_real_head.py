import bpy
import os
from mathutils import Vector

PROY = r"C:\Users\josee\Nextcloud\Documents\O&M\INTERACCION HUMANO COMPUTADOR\PRACTICA FINAL"
GLB_IN = os.path.join(PROY, "LeePerrySmith.glb")
GLB_OUT = os.path.join(PROY, "proyecto-ihc-ra", "modelo.glb")

# 1. Limpiar escena (sin factory settings: preserva el socket MCP)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for block in (bpy.data.meshes, bpy.data.curves, bpy.data.materials):
    for b in list(block):
        if b.users == 0:
            block.remove(b)

# 2. Importar cabeza humana real
bpy.ops.import_scene.gltf(filepath=GLB_IN)

meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
print("MESHES_IMPORTADOS", [o.name for o in meshes])

bpy.ops.object.select_all(action='DESELECT')
for m in meshes:
    m.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
head_obj = bpy.context.active_object
head_obj.name = "Busto_Humano_BCI"

bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# 3. Normalizar a 0.35 m de altura y base en Z = 0
bbox = [head_obj.matrix_world @ Vector(c) for c in head_obj.bound_box]
min_z = min(v.z for v in bbox)
max_z = max(v.z for v in bbox)
sf = 0.35 / (max_z - min_z)
head_obj.scale = (sf, sf, sf)
bpy.ops.object.transform_apply(scale=True)

bbox = [head_obj.matrix_world @ Vector(c) for c in head_obj.bound_box]
cx = (min(v.x for v in bbox) + max(v.x for v in bbox)) / 2
cy = (min(v.y for v in bbox) + max(v.y for v in bbox)) / 2
min_z = min(v.z for v in bbox)
head_obj.location = (-cx, -cy, -min_z)
bpy.ops.object.transform_apply(location=True)
bpy.ops.object.shade_smooth()

bbox = [head_obj.matrix_world @ Vector(c) for c in head_obj.bound_box]
print("DIMS", round(max(v.x for v in bbox) - min(v.x for v in bbox), 4),
      round(max(v.y for v in bbox) - min(v.y for v in bbox), 4),
      round(max(v.z for v in bbox) - min(v.z for v in bbox), 4))

# 4. Materiales PBR
def make_mat(name, color, roughness=0.35, metallic=0.0, emission=(0, 0, 0, 1), emit_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emit_strength > 0:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    return mat

mat_head = make_mat("Porcelana_Mate", (0.88, 0.90, 0.92, 1.0), roughness=0.35)
mat_band = make_mat("Casco_FibraNegra", (0.04, 0.04, 0.05, 1.0), roughness=0.25, metallic=0.7)
mat_glow = make_mat("Cian_Emisivo", (0.0, 0.9, 1.0, 1.0), roughness=0.1,
                    emission=(0.0, 0.9, 1.0, 1.0), emit_strength=5.0)

head_obj.data.materials.clear()
head_obj.data.materials.append(mat_head)

# 5. Raycast sobre la superficie real del cráneo
depsgraph = bpy.context.evaluated_depsgraph_get()
eval_head = head_obj.evaluated_get(depsgraph)
bbox = [head_obj.matrix_world @ Vector(c) for c in head_obj.bound_box]
max_z = max(v.z for v in bbox)
skull_center = Vector((0.0, -0.015, max_z - 0.115))

def project_to_skull(direction_vec, offset=0.002):
    d = direction_vec.normalized()
    origin = skull_center + d * 0.45
    hit, loc, norm, idx = eval_head.ray_cast(origin, -d)
    if hit:
        return loc + norm * offset, norm
    return None, None

def build_strap(directions, name, radius=0.006):
    curve_data = bpy.data.curves.new(name, type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = 5
    polyline = curve_data.splines.new('POLY')
    pts = []
    for d in directions:
        p, _ = project_to_skull(Vector(d), offset=0.003)
        if p:
            pts.append(p)
    if len(pts) < 2:
        print("STRAP_VACIO", name)
        return None
    polyline.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        polyline.points[i].co = (p.x, p.y, p.z, 1.0)
    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_band)
    return obj

arch_dirs = [(-1.0, 0.05, z) for z in [0.0, 0.3, 0.6, 0.9]] + [(0.0, 0.05, 1.0)] + \
            [(1.0, 0.05, z) for z in [0.9, 0.6, 0.3, 0.0]]
build_strap(arch_dirs, "Diadema_Superior", radius=0.007)

front_dirs = [(-1.0, 0.0, 0.05), (-0.85, 0.55, 0.15), (-0.45, 0.9, 0.25), (0.0, 1.0, 0.28),
              (0.45, 0.9, 0.25), (0.85, 0.55, 0.15), (1.0, 0.0, 0.05)]
build_strap(front_dirs, "Diadema_Frontal", radius=0.005)

# 6. 7 sensores EEG
sensor_dirs = [
    (-0.45, 0.9, 0.25),
    (0.45, 0.9, 0.25),
    (-0.95, 0.05, 0.15),
    (0.95, 0.05, 0.15),
    (-0.65, 0.05, 0.75),
    (0.65, 0.05, 0.75),
    (0.0, -0.35, 0.95),
]

sensores_ok = 0
for i, d in enumerate(sensor_dirs):
    pos, norm = project_to_skull(Vector(d), offset=0.0035)
    if pos and norm:
        rot = norm.to_track_quat('Z', 'Y').to_euler()
        bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.011, depth=0.007,
                                            location=pos, rotation=rot)
        shell = bpy.context.active_object
        shell.name = "Sensor_Shell_%d" % (i + 1)
        shell.data.materials.append(mat_band)

        bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.006, depth=0.004,
                                            location=pos + norm * 0.0025, rotation=rot)
        core = bpy.context.active_object
        core.name = "Sensor_Core_%d" % (i + 1)
        core.data.materials.append(mat_glow)
        sensores_ok += 1
    else:
        print("SENSOR_FALLIDO", i + 1)
print("SENSORES_OK", sensores_ok)

# 7. Anillos de transmisión neural
for idx, (rad, tilt) in enumerate([(0.055, 0.08), (0.04, -0.08)]):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=rad, minor_radius=0.0018,
        location=(0, -0.015, max_z + 0.025 + idx * 0.012),
        rotation=(tilt, 0.05, 0)
    )
    ring = bpy.context.active_object
    ring.name = "Onda_Neural_%d" % (idx + 1)
    ring.data.materials.append(mat_glow)

# 8. Exportar
bpy.ops.export_scene.gltf(filepath=GLB_OUT, export_format='GLB')
tris = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
print("EXITO", GLB_OUT, "POLYS", tris)