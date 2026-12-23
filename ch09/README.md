# Isolating latency across two night shifts

Use Python 3.12 and the standard library. Work from the companion root. All HTTP calls use loopback. The chapter 8 release archives are included. If the previous run supplies an artifacts directory, the chapter uses those archives instead.

Start with `python lab.py start 09`, then `python lab.py calibrate`. Open a night with `python lab.py case open amber` or `python lab.py case open blue`. Supply your own words to `predict`, `recommend` and `judge`. Compare using `compare --order O-17`, investigate using `dependency probe`, switch using `rollback`, and restore shipping using `dependency restore`. Prefix each command with `python lab.py`. Close with `python lab.py case close`.

Every case has a numbered directory under the current run's cases folder. Inspect original-settings.json, artifacts/manifest.json and events.jsonl for raw observations. Your personal judgment.jsonl is at the run root. Keep the original entry even when your prediction fails. New nights preserve earlier evidence.
