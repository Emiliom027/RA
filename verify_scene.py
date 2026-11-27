import bpy
from mathutils import Vector

scene = bpy.context.scene
meshes = [o for o in scene.objects if o.type == 'MESH']
curves = [o for o in scene.objects if o.type == 'CURVE']
print("MESHES", len(meshes), "CURVES", len(curves))
print("TRIS", sum(len(o.data.polygons) for o in meshes))

head = bpy.data.objects.get("Busto_Humano_BCI")
bbox = [head.matrix_world @ Vector(c) for c in head.bound_box]
print("HEAD_DIMS", [round(max(v[i] for v in bbox) - min(v[i] for v in bbox), 4) for i in range(3)])
print("HEAD_MINZ", round(min(v.z for v in bbox), 4))

allmin = 1e9
allmax = -1e9
for o in scene.objects:
    if o.type != 'MESH':
        continue
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        allmin = min(allmin, w.z)
        allmax = max(allmax, w.z)
print("SCENE_Z", round(allmin, 4), round(allmax, 4))

print("MATS", [m.name for m in bpy.data.materials])
print("SENSOR_OBJS", len([o for o in meshes if o.name.startswith("Cylinder")]))
print("STRAPS", [o.name for o in curves])

# Verificar que los straps no estan vacios
for o in curves:
    print("CURVE", o.name, "points", len(o.data.splines[0].points) if o.data.splines else 0)