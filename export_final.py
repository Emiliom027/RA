import socket
import json
import sys

code = """
import bpy
path = r"C:\\Users\\josee\\Nextcloud\\Documents\\O&M\\INTERACCION HUMANO COMPUTADOR\\PRACTICA FINAL\\proyecto-ihc-ra\\modelo.glb"
bpy.ops.export_scene.gltf(filepath=path, export_format="GLB")
print("EXPORTED " + path)
"""

try:
    with socket.create_connection(("localhost", 9876), timeout=60) as s:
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
except Exception as e:
    print(f"Error: {e}", file=sys.stderr)