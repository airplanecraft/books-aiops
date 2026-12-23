"""Verify the personal failure counter and retain the matching implementation.
Book: Chapter 3, section 3.1
Run: python ch03/save.py
"""
from hashlib import sha256
from pathlib import Path

from instrumentation import record, registry


def main() -> None:
    folder = Path("work") / Path("work/active.txt").read_text().strip()
    if (folder / "chapter.txt").read_text().strip() != "03":
        raise SystemExit("Start chapter 03 first.")
    name = "ops_failed_requests_total"
    before = registry.get_sample_value(name)
    if before is None:
        raise SystemExit("Add ops_failed_requests to instrumentation.py first.")
    for outcome, expected in (("error", before + 1), ("ok", before + 1), ("ok", before + 1)):
        record(outcome, 0.01)
        original = registry.get_sample_value("ops_requests_total", {"result": "error"})
        if registry.get_sample_value(name) != expected or original != expected:
            raise SystemExit(f"Incorrect failure count after {outcome}.")
    content = Path(__file__).with_name("instrumentation.py").read_bytes()
    (folder / "instrumentation.py").write_bytes(content)
    print("Personal failure counter passed. SHA256:", sha256(content).hexdigest())


if __name__ == "__main__":
    main()
