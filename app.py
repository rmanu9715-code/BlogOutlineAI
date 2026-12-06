"""BlogOutline AI web server (Python standard library only)."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from generator import generate

PAGE = Path(__file__).parent / "static" / "index.html"
PORT = int(os.environ.get("PORT",8000))


class Handler(BaseHTTPRequestHandler):
    def send(self, status, content, kind="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if self.path == "/":
            self.send(200, PAGE.read_bytes(), "text/html")
        else:
            self.send(404, b'{"error": "Not found"}')

    def do_POST(self):
        if self.path != "/api/outline":
            self.send(404, b'{"error": "Not found"}')
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 10_000:
                raise ValueError("Invalid request size.")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("Invalid request.")
            result = generate(data.get("topic", ""),
                              data.get("audience", ""),
                              data.get("style", "guide"))
            self.send(200, json.dumps(result).encode())
        except (ValueError, TypeError) as error:
            self.send(400, json.dumps({"error": str(error)}).encode())


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"BlogOutline AI running at http://127.0.0.1:{PORT}")
    print("Press Control+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
