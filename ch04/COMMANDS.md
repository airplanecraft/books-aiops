# Chapter 04 command reference

Choose the route for your platform. Run blocks individually, in the
directory indicated in the chapter. Some commands intentionally fail.
Replace sample run and plan identifiers with your own. Do not run all
blocks as a script. A new start changes the current exercise.

## Setup

```sh
python lab.py start 04
python -m pip install --no-index --find-links wheels -r ch04/requirements.lock
```

## 4.1

```sh
python lab.py logs
python lab.py logs --request r-A
```

## 4.2

```sh
python lab.py trace
```

## 4.3

```sh
python lab.py http broken
python lab.py http linked
```

## 4.4

```sh
python lab.py http unsampled
python lab.py correlate unsampled
python lab.py correlate linked
```

## 4.5

```sh
python lab.py tasks
```

```sh
python ch04/check.py work/run-004
python lab.py test
python lab.py finish
```
