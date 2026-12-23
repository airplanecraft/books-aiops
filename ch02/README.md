# Reliability indicators and baselines

From the extracted lab root, run the commands in order.
Use the saved Chapter 1 run ID after `--from` if you have one.
Omit that option to use the included snapshot.

```sh
python lab.py start 02
python lab.py load
python lab.py test
python lab.py sli
python lab.py status
```

Open the directory printed by status. The import keeps both O-83
responses. In this order exercise, a latency equal to the alert
threshold triggers the alert. The separate queue exercise accepts
latencies up to and including 150 simulated milliseconds.

The generator simulates a single server. The two one-second arrival
windows contain ten and twenty requests. Each request occupies the
server for 60 milliseconds. The fourth arrival
of each window returns 503; the others return 200.
See load.csv for individual rows and budget.csv for the combined
latency-and-success objective. The simulation does not measure CPU.

Use the directory printed by status in place of work/run-004 below.

```sh
python solutions/ch02/upload.py work/run-004/uploads.csv
python lab.py finish
```

The reference writes upload-budget.csv beside uploads.csv.
To repeat the editing experiment, back up ch02/sli.py and replace
the final subscript in percentile95 with rank. Run the tests, restore
the original file, and run them again. Keep the saved run ID for Chapter 3.
