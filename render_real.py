import bpy
import os

PROY = r"C:\Users\josee\Nextcloud\Documents\O&M\INTERACCION HUMANO COMPUTADOR\PRACTICA FINAL"
PNG = os.path.join(PROY, "proyecto-ihc-ra", "preview.png")

s = bpy.context.scene
s.render.engine = 'BLENDER_WORKBENCH'
s.render.resolution_x = 900
s.render.resolution_y = 700
s.render.resolution_percentage = 100

# Eliminar cámaras/lights previas
for o in [o for o in bpy.data.objects if o.type in ('CAMERA', 'LIGHT')]:
    bpy.data.objects.remove(o, do_unlink=True)

bpy.ops.object.camera_add(location=(0.42, -0.55, 0.30))
cam = bpy.context.object
cam.name = "PreviewCam"
import math
cam.rotation_euler = (math.radians(78), 0, math.radians(38))
s.camera = cam

bpy.ops.object.light_add(type='AREA', location=(0.35, -0.35, 0.55))
l = bpy.context.object
l.data.energy = 600
l.data.size = 1.2

s.render.filepath = PNG
bpy.ops.render.render(write_still=True)
print("RENDER_OK", PNG)