import json
import socket

def call_blender_mcp(code, timeout=300):
    try:
        with socket.create_connection(('localhost', 9876), timeout=10) as sock:
            sock.settimeout(timeout)
            payload = json.dumps({"type": "execute_code", "params": {"code": code}}).encode("utf-8")
            sock.sendall(payload)
            buf = b""
            while True:
                chunk = sock.recv(65536)
                if not chunk:
                    break
                buf += chunk
                try:
                    resp = json.loads(buf.decode("utf-8"))
                    break
                except json.JSONDecodeError:
                    continue
            return resp
    except Exception as e:
        return {"status": "error", "message": str(e)}

with open(r"C:\Users\josee\Nextcloud\Documents\O&M\INTERACCION HUMANO COMPUTADOR\PRACTICA FINAL\build_final_v2.py", "r", encoding="utf-8") as f:
    code = f.read()

result = call_blender_mcp(code, timeout=300)
print(json.dumps(result, indent=2)[:12000])