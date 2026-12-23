# Comparing anomaly detectors
Use Python 3.12 in the lab root. Prepare platform-matched wheels while online:
`python -m pip download --only-binary=:all: -r ch05/requirements.lock -d wheels`.
On the target machine install with
`python -m pip install --no-index --find-links wheels -r ch05/requirements.lock`.
Start with `python lab.py start 05`. Optional: append `--from` and your saved
chapter 4 run ID. Use `python lab.py status` to locate this run.
Run `python lab.py series`, then `python lab.py detect demo`, `detect forest`,
`detect compare`, `detect preview`, and `detect batch` (prefix each with
`python lab.py`). The experiment generates synthetic measurements; seed 1729
and fixed model seed 17 keep the main series reproducible. Never use the saved
annotations to fit the forest. The transfer experiment uses seed 943.
`detections.csv` contains 240 scored minutes for each method, including
the statuses alert, normal or review. Filter method=forest_three for chapter 6.
`python lab.py test` runs boundary and accounting checks.
`python lab.py finish` saves the run. The reference bundle was exercised on
macOS arm64. Other platforms need their own compatible wheels.
