# AIOps, Step by Step

Download https://github.com/airplanecraft/books-aiops and extract the ZIP. Run commands in the folder containing lab.py.
Use Python 3.12. On macOS or Linux, run python3.12 -m venv .venv and
source .venv/bin/activate. On Windows use py -3.12 -m venv .venv and
replace python below with .\.venv\Scripts\python.exe in PowerShell.

## First run and handoff

    python lab.py doctor
    python lab.py first O-17
    python lab.py first O-42
    python lab.py first O-83
    python lab.py status

Write your conclusion in decision.txt next to the last requests.jsonl file.
Use the actual folder ID in place of run-003. Keep the original records intact.

    python lab.py start 02 --from run-003
    python lab.py load
    python lab.py sli
    python lab.py test
    python lab.py finish

For an independent start, use python lab.py start 02 without --from.
These are deterministic teaching inputs, not production timing measurements.


See LICENSE for the MIT terms.
