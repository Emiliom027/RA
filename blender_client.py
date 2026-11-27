import socket
import json
import sys
import os

BLENDER_HOST = "localhost"
BLENDER_PORT = 9876


def send(code, timeout=300):
    payload = json.dumps({"type": "execute_code", "params": {"code": code}}).encode("utf-8")
    with socket.create_connection((BLENDER_HOST, BLENDER_PORT), timeout=timeout) as s:
        s.settimeout(timeout)
        s.sendall(payload)
        buf = b""
        while True:
            try:
                chunk = s.recv(65536)
            except socket.timeout:
                break
            if not chunk:
                break
            buf += chunk
            try:
                return json.loads(buf.decode("utf-8"))
            except json.JSONDecodeError:
                continue
    return {"status": "error", "message": "no response"}


if __name__ == "__main__":
    script_path = sys.argv[1]
    with open(script_path, "r", encoding="utf-8") as f:
        code = f.read()
    result = send(code)
    print(json.dumps(result, indent=2)[:6000])