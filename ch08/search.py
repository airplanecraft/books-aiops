"""Exercise search process drift with a second local package pair.
Book: Chapter 8, section 8.5
Run: python lab.py search open
"""
import hashlib
import json
import subprocess
import sys
import zipfile
from build import ROOT

FOLDER = ROOT / "search"
STATE = FOLDER / "state.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def open_case():
    if STATE.exists():
        raise SystemExit("Case exists. Use search inspect.")
    FOLDER.mkdir(exist_ok=True)
    for version in ("S", "C"):
        target = FOLDER / f"{version}.pyz"
        with zipfile.ZipFile(target, "w") as bundle:
            source = ('import hashlib,json,sys\nfrom pathlib import Path\n'
                      'terms={"parcel": ["shipping-guide"]}\n'
                      f'print(json.dumps(dict(version="{version}", '
                      'hits=terms.get(sys.argv[1], []), '
                      'artifact=hashlib.sha256(Path(sys.argv[0]).read_bytes()).hexdigest())))\n')
            bundle.writestr("__main__.py", source)
    state = dict(route="canary", candidate="S", stable_ready=False)
    STATE.write_text(json.dumps(state))


def exercise(action):
    if action == "open":
        open_case()
    if not STATE.exists():
        raise SystemExit("Start with search open.")
    state = json.loads(STATE.read_text())
    if action == "align":
        state["candidate"] = "C"
    elif action == "reload":
        state["stable_ready"] = True
    elif action == "rollback":
        if not state["stable_ready"]:
            raise SystemExit("Refused: search S index unavailable; route remains " + state["route"])
        state["route"] = "stable"
    STATE.write_text(json.dumps(state))
    version = state["candidate"] if state["route"] == "canary" else "S"
    response = json.loads(subprocess.check_output(
        [sys.executable, str(FOLDER / (version + ".pyz")), "parcel"]))
    print("candidate manifest", sha(FOLDER / "C.pyz")[:12], "route", state["route"])
    print("served", response["version"], response["artifact"][:12], "hits", response["hits"])
    print("stable index ready", state["stable_ready"])
