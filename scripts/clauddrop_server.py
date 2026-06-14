#!/usr/bin/env python3
"""Micro server para recibir archivos desde otra PC.

Uso:
    python3 upload_server.py            # escucha en 0.0.0.0:8000, guarda en ./incoming

Desde la otra maquina (curl):
    curl -F "file=@modelo.gcode" http://192.168.100.89:8000/upload
    # o, mas simple, raw body con el nombre en la URL:
    curl --data-binary @modelo.gcode http://192.168.100.89:8000/put/modelo.gcode
"""
import os
import sys
import http.server
import socketserver


def parse_multipart(body, boundary):
    """Devuelve (filename, data) del primer part con filename, o (None, None)."""
    delim = b"--" + boundary
    for part in body.split(delim):
        if not part or part in (b"--\r\n", b"--", b"\r\n"):
            continue
        if b"\r\n\r\n" not in part:
            continue
        head, data = part.split(b"\r\n\r\n", 1)
        head_l = head.lower()
        if b"filename=" not in head_l:
            continue
        # extrae filename="..."
        seg = head.split(b"filename=", 1)[1]
        fn = seg.split(b'"', 2)[1] if seg[:1] == b'"' else seg.split(b"\r\n", 1)[0]
        data = data[:-2] if data.endswith(b"\r\n") else data  # quita CRLF final
        return fn.decode("utf-8", "replace"), data
    return None, None

PORT = int(os.environ.get("PORT", 8000))
DEST = os.path.abspath(os.environ.get("DEST", "incoming"))
os.makedirs(DEST, exist_ok=True)


def _safe(name):
    return os.path.basename(name or "").replace("..", "") or "unnamed.bin"


class Handler(http.server.BaseHTTPRequestHandler):
    def _reply(self, code, msg):
        body = (msg + "\n").encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            page = (
                "<h2>Upload server</h2>"
                "<form method='post' action='/upload' enctype='multipart/form-data'>"
                "<input type='file' name='file'><input type='submit' value='Subir'></form>"
            ).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)
        else:
            self._reply(404, "not found")

    def do_POST(self):
        # 1) raw body:  /put/<filename>
        if self.path.startswith("/put/"):
            name = _safe(self.path[len("/put/"):])
            length = int(self.headers.get("Content-Length", 0))
            path = os.path.join(DEST, name)
            with open(path, "wb") as f:
                remaining = length
                while remaining > 0:
                    chunk = self.rfile.read(min(65536, remaining))
                    if not chunk:
                        break
                    f.write(chunk)
                    remaining -= len(chunk)
            print(f"[recv] {path} ({length} bytes)")
            return self._reply(200, f"saved {name} ({length} bytes)")

        # 2) multipart form:  /upload
        if self.path == "/upload":
            ctype = self.headers.get("Content-Type", "")
            if "multipart/form-data" not in ctype or "boundary=" not in ctype:
                return self._reply(400, "expected multipart/form-data")
            boundary = ctype.split("boundary=", 1)[1].strip().strip('"').encode()
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            fn, data = parse_multipart(body, boundary)
            if fn is None:
                return self._reply(400, "no file field")
            name = _safe(fn)
            path = os.path.join(DEST, name)
            with open(path, "wb") as f:
                f.write(data)
            print(f"[recv] {path} ({len(data)} bytes)")
            return self._reply(200, f"saved {name} ({len(data)} bytes)")

        self._reply(404, "not found")

    def log_message(self, *a):
        pass


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


if __name__ == "__main__":
    with Server(("0.0.0.0", PORT), Handler) as httpd:
        print(f"Listening on 0.0.0.0:{PORT}  ->  files saved to {DEST}")
        print(f"  curl -F 'file=@x.gcode' http://<ip>:{PORT}/upload")
        print(f"  curl --data-binary @x.gcode http://<ip>:{PORT}/put/x.gcode")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nbye")
            sys.exit(0)
