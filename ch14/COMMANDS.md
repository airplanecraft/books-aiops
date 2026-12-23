# Chapter 14 command reference

Choose the route for your platform. Run blocks individually, in the
directory indicated in the chapter. Some commands intentionally fail.
Replace sample run and plan identifiers with your own. Do not run all
blocks as a script. A new start changes the current exercise.

## 14.1

```sh
python opspilot.pyz doctor
python opspilot.pyz --help
```

## 14.4

```sh
python ch14/acceptance.py ../transfer ../transfer/stock.bundle.json
```

## 14.5

```sh
python ch14/worksheet.py ../transfer/stock.bundle.json h.json
```

```sh
python lab.py start 14
python lab.py handoff ../transfer ../transfer/stock.bundle.json h.json r.md
python lab.py status
python lab.py finish
```
