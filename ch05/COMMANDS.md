# Chapter 05 command reference

Choose the route for your platform. Run blocks individually, in the
directory indicated in the chapter. Some commands intentionally fail.
Replace sample run and plan identifiers with your own. Do not run all
blocks as a script. A new start changes the current exercise.

## 5.1

```sh
python3.12 -m venv .venv
source .venv/bin/activate
```

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

```sh
python lab.py doctor
python lab.py start 05
python lab.py status
```

```sh
python -m pip install --no-index --find-links wheels -r ch05/requirements.lock
python -c "import sys,sklearn; print(sys.executable,sklearn.__version__)"
```

```sh
python -m pip download --only-binary=:all: -r ch05/requirements.lock -d wheels
```

```sh
python lab.py detect forest
python lab.py series
```

## 5.2

```sh
python lab.py detect demo
```

## 5.3

```sh
python lab.py detect forest
```

## 5.4

```sh
python lab.py detect compare
```

## 5.5

```sh
python lab.py detect preview
```

```sh
python lab.py detect batch
```

```sh
python lab.py test
python lab.py finish
```
