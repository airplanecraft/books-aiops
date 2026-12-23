# Chapter 11 command reference

Choose the route for your platform. Run blocks individually, in the
directory indicated in the chapter. Some commands intentionally fail.
Replace sample run and plan identifiers with your own. Do not run all
blocks as a script. A new start changes the current exercise.

## 11.1

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python lab.py doctor
python lab.py start 11
python lab.py evidence
python lab.py status --mine
```

```sh
python lab.py plan --dry-run --request request.json
python lab.py approve P001
python lab.py status
```

## 11.2

```sh
python lab.py plan --request request.json
python lab.py reject P001
python lab.py apply P001
python lab.py plan
python lab.py approve P002
python lab.py history
```

## 11.3

```sh
python lab.py release
python lab.py apply P002
python lab.py status
```

```sh
python ch11/demo.py
```

## 11.4

```sh
python lab.py plan
python lab.py approve P003
python lab.py apply P003 --lose-response
python lab.py status
python lab.py history
python lab.py apply P003
python lab.py apply P003 --target C
```

## 11.5

```sh
python lab.py readiness down
python lab.py plan
python lab.py approve P001
python lab.py apply P001
python lab.py status
python lab.py readiness up
python lab.py plan
python lab.py approve P002
python lab.py apply P002
python lab.py export-control
```

```sh
python lab.py finish
python lab.py status --mine
```
