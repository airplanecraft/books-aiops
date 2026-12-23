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

## Monitoring

    python lab.py start 03
    python -m pip install --no-index --find-links wheels -r requirements.lock
    python lab.py offline metrics

For fresh local data run python lab.py serve and leave it running.
In a second terminal, activate the same environment, then run python lab.py load
and python lab.py metrics. Stop the foreground server with Ctrl+C.
The optional two-worker lab needs Docker with Compose.

    docker compose -f monitor.yml up -d --wait
    python lab.py traffic
    docker compose -f monitor.yml down

Keep the stack running while inspecting Prometheus on port 18909 and Grafana
on 18300. Use only on a private local machine. Anonymous editing is enabled.
Keep the loopback bindings. Shut down the stack when finished. Each chapter
has its own README. Reference exercises are under solutions. After completing each exercise, run
`python lab.py test` in the active chapter, then `python lab.py finish`.
Keep the original environment for chapters 1-14. Use a fresh environment
for every portable copy. Find exact terminal blocks in chNN/COMMANDS.md.
Read one block at a time, following the directory changes in the book.

The original examples are under the MIT license in LICENSE. The unmodified
prometheus-client wheel in wheels retains its own license and metadata.

See LICENSE for the MIT terms.

## Continue with a single request

Use Python 3.12. Run `python lab.py start 04` to practice with fresh inputs.
To keep a previous chapter, first run `python lab.py finish`, then supply its
printed ID, e.g. `python lab.py start 04 --from run-005`. Personal evidence
is copied into project/ after a successful test if the chapter files exist.
`python lab.py status --mine` lists both tested files and missing work.
Chapter-specific commands run in the active chapter. See ch04/README.md for
the offline installation and the local HTTP test. Chapter tags use ch01, ch02,
and so on. Each tag is a snapshot of the code available at that point.

## Detector lab

Run `python lab.py wheels` while online. See ch05/README.md to install from
your local wheels directory. Keep this directory for the transfer test. The
native wheels must match the operating system, architecture and Python version.
Use `python lab.py start 05`, `python lab.py series`, then
`python lab.py detect compare`. Inspect the validation and test splits before
choosing a detector. Save your detections with `python lab.py finish`.

## Alert correlation

Run `python lab.py start 06` with the optional previous ID. Run
`python lab.py alerts`, `python lab.py episodes` and `python lab.py correlate`.
The default replay uses real Prometheus and Alertmanager recordings.
See ch06/README.md for the isolated live lab and the correlation contract.

## Model triage

The default path uses recorded responses and no API key. Run
`python lab.py start 07`, `python lab.py preview`, `python lab.py ask --source replay`
and `python lab.py verify`. Keep the rejected fields. Optional live inference
uses only local qwen3:4b through gateway.py. Use only the bundled synthetic
exercises. The manual cache and the response schema are in ch07/README.md.

## Delivery and diagnosis

Start 08 before running `python lab.py repo init`. This exercise uses a
disposable Git repository. Check the contract on both versions before
routing any probes. Close the processes with `python lab.py pair down`.
In 09 compare amber and blue. Record a prediction, recommendation and
judgment for each case. Run `python lab.py case close` after each one.

## Investigation

In 10 compare `python lab.py investigate --source manual` with
`python lab.py investigate --source replay --case failure` and
`python lab.py investigate --source replay`. The two recordings have
different sets of eligible proposals. See ch10/README.md for details.
Run `python lab.py save-tools` before finishing.

## Approval control

Run `python lab.py start 11` and follow ch11/README.md. This transaction
changes a local SQLite route only. Compare a rejected plan and a newly
approved one. Inspect the ledger after retrying a lost response.

## Recovery and transfer

In chapter 12 compare a correct total with a wrong item, then verify a
streak of healthy windows. Run `python lab.py status --mine` to see which
earlier chapters are missing. Complete the chapter exercises first.
Use `python lab.py wheels` while online on the target platform, then
`python lab.py package --mine`. Copy the whole work/transfer-12 directory
outside the source tree. In the copy, create a new Python 3.12 environment,
activate it and run:

    python -m pip install --no-index --find-links wheels -r requirements.lock
    python opspilot.pyz doctor
    python opspilot.pyz --help

Do not copy a virtual environment or reuse a previous database. The input
files describe synthetic windows, not live services. The checker compares
exercise evidence with local references. It does not authenticate an
untrusted submission. Run only your own build and trusted example files.

## Paired evaluation

In chapter 13 run the comparison and freeze the tested decision rule
before opening the held-out cases. See ch13/README.md. After finishing,
package again. Use work/transfer-13 in a fresh sibling folder named
transfer. Keep the earlier folder separately. Repeat the offline setup above.
The evaluation replays fixed choices. It cannot measure live model benefit.

## Inventory capstone

In the new transfer folder, use a separate stock.sqlite database.
The application works offline, without model credentials. Return to the
source root for chapter 14 and follow ch14/README.md to audit the handoff.
Preserve the original observations. A second reader must make independent
decisions for a human comparison. Report unavailable measurements as unknown.
The local demonstration does not establish production reliability.

Tags ch01 through ch14 are cumulative teaching checkpoints.
Use the complete main snapshot for the printed book, including later
cross-chapter fixes. Keep your work and project folders out of Git.
