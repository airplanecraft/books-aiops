"""Keep a tested personal file and its origin for the transfer exercise.
Book: Chapter 4, section 4.1
Run: python lab.py status --mine
"""
import json
from hashlib import sha256
from pathlib import Path
from shutil import copyfile, copytree, ignore_patterns
from common import ACTIVE, locate, make_run, require, status


def fingerprint(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def begin(number: str, origin: str | None) -> None:
    require(Path(f"ch{number}/cli.py").is_file(), "Missing chapter. Use the full release.")
    if origin:
        earlier = locate(origin)
        expected = f"{int(number) - 1:02d}"
        require((earlier / "chapter.txt").read_text().strip() == expected, f"Use chapter {expected}.")
        require((earlier / "saved.txt").is_file(), f"Finish chapter {expected} first.")
    folder = make_run(number)
    if origin:
        copytree(earlier, folder / "previous",
                 ignore=ignore_patterns("previous", ".git", ".venv", "__pycache__", "*.sock", "*.pid", "*.token", "pair.json"))
    (folder / "source.txt").write_text(origin or "snapshot")
    ACTIVE.write_text(folder.name)
    status(folder)


def record(folder: Path, number: str) -> None:
    contracts = Path("portfolio.json")
    if not contracts.exists():
        return
    files = json.loads(contracts.read_text()).get(number, [])
    destination = Path("project") / number
    if not files:
        return
    sources = [Path(item) if item.startswith((f"ch{number}/", "tests/")) else folder / item for item in files]
    missing = [str(file) for file in sources if not file.is_file()]
    if missing:
        print("Practice only. Missing personal files:", ", ".join(missing))
        return
    if number == "09":
        cases = {}
        for line in (folder / "judgment.jsonl").read_text().splitlines():
            row = json.loads(line)
            cases.setdefault(row["case"], set()).add(row["stage"])
        complete = {case.split("-")[-1] for case, stages in cases.items()
                    if {"predict", "recommend", "judge"} <= stages}
        require({"amber", "blue"} <= complete, "Complete both judgment trails before saving.")
    destination.mkdir(parents=True, exist_ok=True)
    entries = {}
    for source in sources:
        copyfile(source, destination / source.name)
        entries[source.name] = fingerprint(source)
    manifest = dict(source="exercise", chapter=number, run=folder.name, files=entries, tests="passed")
    (destination / "origin.json").write_text(json.dumps(manifest, indent=2))


def inspect(number: str, files: list[str]) -> str:
    root = Path("project") / number
    try:
        manifest = json.loads((root / "origin.json").read_text())
        name = manifest["run"]
        if manifest.get("source") != "exercise" or manifest["chapter"] != number or manifest["tests"] != "passed":
            return "unverified"
        source = locate(name)
        if (source / "chapter.txt").read_text().strip() != number:
            return "wrong chapter"
        if (source / "saved.txt").read_text().strip() != name:
            return "unfinished"
        for entry in files:
            file = Path(entry).name
            if fingerprint(root / file) != manifest["files"][file]:
                return "modified " + file
        return "tested " + name
    except (SystemExit, OSError, KeyError, ValueError, TypeError):
        return "missing or invalid"


def inventory(last: int = 13) -> bool:
    valid = True
    for number, files in json.loads(Path("portfolio.json").read_text()).items():
        if int(number) <= last:
            result = inspect(number, files)
            print(f"Chapter {number}: {result} | {', '.join(files)}")
            valid = valid and result.startswith("tested ")
    return valid
