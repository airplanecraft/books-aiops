# Evidence-bound triage
From the code root run `python lab.py start 07`. For a saved chapter 6 run, append `--from run-NNN` with its actual number. Use `preview --previous` for that copy. Commands below follow `python lab.py`.

* `preview --privacy` shows a synthetic extended log before and after redaction. `preview` selects E001 from the separate chapter 6 snapshot.
* `ask --source replay` reads a local capture without contacting a model. `verify` checks the claims. `ask --source replay --changed` intentionally refuses the old capture.
* `verify --manual PATH` checks your JSON object using observations, candidate and next_check. Append `--previous` for chapter 6 input. Use `--probe foreign`, `--probe missing` or `--probe value` to challenge your verifier.
* Optional local inference uses only bundled synthetic inputs, a running local Ollama and installed qwen3:4b. Inspect `preview` then `ask --source local --confirm-synthetic`. Repeat the preview and confirmation with `--changed` to omit Q3. Save any answer you want to retain before asking again. Each run has a budget of three attempts. Usage goes into usage.jsonl.
* `preview --case cache` presents the transfer exercise. Write handoff.json in the current run, then use `check-handoff`. Inspect the independently captured model answer with `ask --case cache --source replay` and `verify --case cache`.
* Personal files are ch07/triage.py and the manually written handoff.json. Run `test` and `finish` to save them. The code uses only the Python standard library.
