# Chapter 08 command reference
Choose the route for your platform. Run blocks individually, in the
directory indicated in the chapter. Some commands intentionally fail.
Replace sample run and plan identifiers with your own. Do not run all
blocks as a script. A new start changes the current exercise.
## 8.1
```sh
git --version
python lab.py start 08
python lab.py repo init
```
```sh
git rev-parse --show-toplevel
git status --short
git log -2 --oneline
```
```sh
git status --short
git diff README.md
```
```sh
python lab.py ci
```
```sh
git add README.md
git diff --cached
git commit -m "Update check"
git status --short
git log -1 --oneline
```
## 8.2
```sh
git diff contract.py
git add contract.py
git commit -m "Check all eight rows"
git status --short
```
```sh
git add contract.py
git commit -m "Try a seven-line expectation"
git status --short
```
```sh
python lab.py ci
```
## 8.3
```sh
python lab.py pair up
python lab.py pair status
python lab.py probe --sequence 1
```
```sh
python lab.py pair ready --group C --state off
python lab.py pair status
python lab.py route canary
```
```sh
python lab.py pair ready --group C --state on
python lab.py pair status
```
## 8.4
```sh
python lab.py route canary
python lab.py probe --sequence 1
python lab.py probe --sequence 2
python lab.py probe --sequence 3
python lab.py probe --sequence 4
```
```sh
python lab.py pair ready --group S --state off
python lab.py route stable
python lab.py pair status
```
```sh
python lab.py pair ready --group S --state on
python lab.py route stable
python lab.py probe --sequence 4
```
## 8.5
```sh
python lab.py search open
python lab.py search inspect
```
```sh
python lab.py search align
python lab.py search rollback
```
```sh
python lab.py search reload
python lab.py search rollback
python lab.py search inspect
python lab.py pair down
```
```sh
python lab.py test
python lab.py finish
python lab.py status --mine
```