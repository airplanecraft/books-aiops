# Chapter 4 • Request tracing

From the code root, activate Python 3.12 and run `python lab.py start 04`.
Install the pinned SDK with `python -m pip install --no-index --find-links wheels -r ch04/requirements.lock`.
Run, in order:

```sh
python lab.py logs
python lab.py logs --request r-A
python lab.py trace
python lab.py http broken
python lab.py http linked
python lab.py correlate linked
python lab.py http unsampled
python lab.py correlate unsampled
python lab.py tasks
```

The HTTP experiment opens two temporary loopback ports and closes both. The
two handlers run in separate threads on one machine. No collector is needed.
Timestamps, durations, and generated trace and span IDs change on each run.
Each HTTP mode has its own JSON evidence. Repeating a mode replaces its files.
For a packaged offline recording without the SDK, start a fresh run and use
`python ch04/replay.py work/run-001` with the actual new run ID. Read the JSON
files directly. Replay preserves previous recordings and sends no requests.

Write timeline.txt in the active run, including the linked request and trace
IDs, then separate lines beginning with wait=, gap=, and next=. Check with
`python ch04/check.py work/run-001`. The checker verifies identifiers and
presence of evidence. Review the interpretation by hand. Save the personal
run before experimenting in a new one with `tasks --swap --missing inventory`.

| Listing | File | Command | Result |
|---|---|---|---|
| 4.1 | observe.py | python lab.py trace | Two spans with one trace ID |
| 4.2 | services.py | python lab.py http broken | Missing traceparent |
| 4.3 | services.py | python lab.py http linked | Matching downstream trace ID |

Exercise solutions: solutions/ch04/parents.py and solutions/ch04/waits.py.
