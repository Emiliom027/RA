import socket
import json

code = """
import bpy
s = bpy.context.scene
s.render.engine = 'BLENDER_EEVEE_NEXT'
s.render.resolution_x = 800
s.render.resolution_y = 600
s.render.resolution_percentage = 100

# Camera
bpy.ops.object.camera_add(location=(0.5, -0.5, 0.3), rotation=(1.1, 0, 0.785))
cam = bpy.context.object
cam.name = "PreviewCam"
s.camera = cam

# Light
bpy.ops.object.light_add(type='AREA', location=(0.3, -0.3, 0.5))
light = bpy.context.object
light.data.energy = 500
light.data.size = 1.0

# Render
s.render.filepath = r"C:\\Users\\josee\\Nextcloud\\Documents\\O&M\\INTERACCION HUMANO COMPUTADOR\\PRACTICA FINAL\\proyecto-ihc-ra\\preview.png"
bpy.ops.render.render(write_still=True)
print("RENDER_OK")
"""

with socket.create_connection(("localhost", 9876), timeout=120) as s:
    s.sendall(json.dumps({"type": "execute_code", "params": {"code": code}}).encode("utf-8"))
    buf = b""
    while True:
        chunk = s.recv(8192)
        if not chunk:
            break
        buf += chunk
        try:
            resp = json.loads(buf.decode("utf-8"))
            break
        except json.JSONDecodeError:
            continue
    print(resp)