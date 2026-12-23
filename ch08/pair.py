"""Start and stop this run's loopback services.
Book: Chapter 8, section 8.3
Run: python lab.py pair status
"""
import hashlib
import json
import secrets
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from build import HERE, ROOT

PAIR = ROOT / "pair.json"
SETTINGS = ROOT / "settings.json"


def load(path):
    return json.loads(path.read_text())


def save(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2))
    temp.replace(path)


def get(url):
    try:
        with urllib.request.urlopen(url, timeout=12) as reply:
            return json.load(reply)
    except urllib.error.HTTPError as error:
        return json.load(error)


def down():
    if not PAIR.exists():
        return
    token = (ROOT / "pair.token").read_text()
    for url in load(PAIR).values():
        req = urllib.request.Request(url + "/stop", data=b"", headers={"X-Lab-Token": token})
        try:
            urllib.request.urlopen(req, timeout=3).close()
        except ConnectionError:
            pass
        except urllib.error.URLError as exc:
            if not isinstance(exc.reason, ConnectionRefusedError):
                raise
    PAIR.unlink()
    print("Pair stopped.")


def up(args):
    if PAIR.exists():
        raise SystemExit("Pair already active. Run pair down first.")
    dest = ROOT / "artifacts"
    manifest = load(dest / "manifest.json")
    apps = {r: dest / (r + ".pyz") for r in ("S", "C")}
    for role, app in apps.items():
        if hashlib.sha256(app.read_bytes()).hexdigest() != manifest[role]["artifact"]:
            raise SystemExit("Archive mismatch: " + role)
    apps.update(shipping=HERE / "service.py", router=HERE / "service.py")
    cfg = dict(route="stable", row_check=args.row_check == "on", sql_ms=args.sql_ms,
               shipping_ms=args.shipping_ms, ready={"S": True, "C": True})
    save(SETTINGS, cfg)
    token = secrets.token_hex(16)
    (ROOT / "pair.token").write_text(token)
    urls = {}
    children = []
    try:
        for role, app in apps.items():
            port = ROOT / (role + ".port")
            port.unlink(missing_ok=True)
            with (ROOT / (role + ".log")).open("a") as log:
                proc = subprocess.Popen([sys.executable, str(app), str(ROOT), role, token],
                                        stdout=log, stderr=log, stdin=subprocess.DEVNULL)
            children.append(proc)
            for _ in range(200):
                if port.exists() and port.read_text().strip():
                    break
                if proc.poll() is not None:
                    raise RuntimeError("Check " + str(log.name))
                time.sleep(.025)
            urls[role] = "http://127.0.0.1:" + port.read_text().strip()
        save(PAIR, urls)
        for r in ("S", "C"):
            actual = get(urls[r] + "/identity")
            if any(actual[k] != v for k, v in manifest[r].items()) or actual["version"] != r:
                raise RuntimeError("Process identity mismatch.")
    except BaseException:
        for proc in children:
            proc.terminate()
            proc.wait()
        PAIR.unlink(missing_ok=True)
        raise
    print(json.dumps(urls))


def status():
    urls = load(PAIR)
    for r in ("S", "C"):
        identity = get(urls[r] + "/identity")
        print(r, identity["commit"][:9], identity["artifact"][:12],
              "live", get(urls[r] + "/live")["status"], "ready", get(urls[r] + "/ready")["status"])
    print("route", load(SETTINGS)["route"])
