# Chapter 06 command reference

Choose the route for your platform. Run blocks individually, in the
directory indicated in the chapter. Some commands intentionally fail.
Replace sample run and plan identifiers with your own. Do not run all
blocks as a script. A new start changes the current exercise.

## 6.1

```sh
python lab.py start 06
python lab.py alerts
```

```sh
python ch06/check_rules.py
```

## 6.2

```sh
python lab.py episodes
```

## 6.3

```sh
docker version
docker compose version
python ch06/live.py lab06-live
python lab.py alerts --recording lab06-live
```

```sh
python lab.py offline alerts
```

## 6.4

```sh
python lab.py correlate --mode time
```

```sh
python lab.py correlate --mode topology
```

## 6.5

```sh
python lab.py correlate --window -1
python lab.py correlate --mode topology --window 30
python lab.py test
```
