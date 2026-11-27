import json
import socket
import os

def call_blender_mcp(code):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(120)
            s.connect(('localhost', 9876))
            request = {
                'type': 'execute_code',
                'params': {'code': code}
            }
            s.sendall(json.dumps(request).encode('utf-8'))
            
            buf = b''
            while True:
                chunk = s.recv(8192)
                if not chunk:
                    break
                buf += chunk
                try:
                    resp = json.loads(buf.decode('utf-8'))
                    print(json.dumps(resp, indent=2))
                    return resp
                except json.JSONDecodeError:
                    continue
    except Exception as e:
        print(f'Error: {e}')
        return None

# Leer el código desde el archivo guardado para evitar problemas de escape
with open('build_final_v2.py', 'r', encoding='utf-8') as f:
    blender_code = f.read()

call_blender_mcp(blender_code)
