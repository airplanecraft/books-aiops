# Chapter 03 command reference

Choose the route for your platform. Run blocks individually, in the
directory indicated in the chapter. Some commands intentionally fail.
Replace sample run and plan identifiers with your own. Do not run all
blocks as a script. A new start changes the current exercise.

## 3.1

```sh
python lab.py start 03
python -m pip install --no-index --find-links wheels -r requirements.lock
python lab.py serve
```

```sh
python lab.py status
python lab.py load
python lab.py metrics
```

```sh
python ch03/save.py
python lab.py test
```

## 3.2

```sh
docker version
docker compose version
docker compose -f monitor.yml config
docker compose -f monitor.yml up -d --wait
docker compose -f monitor.yml ps
```

```sh
docker compose -f monitor.yml stop slow
```

```sh
docker compose -f monitor.yml start slow
docker compose -f monitor.yml ps
```

```sh
python lab.py offline metrics
```

## 3.3

```sh
python lab.py traffic
```

```sh
python ch03/window.py
```

## 3.5

```sh
python ch03/search.py
```

```sh
docker compose -f monitor.yml down
```
