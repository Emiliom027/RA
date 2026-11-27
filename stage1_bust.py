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

        # cuenca orbital
        if 0.30 < nz / sz + HEAD_Z / sz if False else False:
            pass
        oz = (nz + HEAD_Z - 0.208)
        if nz + HEAD_Z > 0.196 and ny > 0.024:
            for eye_x in (-0.020, 0.020):
                d = math.sqrt((nx - eye_x) ** 2 + (oz - 0.0) ** 2)
                if d < 0.020:
                    ny -= 0.010 * (1.0 - d / 0.020)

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

auto = bust.modifiers.new(name="SmoothByAngle", type='NODES')
try:
    ng = bpy.data.node_groups.get("Smooth by Angle")
    if ng is None:
        bpy.ops.object.select_all(action='DESELECT')
        bust.select_set(True)
        bpy.context.view_layer.objects.active = bust
        bpy.ops.object.shade_auto_smooth(angle=math.radians(30))
        bust.modifiers.remove(auto)
    else:
        auto.node_group = ng
except Exception as e:
    print("autosmooth fallback:", e)

print("BUST_TRIS", len(bust.data.polygons))
