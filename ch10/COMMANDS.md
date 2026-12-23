# Chapter 10 command reference

Choose the route for your platform. Run blocks individually, in the
directory indicated in the chapter. Some commands intentionally fail.
Replace sample run and plan identifiers with your own. Do not run all
blocks as a script. A new start changes the current exercise.

## 10.1

```sh
python lab.py status --mine
python lab.py start 10
python lab.py inspect-tool metrics
```

```sh
python lab.py inspect-tool logs
python lab.py test
```

## 10.2

```sh
python lab.py investigate --source manual --limit 3
```

```sh
python lab.py investigate --source replay
python lab.py investigate --source replay --goal "Which metric changed?"
```

```sh
python lab.py investigate --source replay --case failure
```

```sh
python lab.py investigate --source local --limit 2
```

## 10.3

```sh
python lab.py investigate --source manual --limit 1
```

## 10.4

```sh
python lab.py investigate --source manual --limit 1
```

```sh
python lab.py test
```

```sh
python lab.py investigate --source replay --limit 1
python lab.py investigate --source replay --limit 2
```

## 10.5

```sh
python lab.py inspect-tool traces
python solutions/ch10/ownership.py
python lab.py test
```

```sh
python lab.py save-tools
python lab.py status
```

```sh
python lab.py test
python lab.py finish
python lab.py status --mine
```
