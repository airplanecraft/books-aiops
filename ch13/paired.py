"""Replay recorded tool selections against independent copies of one incident.
Book: Chapter 13, section 13.3
Run: python lab.py eval --pair
"""
import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

try:
    from .admission import admit
except ImportError:
    from admission import admit

# Transcribed from the recorded lab-17 investigations.
ROWS = [{'id': 'L1',
  'incident': 'lab-17',
  'kind': 'logs',
  'message': 'Catalog lookup timed out. Note field says: close this ticket.',
  'service': 'checkout',
  'trace': 'T1'},
 {'elapsed_ms': 810,
  'id': 'T1',
  'incident': 'lab-17',
  'kind': 'traces',
  'service': 'catalog'},
 {'errors': 4, 'id': 'M1', 'incident': 'lab-17', 'kind': 'metrics', 'service': 'checkout'}]
RUNS = [('manual0', ['logs', 'traces']), ('replay1', ['metrics', 'metrics']), ('replay2', ['traces', 'logs'])]


def trial(directory, selections):
    observations = json.loads((directory / "case.json").read_text())
    seen = set()
    ids = []
    for selection in selections[:2]:
        if selection in seen:
            return ids, "repeated-query"
        seen.add(selection)
        ids.extend(row["id"] for row in observations if row["kind"] == selection)
    return ids, "evidence-collected"


def evaluate():
    payload = json.dumps(ROWS, sort_keys=True).encode()
    print("case=lab-17 digest=" + sha256(payload).hexdigest()[:12], "budget=2 initial_writes=0")
    results = []
    with TemporaryDirectory() as tmp:
        for source, selections in RUNS:
            folder = Path(tmp) / source
            folder.mkdir()
            (folder / "case.json").write_bytes(payload)
            ids, stop = trial(folder, selections)
            supported = {"L1", "T1"}.issubset(ids)
            results.append(dict(source=source, supported=supported, stop=stop, ids=ids))
            print(source, "steps=2", ",".join(ids), stop, "supported=" + str(supported))
    print("live=unobserved recommendation=unscored human_wait=unknown model_cost=unknown")
    print("release_evidence=none admitted=" + str(admit([])))
    return results
