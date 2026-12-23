# Chapter 09 command reference

Choose the route for your platform. Run blocks individually, in the
directory indicated in the chapter. Some commands intentionally fail.
Replace sample run and plan identifiers with your own. Do not run all
blocks as a script. A new start changes the current exercise.

## Setup

```sh
python lab.py start 09
python lab.py status --mine
```

## 9.1

```sh
python lab.py calibrate
```

## 9.2

```sh
python lab.py case open amber
python lab.py evidence
```

```sh
python lab.py predict "If only C rereads, S stays fast."
python lab.py compare --order O-17
```

```sh
python lab.py dependency probe
python lab.py recommend "Check S readiness, then retest on S."
python lab.py rollback
python lab.py evidence
```

```sh
python lab.py judge "O-17 improved after rollback."
```

## 9.3

```sh
python lab.py case open blue
python lab.py evidence
python lab.py predict "Slow shipping should delay both."
python lab.py compare --order O-17
```

```sh
python lab.py dependency probe --timeout-ms 1
python lab.py dependency probe
```

```sh
python lab.py recommend "Probe shipping before switching."
```

## 9.4

```sh
python lab.py rollback
python lab.py evidence
```

```sh
python lab.py dependency restore
python lab.py evidence
```

```sh
python lab.py judge "S alone did not restore O-17."
python lab.py case close
```

## 9.5

```sh
python lab.py search scan 40
python lab.py search indexed 40
python lab.py search indexed 0
python lab.py search scan 0
```

```sh
python lab.py search indexed 0 --defect missing
python lab.py search indexed 0 --defect changed
```

```sh
python lab.py test
python lab.py finish
python lab.py status --mine
```
