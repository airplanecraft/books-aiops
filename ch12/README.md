# Checkout recovery desk

Start a synthetic case from the code root with `python lab.py start 12`. Run `probe`, `probe --sample live`, `handoff`, `dependency-ack`, `verify --windows 3`, and `timeline` through lab.py. Logs are stored in response.json inside your run. Replay a separate interrupted sequence with `python lab.py verify --windows 9 --replay interruptions`. The desk and regression tests use the standard library. The transfer build needs the locked wheels supplied by the book.

Before finish, edit and check ch12/recovery.py and tests/test_ch12_recovery.py. Run `python lab.py test` and `python lab.py finish`. Use `python lab.py status --mine` to identify missing prior work before packaging.
