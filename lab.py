"""Run an isolated reliability experiment.
Book: Chapter 1, section 1.3
Run: python lab.py doctor
"""
import argparse
import platform
import shutil
import sys
from pathlib import Path
from continuity import begin, inventory, record
from common import ACTIVE, current, import_records, invoke, locate, make_run, require, status


def main() -> None:
    require(Path.cwd() == Path(__file__).resolve().parent, "Change to the lab root first.")
    arguments = sys.argv[1:]
    if arguments == ["status", "--mine"]:
        inventory()
        return
    if arguments == ["package", "--mine"]:
        from assemble import package
        package(int((current() / "chapter.txt").read_text()))
        return
    if arguments == ["wheels"]:
        import subprocess
        subprocess.run([sys.executable, "-m", "pip", "download", "--only-binary=:all:",
                        "-d", "wheels", "-r", "full.lock"], check=True)
        return
    if arguments and arguments[0] not in ("doctor", "status", "test", "finish", "first", "start", "-h", "--help"):
        folder = current()
        number = (folder / "chapter.txt").read_text().strip()
        if int(number) >= 4:
            invoke(folder, f"ch{number}/cli.py", *arguments)
            return
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("doctor", "status", "finish", "test", "load", "sli", "serve", "metrics", "traffic"):
        commands.add_parser(name)
    commands.add_parser("offline").add_argument("kind", choices=["metrics"])
    commands.add_parser("first").add_argument("order", choices=["O-17", "O-42", "O-83"])
    start = commands.add_parser("start")
    start.add_argument("chapter", choices=[f"{i:02d}" for i in range(2, 15)])
    start.add_argument("--from", dest="source")
    args = parser.parse_args()
    action = args.command
    if action == "doctor":
        print("Python", platform.python_version())
        require(sys.version_info >= (3, 12), "Install Python 3.12 or later.")
        for filename in ["ch01/intro.py", "common.py"]:
            require(Path(filename).is_file(), "Extract the full ZIP first.")
        print("Lab root OK")
        return
    if action == "first":
        folder = make_run("01")
        invoke(folder, "ch01/intro.py", args.order)
        ACTIVE.write_text(folder.name)
        print("Run:", folder.name)
        print(f"Records: work/{folder.name}/requests.jsonl")
        return
    if action == "start":
        if int(args.chapter) >= 4:
            begin(args.chapter, args.source)
        elif args.chapter == "02":
            source = locate(args.source) if args.source else Path("fixtures/snapshot")
            if args.source:
                require((source / "chapter.txt").read_text() == "01", "Use a chapter 1 run.")
            import_records(source)
        else:
            if args.source:
                source = locate(args.source)
                require((source / "chapter.txt").read_text() == "02" and
                        (source / "saved.txt").exists(), "Finish chapter 2 first.")
            folder = make_run("03")
            if args.source:
                shutil.copytree(source, folder / "previous")
                (folder / "source.txt").write_text(source.name)
            else:
                (folder / "source.txt").write_text("snapshot")
            ACTIVE.write_text(folder.name)
            status(folder)
        return
    folder = current()
    chapter = (folder / "chapter.txt").read_text()
    if action == "status":
        status(folder)
        if chapter == "11":
            invoke(folder, "ch11/cli.py", "status")
    elif action in ("test", "finish"):
        if action == "finish":
            (folder / "saved.txt").unlink(missing_ok=True)
        require(any(Path("tests").glob(f"test_ch{chapter}*.py")), "No chapter tests.")
        invoke(folder, "-m", "unittest", "discover", "-s", "tests", "-p", f"test_ch{chapter}*.py")
        if action == "finish":
            if chapter == "14":
                from ch14.receipt import complete
                require(complete(folder), "Missing or changed handoff. Run lab.py handoff before finishing.")
            record(folder, chapter)
            (folder / "saved.txt").write_text(folder.name)
            print("Saved:", folder.name)
    elif chapter == "02" and action in ("load", "sli"):
        invoke(folder, "ch02/sli.py", action)
    elif chapter == "03" and action in ("serve", "load", "metrics", "offline", "traffic"):
        if action == "traffic":
            invoke(folder, "traffic.py")
            return
        invoke(folder, "ch03/metrics.py", action)
    else:
        parser.error("Check the current chapter with python lab.py status.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        if sys.argv[1:] != ["serve"]:
            raise
