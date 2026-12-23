"""Create a private disposable copy of the stack for a live recording.
Book: Chapter 6, section 6.3
Run: python ch06/live.py OUTPUT_DIRECTORY
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

source = Path(__file__).resolve().parent


def record(output: Path, split: bool) -> None:
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        for name in ("stack.yml", "prometheus.yml", "rules.yml", "manager.yml",
                     "receiver.py", "probe.py"):
            shutil.copy(source / name, root)
        config = root / "manager.yml"
        if split:
            config.write_text(config.read_text().replace("[region]", "[region, alertname]", 1))
        command = ["docker", "compose", "-p", "book06-" + uuid.uuid4().hex[:12],
                   "-f", str(root / "stack.yml")]
        try:
            subprocess.run(command + ["up", "-d"], check=True)
            subprocess.run(command + ["exec", "-T", "prometheus", "promtool", "check",
                           "rules", "/etc/prometheus/rules.yml"], check=True)
            for attempt in range(40):
                check = command + ["exec", "-T", "receiver", "python", "-B", "-c",
                    "from probe import fetch,prom,manager;"
                    "assert fetch(prom+'/rules')['data']['groups'];fetch(manager+'/alerts')"]
                if subprocess.run(check, capture_output=True).returncode == 0:
                    break
                time.sleep(1)
            mode = "split" if split else "full"
            result = subprocess.check_output(command + ["exec", "-T", "receiver",
                                             "python", "-B", "probe.py", mode])
            (output / f"{mode}.json").write_text(json.dumps(json.loads(result), indent=2))
        finally:
            subprocess.run(command + ["down", "-v"], check=True)


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    directory.mkdir(exist_ok=True, parents=True)
    record(directory, False)
    record(directory, True)
