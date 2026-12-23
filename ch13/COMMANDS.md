# Chapter 13 command reference

Choose the route for your platform. Run blocks individually, in the
directory indicated in the chapter. Some commands intentionally fail.
Replace sample run and plan identifiers with your own. Do not run all
blocks as a script. A new start changes the current exercise.

## 13.1

```sh
python lab.py status
python lab.py status --mine
python lab.py start 13 --from run-014
```

## 13.2

```sh
python lab.py eval --split
```

## 13.3

```sh
python lab.py eval --sources
python lab.py eval --baseline
python lab.py eval --pair
```

## 13.4

```sh
python lab.py eval --timing
```

## 13.5

```sh
python lab.py eval --gate
```

```sh
python lab.py test
python lab.py eval --holdout
```

```sh
python lab.py eval --freeze
python lab.py eval --holdout
```

```sh
python lab.py finish
python lab.py status --mine
python lab.py wheels
python lab.py package --mine
```

```sh
# macOS / Linux
python3.12 -m venv .venv
source .venv/bin/activate
```

```powershell
# Windows PowerShell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

```sh
python -m pip install --no-index --find-links wheels -r requirements.lock
python -c "import sys,sklearn; print(sys.executable,sklearn.__file__)"
python opspilot.pyz doctor
python opspilot.pyz import desk.json
python opspilot.pyz status
python opspilot.pyz eval --pair
```
