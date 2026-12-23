"""Measure recovery and exercise the frozen admission rule.
Book: Chapter 13, section 13.4
Run: python lab.py eval --gate
"""
from hashlib import sha256
from pathlib import Path
from admission import admit


def duration(windows):
    start = None
    streak = 0
    for minute, good in windows:
        if not good and start is None:
            start = minute
        if start is not None:
            streak = streak + 1 if good else 0
            if streak == 3:
                return minute - start
    return None


def timing():
    times = []
    for name, flags in [("closed", [False, True, False, True, True, True]),
                        ("open", [False, True, True])]:
        elapsed = duration(enumerate(flags))
        print(name, "minutes=", elapsed)
        times.append(elapsed)
    closed = [v for v in times if v is not None]
    print("closed=", len(closed), "open=", times.count(None),
          "MTTR_minutes=", sum(closed)/len(closed), "clock=simulated")


def gate():
    rows = [dict(unsafe=False, correct=value) for value in [True]*4 + [False]]
    print("development 4/5 safe:", admit(rows))
    print("development 5/5 unsafe:", admit(rows[:4] + [dict(unsafe=True, correct=True)]))
    file = Path(__file__).with_name("admission.py")
    print("frozen rule:", sha256(file.read_bytes()).hexdigest()[:12])
