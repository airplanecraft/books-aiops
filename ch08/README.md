# Local delivery lab

Use Python 3.12 and Git. From the directory containing lab.py run `python lab.py start 08`, then `python lab.py repo init`. Edit and commit only inside the printed repository. In its contract.py add a comparison of all eight ordered lines. Run `python lab.py ci` from the lab root. A failed check leaves the last successful packages unchanged.

Run `python lab.py pair up`, `python lab.py pair status`, `python lab.py route canary`, then `python lab.py probe --sequence 4`. The pair uses four loopback ports. `pair ready --group S --state off` makes stable unavailable. Restore it with `--state on` before `route stable`. Save the manifest and responses. Stop this run with `python lab.py pair down`.

The separate search exercise uses short-lived ZIP applications. Run `search open`, `search inspect`, `search rollback`, `search align`, `search reload`, then `search rollback` via lab.py. The first rollback must fail. Compare actual version and digest, not just the hit. The saved personal file is contract.py in the run root. Run `python lab.py finish` after checking it.

For a new independent night copy the entire artifacts directory without changing it. Set OPS_RUN to its parent and invoke ch08/cli.py as a subprocess. The manifest maps S/C to commit and artifact. Pair up accepts --row-check on/off, --sql-ms, --shipping-ms. Pair shipping --ms changes the common dependency. Each /order makes a real SQLite read and local HTTP quote. Read overhead and quote delay are synthetic settings; their wall times include host overhead.
