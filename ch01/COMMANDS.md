# Chapter 01 command reference

Choose the route for your platform. Run blocks individually, in the
directory indicated in the chapter. Some commands intentionally fail.
Replace sample run and plan identifiers with your own. Do not run all
blocks as a script. A new start changes the current exercise.

## 1.3

```sh
python3.12 --version
python3.12 -m venv .venv
source .venv/bin/activate
python -c "import sys; print(sys.executable)"
```

```powershell
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -c "import sys; print(sys.executable)"
```

```powershell
.\.venv\Scripts\python.exe lab.py doctor
```

```sh
python lab.py doctor
python lab.py first O-17
```

## 1.4

```sh
python lab.py first O-42
python lab.py status
```

```sh
python ch01/fingerprint.py
```

## 1.5

```sh
python lab.py first O-83
python lab.py status
```
