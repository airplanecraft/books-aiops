"""Serve the queue gauge and record webhook deliveries in container memory.
Book: Chapter 6, section 6.3
Run: python receiver.py
"""
import json
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

records = []
depth = 0


class Receiver(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        body = f"queue_depth {depth}\n" if self.path == "/metrics" else json.dumps(records)
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4" if self.path == "/metrics" else "application/json")
        self.end_headers()
        self.wfile.write(body.encode())

    def do_POST(self) -> None:
        global depth
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/notify":
            records.append({"received": datetime.now(timezone.utc).isoformat(), "payload": payload})
        else:
            depth = int(payload)
        self.send_response(200)
        self.end_headers()


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Receiver).serve_forever()
