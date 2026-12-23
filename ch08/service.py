"""Serve an order archive, local router or shared shipping dependency.
Book: Chapter 8, section 8.3
Run: python lab.py pair up
"""
import hashlib
import json
import sqlite3
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT, ROLE, TOKEN = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
db = sqlite3.connect(":memory:", check_same_thread=False)
db.execute("CREATE TABLE items(line INTEGER, amount INTEGER)")
db.executemany("INSERT INTO items VALUES (?,?)", [(i, i) for i in range(1, 9)])
if ROLE in ("S", "C"):
    from identity import COMMIT, VERSION
    digest = hashlib.sha256(Path(sys.argv[0]).read_bytes()).hexdigest()


def fetch(url):
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        return json.load(error)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        path = urlsplit(self.path)
        cfg = json.loads((ROOT / "settings.json").read_text())
        result = {"status": 200, "role": ROLE}
        if path.path == "/live":
            pass
        elif path.path == "/ready":
            result["status"] = 200 if cfg.get("ready", {}).get(ROLE, True) else 503
        elif path.path == "/identity" and ROLE in ("S", "C"):
            result.update(version=VERSION, commit=COMMIT, artifact=digest)
        elif path.path == "/quote" and ROLE == "shipping":
            time.sleep(cfg["shipping_ms"] / 1000)
            result["shipping_ms"] = cfg["shipping_ms"]
        elif path.path == "/order" and ROLE == "router":
            seq = int(parse_qs(path.query).get("sequence", ["1"])[0])
            group = "C" if cfg["route"] == "canary" and seq % 4 == 0 else "S"
            result = fetch(json.loads((ROOT / "pair.json").read_text())[group] + "/order")
            result["sequence"] = seq
        elif path.path == "/order" and ROLE in ("S", "C"):
            result = self.order(cfg) if cfg["ready"][ROLE] else {"status": 503}
        else:
            result["status"] = 404
        self.send_response(result["status"])
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())

    def order(self, cfg):
        queries = 0

        def read(query, params=()):
            nonlocal queries
            queries += 1
            time.sleep(cfg["sql_ms"] / 1000)
            return db.execute(query, params).fetchall()

        rows = read("SELECT line,amount FROM items ORDER BY line")
        if VERSION == "C" and cfg["row_check"] and len(rows) > 1:
            rows = [read("SELECT line,amount FROM items WHERE line=?", (i,))[0] for i, _ in rows]
        pair = json.loads((ROOT / "pair.json").read_text())
        start = time.perf_counter()
        quote = fetch(pair["shipping"] + "/quote")
        return dict(status=200, version=VERSION, commit=COMMIT, artifact=digest,
                    request_id=uuid.uuid4().hex, order_id="O-17", sql_count=queries,
                    lines=[dict(line=i, amount=a) for i, a in rows], total=sum(a for _, a in rows),
                    sql_ms=cfg["sql_ms"], shipping_ms=quote["shipping_ms"],
                    shipping_elapsed_ms=round((time.perf_counter()-start)*1000, 2))

    def do_POST(self):
        if self.path != "/stop" or self.headers.get("X-Lab-Token") != TOKEN:
            self.send_error(403)
            return
        self.send_response(204)
        self.end_headers()
        threading.Thread(target=self.server.shutdown, daemon=True).start()


server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
(ROOT / (ROLE + ".port")).write_text(str(server.server_port))
server.serve_forever()
