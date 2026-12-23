# Chapter 12 command reference

Choose the route for your platform. Run blocks individually, in the
directory indicated in the chapter. Some commands intentionally fail.
Replace sample run and plan identifiers with your own. Do not run all
blocks as a script. A new start changes the current exercise.

## 12.1

```sh
python lab.py start 12
# With prior work: python lab.py start 12 --from run-013
python lab.py status
python lab.py probe
```

```sh
python lab.py probe --sample live
```

## 12.2

```sh
python lab.py verify --windows 9 --replay interruptions
```

## 12.3

```sh
python lab.py handoff
python lab.py dependency-ack
python lab.py verify --windows 3
```

## 12.4

```sh
python lab.py timeline
```

```sh
python -m unittest discover -s tests -p test_ch12_recovery.py
python lab.py test
```

```sh
python lab.py finish
python lab.py status --mine
```

## 12.5

```sh
python lab.py wheels
python lab.py status --mine
python lab.py package --mine
```

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install --no-index --find-links wheels -r requirements.lock
python -c "import sys,sklearn; print(sys.executable,sklearn.__file__)"
python opspilot.pyz doctor
```

```powershell
function desk {
    .\.venv\Scripts\python.exe opspilot.pyz --db desk-review.sqlite @args
}
```

```sh
desk() { python opspilot.pyz --db desk-review.sqlite "$@"; }
desk import desk.json
desk status
desk detect --method mad
desk detect --method forest
desk correlate --group service
desk correlate --group "service,region"
desk investigate --source manual --tools "metrics,logs,traces"
```

```sh
desk plan
desk reject PLAN_A
desk apply PLAN_A
desk plan
desk approve PLAN_B
desk apply PLAN_B
desk probe
desk verify --windows 3
desk export
```

```sh
python check.py desk-review.bundle.json
```

```sh
python make_missing.py
python check.py missing.json
python check.py desk-review.bundle.json
```
