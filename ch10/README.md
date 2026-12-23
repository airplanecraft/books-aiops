# A three-tool synthetic incident desk

Start in the companion root with Python 3.12. Run `python lab.py start 10` or pass `--from` with the saved chapter 9 run. Its judgment file stays in previous/. No personal or prior incident data enters inference.

Run `python lab.py inspect-tool metrics`. Use `python lab.py investigate --source manual --limit 3`, entering one JSON object per prompt. Example: `{"kind":"logs","incident":"lab-17"}`. Follow the log with a traces query. Inspect investigations.jsonl under the current run. Sources are recorded separately. Replay re-executes read-only functions against a fixed synthetic case.

Use `python lab.py save-tools`, `python lab.py test`, and `python lab.py finish` after editing and checking ch10/tools.py. The portable files are tools.py and investigations.jsonl. Re-run save-tools after any edit.
