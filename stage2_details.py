import bpy
import bmesh
import math
from mathutils import Vector

EXPORT = r"C:\Users\josee\Nextcloud\Documents\O&M\INTERACCION HUMANO COMPUTADOR\PRACTICA FINAL\proyecto-ihc-ra\modelo.glb"

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for block in (bpy.data.meshes, bpy.data.materials, bpy.data.curves):
    for b in list(block):
        if b.users == 0:
            block.remove(b)

HEAD_Z = 0.175
HEAD_RX = 0.048
HEAD_RY = 0.058
HEAD_RZ = 0.075


def build_head():
    me = bpy.data.meshes.new("Head")
    obj = bpy.data.objects.new("Head", me)
    bpy.context.collection.objects.link(obj)

    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)

    for v in bm.verts:
        x, y, z = v.co
        sx = HEAD_RX
        sy = HEAD_RY
        sz = HEAD_RZ

        # craneo: occipital (y<0) mas ancho, frente mas estrecha
        depth = 1.0 + 0.18 * max(0.0, -y)
        sx *= 1.0 - 0.08 * max(0.0, -y)

        # sienes planas
        if abs(x) > 0.55:
            sx *= 0.94

        # mandibula: base estrechada y menton hacia adelante
        if z < -0.25:
            t = (-z - 0.25) / 0.75
            sx *= 1.0 - 0.42 * t
            sy *= 1.0 - 0.20 * t
            if y > 0:
                y += 0.16 * t * t

        if z < -0.75:
            z += 0.05

        nx = x * sx
        ny = y * sy * depth
        nz = z * sz

        # plano facial
        if y > 0.25:
            front = (y - 0.25) / 0.75
            nx *= 1.0 - 0.06 * front

        # puente nasal
        if ny > 0.030 and abs(nz + HEAD_Z - 0.192) < 0.026:
            nose = math.exp(-((nx / 0.0085) ** 2))
            ny += 0.016 * nose

        # labios sugeridos
        if ny > 0.030 and (nz + HEAD_Z) < 0.163 and (nz + HEAD_Z) > 0.150 and abs(nx) < 0.022:
            ny += 0.004

        # transicion hacia cuello
        if z < -0.60:
            t = (-z - 0.60) / 0.40
            blend = t * t
            nx = nx * (1 - blend) + 0.0 * blend
            ny = ny * (1 - blend) + -0.006 * blend

        v.co = (nx, ny, nz + HEAD_Z)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    return obj


def build_neck_shoulders():
    bm = bmesh.new()

    rings_def = [
        (0.059, 0.040, 0.055, 0.000),
        (0.070, 0.037, 0.050, -0.001),
        (0.085, 0.034, 0.046, -0.004),
        (0.100, 0.036, 0.048, -0.010),
        (0.112, 0.052, 0.055, -0.014),
        (0.120, 0.075, 0.060, -0.016),
        (0.128, 0.092, 0.060, -0.018),
        (0.135, 0.098, 0.058, -0.018),
    ]
    seg = 48
    prev_ring = None
    for z, rx, ry, yoff in rings_def:
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            cx = rx * math.cos(a)
            cy = ry * math.sin(a) + yoff
            if cy < 0:
                cy *= 1.12
            ring.append(bm.verts.new((cx, cy, z)))
        if prev_ring:
            for i in range(seg):
                j = (i + 1) % seg
                bm.faces.new((prev_ring[i], prev_ring[j], ring[j], ring[i]))
        prev_ring = ring

    bm.verts.ensure_lookup_table()
    first = prev_ring
    bottom_center = bm.verts.new((0, 0, 0.0))
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((first[i], first[j], bottom_center))

    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0001)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])

    me = bpy.data.meshes.new("NeckShoulders")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("NeckShoulders", me)
    bpy.context.collection.objects.link(obj)
    return obj


head = build_head()
body = build_neck_shoulders()

bpy.ops.object.select_all(action='DESELECT')
head.select_set(True)
body.select_set(True)
bpy.context.view_layer.objects.active = head
bpy.ops.object.join()
bust = bpy.context.active_object
bust.name = "Busto_BCI"

sub = bust.modifiers.new(name="Subsurf", type='SUBSURF')
sub.levels = 2
sub.render_levels = 2

bpy.ops.object.select_all(action='DESELECT')
bust.select_set(True)
bpy.context.view_layer.objects.active = bust
bpy.ops.object.shade_auto_smooth(angle=math.radians(30))

print("BUST_TRIS", len(bust.data.polygons))

# ============================================================
# 2. HEADBAND (Shrinkwrap + Solidify + Bevel)
# ============================================================
# Arco frontal + transversal
bpy.ops.curve.primitive_bezier_circle_add(radius=0.095)
band = bpy.context.active_object
band.name = "BCI_Diadema"
band.data.dimensions = '3D'
band.data.resolution_u = 12
band.data.bevel_depth = 0.005
band.data.bevel_resolution = 3

# Deformar a elipse vertical
me = band.data
for spl in me.splines:
    for pt in spl.bezier_points:
        pt.co.z *= 0.85
        pt.co.y *= 1.05

# Arco transversal superior (coronilla)
bpy.ops.curve.primitive_bezier_circle_add(radius=0.09)
band2 = bpy.context.active_object
band2.name = "BCI_ArcoSuperior"
band2.data.dimensions = '3D'
band2.data.resolution_u = 12
band2.data.bevel_depth = 0.005
band2.data.bevel_resolution = 3
band2.rotation_euler = (math.pi/2, 0, 0)
band2.location = (0, 0, 0.14)

# Unir curvas
bpy.ops.object.select_all(action='DESELECT')
band.select_set(True)
band2.select_set(True)
bpy.context.view_layer.objects.active = band
bpy.ops.object.join()
band.name = "BCI_Diadema"

# Convertir a mesh para modifiers
bpy.ops.object.convert(target='MESH')

# Shrinkwrap sobre bust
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

# Aplicar modifiers
bpy.ops.object.select_all(action='DESELECT')
band.select_set(True)
bpy.context.view_layer.objects.active = band
bpy.ops.object.modifier_apply(modifier="Shrinkwrap")
bpy.ops.object.modifier_apply(modifier="Solidify")
bpy.ops.object.modifier_apply(modifier="Bevel")

# ============================================================
# 3. SENSORES EEG (7 nodos) - Coordenadas 10-20
# ============================================================
sensor_positions = {
    "Fp1": (-0.045, 0.075, 0.105),
    "Fp2": (0.045, 0.075, 0.105),
    "T3": (-0.095, 0.0, 0.05),
    "T4": (0.095, 0.0, 0.05),
    "C3": (-0.055, 0.0, 0.135),
    "C4": (0.055, 0.0, 0.135),
    "Pz": (0.0, -0.045, 0.085),
}

sensors = []
cores = []
for name, pos in sensor_positions.items():
    # Carcasa (cilindro biselado)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.012, depth=0.018, location=pos)
    sensor = bpy.context.active_object
    sensor.name = f"EEG_{name}_Shell"
    sensors.append(sensor)

    # Núcleo emisivo
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.006, depth=0.014, location=pos)
    core = bpy.context.active_object
    core.name = f"EEG_{name}_Core"
    cores.append(core)

    # Orientar a normal de superficie
    normal = Vector(pos).normalized()
    rot = normal.to_track_quat('Z', 'Y').to_euler()
    sensor.rotation_euler = rot
    core.rotation_euler = rot

# Bevel en sensores
for s in sensors:
    bpy.ops.object.select_all(action='DESELECT')
    s.select_set(True)
    bpy.context.view_layer.objects.active = s
    bpy.ops.object.modifier_add(type='BEVEL')
    s.modifiers["Bevel"].width = 0.002
    s.modifiers["Bevel"].segments = 2
    bpy.ops.object.modifier_apply(modifier="Bevel")

# Unir sensores y núcleos
all_sensor_parts = sensors + cores
bpy.ops.object.select_all(action='DESELECT')
for p in all_sensor_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = sensors[0]
bpy.ops.object.join()
sensors_joined = bpy.context.active_object
sensors_joined.name = "EEG_Sensores"

# ============================================================
# 4. TRAZAS NEURONALES (Curvas con bevel + shrinkwrap)
# ============================================================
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
    bpy.ops.object.convert(target='MESH')

# ============================================================
# 5. HALO DE TRANSMISION COGNITIVA (2 anillos concéntricos)
# ============================================================
def create_halo_ring(radius, rotation_deg, name):
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=0.0015,
                                      location=(0, 0, 0.165),
                                      rotation=(math.radians(rotation_deg), 0, 0))
    ring = bpy.context.active_object
    ring.name = name
    return ring

halo1 = create_halo_ring(0.055, 5, "Halo_Anillo1")
halo2 = create_halo_ring(0.062, -5, "Halo_Anillo2")

print("HEADBAND_SENSORS_TRACES_HALO_CREATED")