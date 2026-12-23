"""Expose real SQLite statements and calibrate a fixed per-read delay.
Book: Chapter 9, section 9.1
Run: python ch09/cli.py calibrate
"""
import sqlite3
import statistics
import time


def experiment():
    db = sqlite3.connect(":memory:")
    db.execute("create table lines (line int, amount int)")
    db.executemany("insert into lines values (?,?)", [(n, n) for n in range(1, 9)])
    for delay, reread in [(0, False), (8, False), (8, True)]:
        samples = []
        for _ in range(8):
            log = []
            db.set_trace_callback(log.append)
            start = time.perf_counter()
            lines = db.execute("select line,amount from lines order by line").fetchall()
            time.sleep(delay / 1000)
            if reread:
                for line, _amount in lines:
                    db.execute("select amount from lines where line=?", (line,)).fetchone()
                    time.sleep(delay / 1000)
            samples.append((time.perf_counter() - start) * 1000)
        print(f"sql_ms={delay} reads={len(log)} median_ms={statistics.median(samples[1:]):.2f}")
        if reread:
            print(log[0], log[1], log[-1], sep="\n")
    db.close()
