# Chapter 3 · Monitoring

Run from the folder containing lab.py. Start chapter 03 and install the locked
wheel before running the examples. Start the service in a separate terminal.

| File | Listing | Command | Evidence |
|---|---|---|---|
| instrumentation.py | 3.1, 3.2 | python lab.py serve | Request counters and duration buckets |
| metrics.py | — | python lab.py load | HTTP status totals |
| metrics.py | — | python lab.py metrics | Raw endpoint and local snapshot |
| metrics.py | — | python lab.py offline metrics | Snapshot summary |
| save.py | — | python ch03/save.py | Checked personal instrumentation and hash |
| search.py | 3.4 | python ch03/search.py | Pooled search error fraction |

The completed failure counter appears in listing 3.3. Answers are in
solutions/ch03/failure.py and solutions/ch03/weight.py.
