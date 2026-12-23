# Inventory handoff

Use a completed personal transfer from chapter 13, its matching Python 3.12 environment and the synthetic stock input. Run every inventory command with --db stock.sqlite before its subcommand. The default database holds the chapter 13 desk case. This directory runs independent acceptance and a human comparison. From the code root:

- `python ch14/acceptance.py ../transfer ../transfer/stock.bundle.json` checks the original and four counterexamples using the supplied checker in a temporary directory.
- `python ch14/worksheet.py ../transfer/stock.bundle.json human.json` prepares a verdict-free worksheet. A second reader uses the contract, the actual client replies and a clock. For each row, enter a boolean verdict, integer seconds waiting for more information, and a boolean handoff decision. Do not count elapsed service milliseconds as operator waiting time.
- Write the investigation, evidence IDs, decision, comparator design, source attribution and deployment recommendation in handoff.md. Report unavailable measures explicitly.
- `python lab.py start 14` opens a run. `python lab.py handoff ../transfer ../transfer/stock.bundle.json human.json handoff.md` validates and copies the deliverables. Use `python lab.py finish` to archive the chapter after reading comparison.json.
