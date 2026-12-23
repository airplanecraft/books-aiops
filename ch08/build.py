"""Build ZIP applications from an isolated exercise repository.
Book: Chapter 8, section 8.2
Run: python lab.py ci
"""
import hashlib
import io
import json
import os
import shutil
import runpy
import tempfile
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ["OPS_RUN"]).resolve()
REPO = ROOT / "repo"


def git(*args, binary=False):
    return subprocess.check_output(["git", "-C", str(REPO), *args], text=not binary)


def init():
    if REPO.exists():
        raise SystemExit("Repository exists. Use ci or start a new run.")
    REPO.mkdir(parents=True)
    git("init", "-q")
    git("config", "user.email", "student@localhost")
    git("config", "user.name", "Lab Student")
    git("config", "commit.gpgsign", "false")
    git("config", "core.hooksPath", str(REPO / ".git" / "disabled-hooks"))
    for name in ("service.py", "contract.py"):
        shutil.copyfile(HERE / name, REPO / name)
    (REPO / "README.md").write_text("Local order service\n")
    (REPO / "version.txt").write_text("S")
    git("add", ".")
    git("commit", "-qm", "Stable order service")
    git("tag", "stable")
    (REPO / "version.txt").write_text("C")
    git("add", "version.txt")
    git("commit", "-qm", "Enable candidate validation path")
    print("Exercise repository:", REPO)


def archive(ref, version):
    commit = git("rev-parse", ref).strip()
    if git("show", f"{ref}:version.txt").strip() != version:
        raise SystemExit("Unexpected source version.")
    files = {"__main__.py": git("show", f"{ref}:service.py", binary=True),
             "identity.py": f"COMMIT={commit!r}\nVERSION={version!r}\n".encode()}
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as package:
        for name, content in files.items():
            package.writestr(zipfile.ZipInfo(name), content)
    data = stream.getvalue()
    return data, {"commit": commit, "artifact": hashlib.sha256(data).hexdigest()}


def ci():
    if not (REPO / ".git").is_dir():
        raise SystemExit("Run repo init first.")
    if git("status", "--porcelain").strip():
        raise SystemExit("CI refused: dirty worktree. No new build.")
    result = subprocess.run([sys.executable, "-B", str(REPO / "contract.py")])
    if result.returncode:
        raise SystemExit(result.returncode)
    built = {v: archive(ref, v) for v, ref in [("S", "stable"), ("C", "HEAD")]}
    manifest = {v: item[1] for v, item in built.items()}
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        test_root = Path(temp)
        dest = test_root / "artifacts"
        dest.mkdir()
        for version, (data, _) in built.items():
            (dest / (version + ".pyz")).write_bytes(data)
        (dest / "manifest.json").write_text(json.dumps(manifest, indent=2))
        command = [sys.executable, str(HERE / "cli.py")]
        env = dict(os.environ, OPS_RUN=temp)
        subprocess.run(command + ["pair", "up"], env=env, check=True, stdout=subprocess.DEVNULL)
        try:
            subprocess.run(command + ["route", "canary"], env=env, check=True, stdout=subprocess.DEVNULL)
            check = runpy.run_path(str(REPO / "contract.py"))["check"]
            for seq, version in [(1, "S"), (4, "C")]:
                result = subprocess.check_output(command + ["probe", "--sequence", str(seq)], env=env)
                response = json.loads(result)
                assert response["version"] == version
                check(response)
        finally:
            subprocess.run(command + ["pair", "down"], env=env, check=True, stdout=subprocess.DEVNULL)
        target = ROOT / "artifacts"
        target.mkdir(exist_ok=True)
        for name in ("S.pyz", "C.pyz", "manifest.json"):
            (dest / name).replace(target / name)
    shutil.copyfile(REPO / "contract.py", ROOT / "contract.py")
    print(json.dumps(manifest))
