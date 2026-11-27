import bpy
import bmesh
import math
import mathutils
from mathutils import Vector

# ============================================================================
# CLEAN SCENE
# ============================================================================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# ============================================================================
# 1. ANATOMY - BUSTO HUMANO ESTILIZADO (BMesh)
# ============================================================================
def create_bust():
    mesh = bpy.data.meshes.new("Busto_Mesh")
    obj = bpy.data.objects.new("Busto_BCI", mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()

    # Parametros de escala
    head_h = 0.14
    head_w = 0.11
    head_d = 0.105
    neck_r = 0.04
    neck_h = 0.06
    shoulder_w = 0.12
    shoulder_d = 0.04

    # Crear cabeza con bmesh (esfera deformada)
    verts = []
    rings = 16
    segments = 24

    for r in range(rings + 1):
        phi = math.pi * r / rings
        sin_p = math.sin(phi)
        cos_p = math.cos(phi)
        # Deformación: más ancho atrás, sienes planas
        w_factor = 1.0 + 0.15 * cos_p  # Occipital más ancho
        d_factor = 1.0 - 0.1 * abs(math.cos(phi))  # Frente más plana

        for s in range(segments):
            theta = 2 * math.pi * s / segments
            x = head_w * w_factor * sin_p * math.cos(theta)
            y = head_d * d_factor * sin_p * math.sin(theta)
            z = head_h * cos_p
            verts.append((x, y, z))

    # Crear caras de la cabeza
    for r in range(rings):
        for s in range(segments):
            v1 = r * segments + s
            v2 = r * segments + (s + 1) % segments
            v3 = (r + 1) * segments + (s + 1) % segments
            v4 = (r + 1) * segments + s
            bm.faces.new((bm.verts.new(verts[v1]),
                          bm.verts.new(verts[v2]),
                          bm.verts.new(verts[v3]),
                          bm.verts.new(verts[v4])))

    # Cerrar top
    top_center = bm.verts.new((0, 0, head_h))
    for s in range(segments):
        v1 = (rings - 1) * segments + s
        v2 = (rings - 1) * segments + (s + 1) % segments
        bm.faces.new((bm.verts.new(verts[v1]),
                      bm.verts.new(verts[v2]),
                      top_center))

    # Cerrar bottom
    bot_center = bm.verts.new((0, 0, -head_h))
    for s in range(segments):
        v1 = s
        v2 = (s + 1) % segments
        bm.faces.new((bot_center,
                      bm.verts.new(verts[v2]),
                      bm.verts.new(verts[v1])))

    # Deformar para forma humana: mandíbula, sienes, nariz
    for v in bm.verts:
        x, y, z = v.co
        # Mandíbula inferior (Z bajo se ensancha)
        if z < 0:
            v.co.x *= 1.15
            v.co.y *= 0.85
        # Sienes planas (lados)
        if abs(v.co.x) > head_w * 0.6:
            v.co.z *= 0.85
        # Puente nasal (centro frente Z alto)
        if abs(x) < 0.02 and abs(y) > 0.03 and z > head_h * 0.4:
            v.co.y += 0.015
        # Mentón
        if z < -head_h * 0.6:
            v.co.z -= 0.01
            v.co.y -= 0.008

    bm.to_mesh(mesh)
    bm.free()

    # Cuello (cilindro inclinado)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=neck_r, depth=neck_h,
                                         location=(0, 0, -head_h - neck_h/2))
    neck = bpy.context.active_object
    neck.name = "Cuello"
    neck.rotation_euler = (math.radians(12), 0, 0)  # Inclinación hacia adelante

    # Hombros/Pedestal (cubo truncado)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -head_h - neck_h))
    shoulders = bpy.context.active_object
    shoulders.name = "Hombros_Pedestal"
    shoulders.scale = (shoulder_w/0.5, shoulder_w/0.5, shoulder_d)
    shoulders.location.z = -head_h - neck_h - shoulder_d/2

    # Unir todo
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    neck.select_set(True)
    shoulders.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.join()
    obj.name = "Busto_BCI"

    # Aplicar transforms
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Subdivision Surface
    mod = obj.modifiers.new(name="Subsurf", type='SUBSURF')
    mod.levels = 2
    mod.render_levels = 2

    # Shade Smooth + Auto Smooth
    bpy.ops.object.shade_smooth()
    obj.data.use_auto_smooth = True
    obj.data.auto_smooth_angle = math.radians(30)

    # Normales consistentes
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.normals_make_consistent()
    bpy.ops.object.mode_set(mode='OBJECT')

    # Establecer origen en base del cuello (Z=0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR', center='MEDIAN')
    bpy.context.scene.cursor.location = (0, 0, -head_h - neck_h - shoulder_d)

    return obj

bust = create_bust()

# ============================================================================
# 2. CASCO / DIAdema BCI (Shrinkwrap + Solidify + Bevel)
# ============================================================================
def create_headband():
    # Arco principal (circulo deformado)
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=0.095, location=(0, 0, 0))
    band = bpy.context.active_object
    band.name = "BCI_Diadema"

    # Deformar a forma de cabeza (elipse vertical)
    me = band.data
    for v in me.vertices:
        v.co.z *= 0.85
        v.co.y *= 1.05

    # Arco transversal superior
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=0.095, location=(0, 0, 0))
    band2 = bpy.context.active_object
    band2.name = "BCI_ArcoSuperior"
    me2 = band2.data
    for v in me2.vertices:
        v.co.x *= 0.95
        v.co.z *= 0.6

    # Unir arcos
    bpy.ops.object.select_all(action='DESELECT')
    band.select_set(True)
    band2.select_set(True)
    bpy.context.view_layer.objects.active = band
    bpy.ops.object.join()
    band.name = "BCI_Diadema"

    # Modificadores
    # Shrinkwrap sobre la cabeza
    sw = band.modifiers.new(name="Shrinkwrap", type='SHRINKWRAP')
    sw.target = bust
    sw.wrap_method = 'PROJECT'
    sw.wrap_axis = 'Z'
    sw.offset = 0.002
    sw.use_project_z = True
    sw.use_negative_direction = True
    sw.use_positive_direction = False

    # Solidify
    sol = band.modifiers.new(name="Solidify", type='SOLIDIFY')
    sol.thickness = 0.008
    sol.offset = 1.0

    # Bevel
    bev = band.modifiers.new(name="Bevel", type='BEVEL')
    bev.width = 0.002
    bev.segments = 2

    # Aplicar
    bpy.ops.object.select_all(action='DESELECT')
    band.select_set(True)
    bpy.context.view_layer.objects.active = band
    bpy.ops.object.modifier_apply(modifier="Shrinkwrap")
    bpy.ops.object.modifier_apply(modifier="Solidify")
    bpy.ops.object.modifier_apply(modifier="Bevel")

    return band

headband = create_headband()

# ============================================================================
# 3. SENSORES EEG (7 nodos sistema 10-20) + Trazas + Halo
# ============================================================================
# Coordenadas relativas sobre la cabeza (sobre la superficie del bust)
sensor_positions = {
    "Fp1": (-0.045, 0.075, 0.105),   # Frontal izquierda
    "Fp2": (0.045, 0.075, 0.105),    # Frontal derecha
    "T3": (-0.095, 0.0, 0.05),       # Temporal izquierda
    "T4": (0.095, 0.0, 0.05),        # Temporal derecha
    "C3": (-0.055, 0.0, 0.135),      # Corteza motora izq
    "C4": (0.055, 0.0, 0.135),       # Corteza motora der
    "Pz": (0.0, -0.045, 0.085),      # Parietal centro
}

def create_sensor(name, pos):
    # Cilindro para el sensor
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.012, depth=0.018,
                                         location=pos)
    sensor = bpy.context.active_object
    sensor.name = f"EEG_{name}"

    # Alinear a normal de superficie (aproximar normal = pos normalizada)
    normal = Vector(pos).normalized()
    rot = normal.to_track_quat('Z', 'Y').to_euler()
    sensor.rotation_euler = rot

    # Bevel en los bordes
    bpy.ops.object.modifier_add(type='BEVEL')
    sensor.modifiers["Bevel"].width = 0.002
    sensor.modifiers["Bevel"].segments = 2
    bpy.ops.object.modifier_apply(modifier="Bevel")

    # Núcleo emisivo (cilindro más pequeño dentro)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.006, depth=0.014,
                                         location=pos)
    core = bpy.context.active_object
    core.name = f"EEG_{name}_Core"
    core.rotation_euler = rot

    return sensor, core

sensors = []
cores = []
for name, pos in sensor_positions.items():
    s, c = create_sensor(name, pos)
    sensors.append(s)
    cores.append(c)

# Unir todos los sensores y núcleos
all_parts = sensors + cores
bpy.ops.object.select_all(action='DESELECT')
for p in all_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = sensors[0]
bpy.ops.object.join()
sensors_joined = bpy.context.active_object
sensors_joined.name = "EEG_Sensores"

# ============================================================================
# Trazas de circuito neuronal (Curvas Bezier)
# ============================================================================
def create_trace(name, points):
    curve_data = bpy.data.curves.new(name=name, type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.resolution_u = 12
    curve_data.bevel_depth = 0.0015
    curve_data.bevel_resolution = 3

    spline = curve_data.splines.new('BEZIER')
    spline.points.add(len(points) - 1)
    for i, p in enumerate(points):
        spline.points[i].co = p
        spline.points[i].handle_left_type = 'AUTO'
        spline.points[i].handle_right_type = 'AUTO'

    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.collection.objects.link(obj)
    return obj

# Trazas conectando sensores (ejemplo simplificado)
trace1 = create_trace("Trace_Frontal", [
    sensor_positions["Fp1"], (-0.02, 0.085, 0.11), sensor_positions["Fp2"]
])
trace2 = create_trace("Trace_Parietal", [
    sensor_positions["T3"], (-0.04, -0.03, 0.12), sensor_positions["Pz"],
    (0.04, -0.03, 0.12), sensor_positions["T4"]
])
trace3 = create_trace("Trace_Cortex", [
    sensor_positions["C3"], (-0.01, 0.02, 0.145), sensor_positions["C4"]
])

# Shrinkwrap para traces
for tr in [trace1, trace2, trace3]:
    sw = tr.modifiers.new(name="Shrinkwrap", type='SHRINKWRAP')
    sw.target = bust
    sw.wrap_method = 'PROJECT'
    sw.wrap_axis = 'Z'
    sw.offset = 0.003
    sw.use_project_z = True
    sw.use_negative_direction = True

    bpy.ops.object.select_all(action='DESELECT')
    tr.select_set(True)
    bpy.context.view_layer.objects.active = tr
    bpy.ops.object.modifier_apply(modifier="Shrinkwrap")

# Convertir traces a mesh para exportar
for tr in [trace1, trace2, trace3]:
    bpy.ops.object.select_all(action='DESELECT')
    tr.select_set(True)
    bpy.context.view_layer.objects.active = tr
    bpy.ops.object.convert(target='MESH')

# ============================================================================
# Halo de transmisión cognitiva (2 anillos concéntricos sobre coronilla)
# ============================================================================
def create_halo_ring(radius, rotation_deg, name):
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=0.0015,
                                      location=(0, 0, 0.165),
                                      rotation=(math.radians(rotation_deg), 0, 0))
    ring = bpy.context.active_object
    ring.name = name
    return ring

halo1 = create_halo_ring(0.055, 5, "Halo_Anillo1")
halo2 = create_halo_ring(0.062, -5, "Halo_Anillo2")

# ============================================================================
# 4. MATERIALES PBR
# ============================================================================
def create_pbr_material(name, base_color, roughness=0.5, metallic=0.0,
                        emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")

    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic

    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    return mat

mat_porcelana = create_pbr_material(
    "Mat_Busto_Porcelana",
    base_color=(0.91, 0.925, 0.937),  # #E8ECEF
    roughness=0.35,
    metallic=0.0
)

mat_fibra = create_pbr_material(
    "Mat_Casco_FibraNegra",
    base_color=(0.078, 0.086, 0.098),  # #141619
    roughness=0.25,
    metallic=0.7
)

mat_cian = create_pbr_material(
    "Mat_Nodos_CianEmisivo",
    base_color=(0.0, 0.898, 1.0),  # #00E5FF
    roughness=0.1,
    metallic=0.0,
    emission=(0.0, 0.898, 1.0),
    emission_strength=4.5
)

# Asignar materiales
bust.data.materials.append(mat_porcelana)
headband.data.materials.append(mat_fibra)
sensors_joined.data.materials.append(mat_fibra)

# Núcleos cian (separar los cores de los sensores para asignar mat cian)
# Como los sensores están unidos, asignamos cian a todo el objeto sensores
# (en un flujo real se separarían, pero para este ejercicio asignamos cian al núcleo)
# Nota: para simplicidad, asignamos cian al objeto completo de sensores
# Los traces y halos también cian
for tr in [trace1, trace2, trace3]:
    tr.data.materials.append(mat_cian)
halo1.data.materials.append(mat_cian)
halo2.data.materials.append(mat_cian)

# ============================================================================
# 5. ESCALA Y ORIGEN FINAL
# ============================================================================
# Unir todo en un solo objeto para exportación limpia
bpy.ops.object.select_all(action='SELECT')
bpy.context.view_layer.objects.active = bust
bpy.ops.object.join()
bust.name = "Escultura_BCI_Final"

# Aplicar escala global para 35cm altura
# Verificar altura actual
dim_z = bust.dimensions.z
scale_factor = 0.35 / dim_z
bpy.ops.object.transform_apply(location=False, rotation=False, scale=False)
bust.scale = (scale_factor, scale_factor, scale_factor)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# Establecer origen en base del cuello (Z=0)
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
bpy.context.scene.cursor.location = (0, 0, bust.location.z - bust.dimensions.z/2)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR', center='MEDIAN')

# Ajustar para que Z=0 esté en la base
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR', center='MEDIAN')
bust.location = (0, 0, 0)

# ============================================================================
# 6. EXPORTAR GLB
# ============================================================================
export_path = r"C:\Users\josee\Nextcloud\Documents\O&M\INTERACCION HUMANO COMPUTADOR\PRACTICA FINAL\proyecto-ihc-ra\modelo.glb"
bpy.ops.export_scene.gltf(filepath=export_path, export_format='GLB')
print(f"Exportado: {export_path}")
print(f"Polígonos: {sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH')}")
print(f"Altura: {bust.dimensions.z:.3f} m")
print(f"Origen Z: {bust.location.z:.3f} m")
