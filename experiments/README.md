# Reproduce the experiments

Use Linux x86-64, Python 3.12, g++ and the root requirements. From the repository root, run the following in a fresh workspace after installing the packages.

```sh
python setup_lab.py
export PYTHONPATH="$PWD"
export OPENBLAS_NUM_THREADS=1
mkdir -p work
cp experiments/*.py experiments/*.cpp experiments/*.sh walk_first_*.json work/
cd work
sh build_native.sh
python independent.py
python extend.py
python adapt.py
python summary.py
python risk.py
python score.py
```

The independent search samples 42 candidates per round and continues up to 100 rounds for unsuccessful seeds. Transfer tests six candidates per round for up to 12 rounds. Seeds are 41, 42 and 43. Times depend on the host. The native loop measures the final second at physics resolution and the Python loop uses sampled history.

The risk script saves predictions before running both settings. For a given push strength and direction the estimated risk is (failures + 1) / (trials + 2). Both the timing and the outcome of each new trial are excluded from this estimate. See trials.csv and matched.csv in work for regenerated data.

## Script guide

| File | What it does |
|---|---|
| build_native.sh and c.cpp | Build the Linux controller used for independent walking practice. |
| independent.py | Test 15 gait settings for up to 40 rounds per seed. |
| extend.py | Resume unsuccessful runs up to 100 total rounds. |
| adapt.py | Copy the H1 network and search five T1 motor settings. |
| summary.py | Export individual attempts and print counts and CPU time by run. |
| risk.py | Estimate risk from earlier results and simulate 48 new pairs. |
| score.py | Compare predicted and observed outcomes and export the paired results. |

Use a fresh work directory for each run. The published walking table has one row per run, while the generated trials.csv has one row per attempt. The original summary uses extended runs for seeds 41 and 42 and the initial run for seed 43. Check which seeds passed before comparing files if your results differ.
