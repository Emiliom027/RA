import bpy
import os
from mathutils import Vector

PROY = r"C:\Users\josee\Nextcloud\Documents\O&M\INTERACCION HUMANO COMPUTADOR\PRACTICA FINAL"
GLB_IN = os.path.join(PROY, "LeePerrySmith.glb")
GLB_OUT = os.path.join(PROY, "proyecto-ihc-ra", "modelo.glb")
PNG_OUT = os.path.join(PROY, "proyecto-ihc-ra", "preview_render.png")

# 1. Limpiar escena completa (sin read_factory_settings para no romper socket)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for block in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.worlds):
    for b in list(block):
        if b.users == 0:
            block.remove(b)

# 2. Importar cabeza humana real
bpy.ops.import_scene.gltf(filepath=GLB_IN)
meshes = [obj for obj in bpy.context.scene.objects if obj.type == 'MESH']
head_obj = meshes[0]
head_obj.name = "Busto_Humano_BCI"

bpy.context.view_layer.objects.active = head_obj
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# Escalar a 0.35m y apoyar en Z = 0
bbox = [head_obj.matrix_world @ Vector(c) for c in head_obj.bound_box]
min_z, max_z = min(v.z for v in bbox), max(v.z for v in bbox)
scale_factor = 0.35 / (max_z - min_z)
head_obj.scale = (scale_factor, scale_factor, scale_factor)
bpy.ops.object.transform_apply(scale=True)

bbox = [head_obj.matrix_world @ Vector(c) for c in head_obj.bound_box]
cx = (min(v.x for v in bbox) + max(v.x for v in bbox)) / 2
cy = (min(v.y for v in bbox) + max(v.y for v in bbox)) / 2
min_z = min(v.z for v in bbox)
head_obj.location = (-cx, -cy, -min_z)
bpy.ops.object.transform_apply(location=True)
bpy.ops.object.shade_smooth()

print("HEAD_IMPORTED scale", round(scale_factor, 4), "dims", [round(d, 4) for d in head_obj.dimensions])

# 3. Materiales PBR con color y emisión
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

mat_head = make_mat("Porcelana_Mate", (0.90, 0.92, 0.95, 1.0), roughness=0.30, metallic=0.05)
mat_band = make_mat("Casco_FibraNegra", (0.02, 0.025, 0.03, 1.0), roughness=0.20, metallic=0.85)
mat_metal = make_mat("Titanio_Oscuro", (0.18, 0.20, 0.24, 1.0), roughness=0.18, metallic=0.95)
mat_glow = make_mat("Cian_Emisivo", (0.0, 0.92, 1.0, 1.0), roughness=0.1,
                    emission=(0.0, 0.92, 1.0, 1.0), emit_strength=8.0)

head_obj.data.materials.clear()
head_obj.data.materials.append(mat_head)

# 4. Detectar frente real de la cara (+Y o -Y)
depsgraph = bpy.context.evaluated_depsgraph_get()
eval_head = head_obj.evaluated_get(depsgraph)
bbox = [head_obj.matrix_world @ Vector(c) for c in head_obj.bound_box]
max_z = max(v.z for v in bbox)
skull_center = Vector((0.0, 0.0, max_z - 0.11))

hit_pos, loc_pos, _, _ = eval_head.ray_cast(Vector((0, 0.5, max_z - 0.13)), Vector((0, -1, 0)))
hit_neg, loc_neg, _, _ = eval_head.ray_cast(Vector((0, -0.5, max_z - 0.13)), Vector((0, 1, 0)))
front_sign = 1.0 if (hit_pos and hit_neg and abs(loc_pos.y) > abs(loc_neg.y)) else -1.0
print("FRONT_SIGN", front_sign)


def project_to_skull(dir_x, dir_y, dir_z, offset=0.004):
    d = Vector((dir_x, dir_y * front_sign, dir_z)).normalized()
    origin = skull_center + d * 0.45
    hit, loc, norm, _ = eval_head.ray_cast(origin, -d)
    if hit:
        return loc + norm * offset, norm
    return None, None


def build_smooth_strap(raw_dirs, name, radius=0.0055, mat=mat_band, offset=0.0045, closed=False):
    dense_dirs = []
    for i in range(len(raw_dirs) - 1):
        p1, p2 = Vector(raw_dirs[i]), Vector(raw_dirs[i + 1])
        for step in range(8):
            dense_dirs.append(p1.lerp(p2, step / 8.0))
    dense_dirs.append(Vector(raw_dirs[-1]))

    curve_data = bpy.data.curves.new(name, type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = 6
    spline = curve_data.splines.new('NURBS')
    pts = []
    for d in dense_dirs:
        p, _ = project_to_skull(d.x, d.y, d.z, offset=offset)
        if p:
            pts.append(p)
    if len(pts) < 2:
        print("STRAP_VACIO", name)
        return None
    spline.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        spline.points[i].co = (p.x, p.y, p.z, 1.0)
    spline.use_endpoint_u = True
    spline.use_cyclic_u = closed
    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


# Banda perimetral completa + Arco Coronal + Arco Sagital
perimetro = [
    (0.0, 1.0, 0.28), (0.48, 0.88, 0.25), (0.88, 0.45, 0.15), (1.0, 0.0, 0.05),
    (0.85, -0.55, -0.05), (0.45, -0.9, -0.15), (0.0, -1.0, -0.18),
    (-0.45, -0.9, -0.15), (-0.85, -0.55, -0.05), (-1.0, 0.0, 0.05),
    (-0.88, 0.45, 0.15), (-0.48, 0.88, 0.25)
]
build_smooth_strap(perimetro, "Casco_Perimetro", radius=0.006, mat=mat_band, offset=0.005, closed=True)

arco_coronal = [
    (-1.0, 0.0, 0.05), (-0.85, 0.05, 0.55), (-0.5, 0.05, 0.88),
    (0.0, 0.05, 1.0),
    (0.5, 0.05, 0.88), (0.85, 0.05, 0.55), (1.0, 0.0, 0.05)
]
build_smooth_strap(arco_coronal, "Casco_Arco_Coronal", radius=0.0065, mat=mat_band, offset=0.0055)

arco_sagital = [
    (0.0, 1.0, 0.28), (0.0, 0.75, 0.68), (0.0, 0.35, 0.94),
    (0.0, -0.15, 0.98), (0.0, -0.65, 0.72), (0.0, -1.0, -0.18)
]
build_smooth_strap(arco_sagital, "Casco_Arco_Sagital", radius=0.0055, mat=mat_band, offset=0.005)

# Pistas luminosas cian incrustadas sobre el casco
build_smooth_strap(arco_coronal, "Circuito_Cian_Superior", radius=0.0018, mat=mat_glow, offset=0.011)
build_smooth_strap([(-0.88, 0.45, 0.15), (-0.48, 0.88, 0.25), (0.0, 1.0, 0.28),
                    (0.48, 0.88, 0.25), (0.88, 0.45, 0.15)],
                   "Circuito_Cian_Frontal", radius=0.0016, mat=mat_glow, offset=0.0105)

# 5. 11 Nodos Sensores EEG (Sistema 10-20)
sensores_10_20 = [
    (0.0, 1.0, 0.28), (-0.48, 0.88, 0.25), (0.48, 0.88, 0.25),
    (-0.88, 0.45, 0.15), (0.88, 0.45, 0.15),
    (-0.98, 0.0, 0.08), (0.98, 0.0, 0.08),
    (-0.65, 0.05, 0.76), (0.65, 0.05, 0.76),
    (0.0, 0.05, 1.0), (0.0, -0.65, 0.72)
]

sensores_ok = 0
for i, (dx, dy, dz) in enumerate(sensores_10_20):
    pos, norm = project_to_skull(dx, dy, dz, offset=0.005)
    if pos and norm:
        rot = norm.to_track_quat('Z', 'Y').to_euler()
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0115, depth=0.006,
                                            location=pos, rotation=rot)
        bpy.context.active_object.data.materials.append(mat_metal)

        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.009, depth=0.004,
                                            location=pos + norm * 0.003, rotation=rot)
        bpy.context.active_object.data.materials.append(mat_band)

        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.005, depth=0.003,
                                            location=pos + norm * 0.0045, rotation=rot)
        bpy.context.active_object.data.materials.append(mat_glow)
        sensores_ok += 1
    else:
        print("SENSOR_FALLIDO", i + 1)
print("SENSORES_OK", sensores_ok)

# 6. Anillos de ondas cerebrales sobre la coronilla
for idx, (rad, tilt_x, tilt_y) in enumerate([(0.052, 0.09, 0.04), (0.036, -0.09, -0.04)]):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=rad, minor_radius=0.0016,
        location=(0, 0, max_z + 0.026 + idx * 0.012),
        rotation=(tilt_x, tilt_y, 0)
    )
    bpy.context.active_object.data.materials.append(mat_glow)

# 7. Configurar Iluminación de Estudio, Cámara 3/4 y Efecto Glare (Neón)
scene = bpy.context.scene
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engines else 'BLENDER_EEVEE'

world = bpy.data.worlds.new("StudioWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.04, 0.05, 0.07, 1.0)
bg.inputs["Strength"].default_value = 0.6

# Luces de estudio
bpy.ops.object.light_add(type='AREA', location=(0.45, 0.55 * front_sign, 0.55))
key_light = bpy.context.active_object
key_light.data.energy = 25.0
key_light.data.size = 0.6
direction = Vector((0, 0, 0.22)) - key_light.location
key_light.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

bpy.ops.object.light_add(type='AREA', location=(-0.5, -0.4 * front_sign, 0.45))
rim_light = bpy.context.active_object
rim_light.data.energy = 18.0
rim_light.data.color = (0.4, 0.85, 1.0)
direction_rim = Vector((0, 0, 0.25)) - rim_light.location
rim_light.rotation_euler = direction_rim.to_track_quat('-Z', 'Y').to_euler()

# Cámara 3/4 frontal
cam_loc = Vector((0.36, 0.48 * front_sign, 0.34))
bpy.ops.object.camera_add(location=cam_loc)
cam = bpy.context.active_object
cam_dir = Vector((0.0, 0.0, 0.21)) - cam_loc
cam.rotation_euler = cam_dir.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam

# Compositor con Glare neón (API Blender 5.3)
scene.use_nodes = True
if scene.compositing_node_group is None:
    ng = bpy.data.node_groups.new("CompositorNodes", 'CompositorNodeTree')
    scene.compositing_node_group = ng
tree = scene.compositing_node_group
tree.nodes.clear()

rl = tree.nodes.new('CompositorNodeRLayers')
glare = tree.nodes.new('CompositorNodeGlare')
out = tree.nodes.new('NodeGroupOutput')

if not any(i.name == "Image" and i.in_out == 'OUTPUT' for i in tree.interface.items_tree):
    tree.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')

rl.location = (-400, 0)
glare.location = (-150, 0)
out.location = (150, 0)

tree.links.new(rl.outputs['Image'], glare.inputs['Image'])
tree.links.new(glare.outputs['Image'], out.inputs[0])

# 8. Exportar modelo.glb y renderizar preview_render.png
bpy.ops.object.select_all(action='DESELECT')
for obj in scene.objects:
    if obj.type in {'MESH', 'CURVE'}:
        obj.select_set(True)

bpy.ops.export_scene.gltf(filepath=GLB_OUT, export_format='GLB', use_selection=True)

scene.render.resolution_x = 1080
scene.render.resolution_y = 1080
scene.render.filepath = PNG_OUT
bpy.ops.render.render(write_still=True)

tris = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
print("EXITO modelo.glb y preview_render.png generados. POLYS", tris)