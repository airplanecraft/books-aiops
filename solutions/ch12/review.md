# Independent desk review

In transfer, create a new database with python opspilot.pyz --db desk2-review.sqlite import desk2.json. Use that database for every command. Compare both detector methods and both grouping keys. Query metrics, logs and traces manually, and record the identifiers printed for this incident. Reject the first plan, try to apply it and verify zero writes. Generate a fresh plan, approve that identifier and apply it. Record the single write. Probe the resulting receipt, resolve a remaining dependency delay through its simulated owner if necessary, verify three windows and export.

Run python check.py desk2-review.bundle.json. Record its output. Remove the blocked event from a copy only. Run the checker against that copy, note its nonzero exit status, and retain the original for a second check. A blocked attempt is part of the evidence even though it leaves the route unchanged.
