# Chapter 02 command reference

Choose the route for your platform. Run blocks individually, in the
directory indicated in the chapter. Some commands intentionally fail.
Replace sample run and plan identifiers with your own. Do not run all
blocks as a script. A new start changes the current exercise.

## 2.1

```sh
python lab.py status
```

```sh
python lab.py start 02 --from run-003
```

```sh
python lab.py start 02
```

```sh
python lab.py load
```

## 2.4

```sh
python lab.py test
```

```sh
python lab.py test
```

```sh
python lab.py test
python lab.py sli
```

## 2.5

```sh
python solutions/ch02/upload.py work/run-004/uploads.csv
python -c "print(open('work/run-004/upload-budget.csv').read().strip())"
```

```sh
python lab.py finish
```
