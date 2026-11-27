import json
import socket

def call_blender_mcp(code, timeout=120):
    try:
        with socket.create_connection(('localhost', 9876), timeout=10) as s:
            s.settimeout(timeout)
            msg = json.dumps({'type': 'execute_code', 'params': {'code': code}}).encode('utf-8')
            s.sendall(msg)
            buf = b''
            while True:
                chunk = s.recv(65536)
                if not chunk:
                    break
                buf += chunk
                try:
                    resp = json.loads(buf.decode('utf-8'))
                    return resp
                except json.JSONDecodeError:
                    continue
    except Exception as e:
        return {'status': 'error', 'message': str(e)}

result = call_blender_mcp("import bpy; print('PING_OK')", timeout=30)
print(result)
