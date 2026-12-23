"""Compare a real SQLite index change and a separately adjustable network delay.
Book: Chapter 9, section 9.5
Run: python ch09/cli.py search indexed 40
"""
import sqlite3
import statistics
import time


def run(index, network_ms, defect):
    db = sqlite3.connect(":memory:")
    db.execute("create table docs (id integer primary key, token text)")
    db.executemany("insert into docs values (?, ?)", ((i, f"term-{i}") for i in range(20000)))
    if index == "indexed":
        db.execute("create index by_token on docs(token)")
    if defect == "changed":
        db.execute("update docs set token='gone' where id=1700")
    query = "select id from docs where token=?"
    args = ("term-1700",)
    plan = db.execute("explain query plan " + query, args).fetchone()[-1]
    timings = []
    for _ in range(8):
        start = time.perf_counter()
        rows = db.execute(query, args).fetchall()
        time.sleep(network_ms / 1000)
        timings.append((time.perf_counter() - start) * 1000)
    db.close()
    valid = defect != "missing" and rows == [(1700,)]
    return dict(index=None if defect == "missing" else index, result=rows, plan=plan,
                network_ms=network_ms, median_ms=round(statistics.median(timings[1:]), 3),
                comparable=valid, reason="ok" if valid else "unknown version or unequal result")
