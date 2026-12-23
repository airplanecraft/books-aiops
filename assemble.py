"""Assemble a portable lab from completed and tested chapter work.
Book: Chapter 12, section 12.5
Run: python lab.py package --mine
"""
import json
from pathlib import Path
from shutil import copy2, copytree
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
from continuity import fingerprint, inventory
from transferkit.fixtures import write_inputs


def package(chapter: int) -> None:
    last = 12 if chapter <= 12 else 13
    if chapter < 12 or not inventory(last):
        raise SystemExit("Complete the listed chapters before exporting.")
    target = Path("work") / f"transfer-{last}"
    if target.exists():
        raise SystemExit(f"Keep the previous export. Rename {target} first.")
    modules = {}
    contracts = json.loads(Path("portfolio.json").read_text())
    evidence = {}
    for number in range(2, last + 1):
        folder = Path("project") / f"{number:02}"
        evidence[str(number)] = fingerprint(folder / "origin.json")
        for name in contracts[f"{number:02}"]:
            source = folder / Path(name).name
            if source.suffix != ".py":
                continue
            if source.name in modules:
                raise SystemExit("Duplicate module " + source.name)
            modules[source.name] = source
    if last == 13:
        modules["paired.py"] = Path("ch13/paired.py")
    origin = {"type": "personal", "last": last, "evidence": evidence,
              "files": {name: fingerprint(path) for name, path in modules.items()}}
    with TemporaryDirectory(dir="work") as temporary:
        stage = Path(temporary)
        kit = Path("transferkit")
        archive = stage / "opspilot.pyz"
        with ZipFile(archive, "w", compression=ZIP_DEFLATED) as package_file:
            for source in kit.glob("*.py"):
                if source.name not in ("check.py", "fixtures.py"):
                    package_file.write(source, source.name)
            for name, source in modules.items():
                package_file.write(source, name)
            package_file.writestr("origin.json", json.dumps(origin))
        subprocess.run([sys.executable, str(archive), "doctor"], check=True)
        copy2(kit / "check.py", stage)
        copy2("full.lock", stage / "requirements.lock")
        copytree("wheels", stage / "wheels")
        (stage / "build.json").write_text(json.dumps(origin, indent=2))
        write_inputs(stage)
        stage.rename(target)
    print("Ready:", target)
