# Chapter 07 command reference

Choose the route for your platform. Run blocks individually, in the
directory indicated in the chapter. Some commands intentionally fail.
Replace sample run and plan identifiers with your own. Do not run all
blocks as a script. A new start changes the current exercise.

## 7.1

```sh
python lab.py start 07
python lab.py preview
```

```sh
python lab.py preview --privacy
```

## 7.2

```sh
python lab.py ask --source replay
```

```sh
python lab.py preview --changed
python lab.py ask --source replay --changed
```

## 7.3

```sh
python lab.py ask --source replay
python lab.py verify
```

```sh
python lab.py verify --manual manual.json
python lab.py verify --manual manual.json --probe missing
python lab.py verify --manual manual.json --probe foreign
python lab.py verify --manual manual.json --probe value
```

## 7.4

```sh
python lab.py preview
python lab.py ask --source local --confirm-synthetic
python lab.py verify
```

```sh
python lab.py preview --changed
python lab.py ask --source local --changed --confirm-synthetic
python lab.py verify --changed
```

## 7.5

```sh
python lab.py preview --case cache
```

```sh
python lab.py check-handoff
python lab.py ask --case cache --source replay
python lab.py verify --case cache
```

```sh
python lab.py check-handoff
python lab.py test
python lab.py finish
python lab.py status --mine
```
