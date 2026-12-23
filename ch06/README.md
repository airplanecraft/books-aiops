# Alert noise and event correlation

From the code root, activate Python 3.12, then run the following commands. The offline route requires only the standard library.

```sh
python lab.py start 06
python lab.py offline alerts
python lab.py episodes
python lab.py correlate --mode time
python lab.py correlate --mode topology
python lab.py test
python lab.py finish
```

Use the previous run with `start 06 --from run-XXX`. The episode importer prefers previous/detections.csv and otherwise uses the included teaching fixture. To specify a file explicitly, use `episodes --input PATH`.

| File | Listing | Use |
|---|---|---|
| rules.yml | 6.1 | Evaluate two durations on the same gauge. |
| events.py | 6.2 | Preserve repeated updates and recovery boundaries. |
| events.py | 6.3 | Compare region, version and dependency constraints. |
| manager.yml | — | Group notifications by region and inhibit dependent retries. |
| recordings/full.json, split.json | — | Replay the recorded API snapshots and webhook payloads. |

For a local live run, install Docker Engine with Compose and obtain the pinned images in stack.yml. Run `python ch06/live.py lab06-live`, then `python lab.py alerts --recording lab06-live`. It creates two disposable internal networks in succession, with no published ports. It needs no external account, messaging receiver or Python package. The second run changes the notification grouping key for the two eastern alerts. Received timestamps and repeat counts can vary between live runs.

The CLI writes events.json, alert-rows.json, and correlation-rule.json into the active run. On the included seven-row batch, topology mode prints `raw=7 candidates=4`. For another batch use `correlate --input path.csv`; confirmed.json is an assessment key only for the original batch.

For reuse, call `correlate(rows, edges, window=30, mode="topology")` in events.py. Supply unique string id, integer second, service, region and version. Each edge is a pair of service names. Results contain event_id, first_second and raw_ids. The rule file stores edges, window and mode and can be passed via keyword unpacking.

Exercises and runnable reference answers are in solutions/ch06/regions.py and solutions/ch06/windows.py.
