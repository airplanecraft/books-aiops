# Approved traffic switches

Use Python 3.12 with its built-in SQLite module. Start in the extracted code root. No network, accounts, third-party packages or model are required.

1. Run `python lab.py start 11` and `python lab.py evidence`. Edit the generated run's policy.py. Keep a backup next to it.
2. Save `{"target":"C"}` as request.json. Compare `python lab.py plan --dry-run --request request.json` with `python lab.py plan --request request.json`. Reject the real plan with `python lab.py reject P001`; use the ID actually printed.
3. Generate a fresh plan with `python lab.py plan`, approve it, run `python lab.py release`, then try applying the old approval. Inspect status and history.
4. Run `python ch11/demo.py` for independent boundary databases and two competing writers. Generate and approve a fresh plan. Apply with `--lose-response`, retry the identical ID, and retry with `--target C`.
5. Start a fresh chapter 11 run for the queue. Run `python lab.py readiness down` and attempt an approved switch. Restore with `python lab.py readiness up`, obtain a new approval and apply it. Check zero writes on denial and one on success.
6. Run `python lab.py export-control`, `python lab.py test`, `python lab.py finish` and `python lab.py status --mine`. The deliverables are policy.py and approval-ledger.json in the active run. Preserve the original database for inspection.
