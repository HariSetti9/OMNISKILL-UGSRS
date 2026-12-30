# OMNISKILL

**Walking skill transfer from Unitree H1 to Booster T1 in MuJoCo**

Setti Appalanaidu · Marwadi University · UGSRS 2027

Booster T1 is a different humanoid from Unitree H1. Can it reuse H1’s walking instructions? We tested how much practice T1 needed to walk two metres and whether past falls helped it choose motor settings before a push.

**Main finding.** With H1’s walking file, T1 passed in all three practice runs, using 6 to 18 attempts per run. We kept the walking network unchanged and tuned T1’s motors. On a separate balance test, choosing settings by estimated risk added one pass in 48 cases.

**New to robotics?** Read [How the algorithms work](ALGORITHMS.txt) for a plain-English explanation of what T1 copies, how it practises and how we estimate the chance of a fall. Test 8 shows the calculation step by step.

[Run the demo](#run-the-demo-on-windows) · [Walking results](#experiment-1-walking-without-a-push) · [Push results](#experiment-2-balance-after-a-push) · [Repeat the experiments](experiments/README.md)

## Research question

> Can a robot predict whether acquiring another robot’s learned skill is safer, more beneficial and computationally cheaper than learning independently, and reuse that skill without retraining?

The study measures practice and computing time after the fact. The prediction concerns the risk of failing a push test under two motor settings. Predicting the full cost and safety of transfer versus independent learning remains open.

## Run the demo on Windows

Use a desktop with OpenGL support, Git and 64-bit Python 3.12 with the Python launcher. For installation commands, see the [Windows setup guide](OMNISKILL_Windows_Setup.txt).

Open **Command Prompt** and run these commands once.

```bat
cd /d "%USERPROFILE%" && git clone --single-branch --branch main https://github.com/HariSetti9/OMNISKILL-UGSRS.git
cd /d "%USERPROFILE%\OMNISKILL-UGSRS" && RUN.cmd
```

The first launch needs internet access. It creates a local Python environment, installs the packages and downloads the T1 model. After setup, use the second line alone to run offline. If you previously cloned into another folder, use that folder instead.

To update an existing installation, close the two windows and run

```bat
cd /d "%USERPROFILE%\OMNISKILL-UGSRS" && git pull --ff-only origin main && RUN.cmd
```

### What to watch

The simulation and controls open in separate windows. Start with **Watch H1 walk** and follow the numbered button. The app runs the movements live and displays saved experiment records. Training and the 48-case evaluation run separately.

| Steps | What happens | What to look for |
|---|---|---|
| 1–3 | Watch H1 walk and inspect the file. | Sensor readings and recent movements guide ten leg targets. |
| 4–5 | Inspect T1 and review earlier falls. | T1’s standing pose shows its starting state. It does not count as a walking attempt. |
| 6 | Copy the H1 file to the session folder. | The app compares every byte of the two files. |
| 7–9 | Try the earlier settings, then inspect the changes. | Watch the feet before the push. Check how the hips and ankles respond to a lean. |
| 10–11 | Repeat the push and review 100 paired tests. | The chosen example shows a fall followed by a successful walk. The full results include cases where the change hurt. |

The live example schedules a forward push at 4.452 seconds for 0.12 seconds. Its strength is 4 newtons per kilogram of robot mass. The robot must be upright, move at least 50 cm forward and advance each foot by more than 10 cm. If it misses these conditions, the push is skipped.

Use **Open trial files** to inspect the starting state, copied network, motor settings and outcomes. Restarting creates a new session. These files stay on your computer.

## What transfers and what changes

- **Copied once per session.** Unitree’s pretrained walking network contains 29,802 numbers. Its memory layer (LSTM) uses recent motion and current sensor readings to calculate five targets per leg. The file contains no route or recorded movement sequence.
- **Matched to T1.** We map hip rotation, sideways tilt, forward bend, knee bend and ankle pitch to the corresponding T1 joints. A separate rule controls sideways ankle tilt.
- **Adjusted on T1.** Motor settings change how quickly and strongly T1 follows these targets. A feedback rule corrects the hips and ankles as T1 leans. The walking network itself receives zero training updates.

## Experiment 1: Walking without a push

Each method ran three times. One attempt passed if T1 stayed upright, travelled at least 2 m in 10.4 seconds and advanced more than 10 cm in the final second. A run ended after the first round containing a pass or at the practice limit. Counts include the whole round.

Both methods used the **Cross-Entropy Method**. Each round tried several settings, scored the movements and used the best attempts to guide the next round.

| Method | What T1 practised | Attempts per round | Best attempts retained |
|---|---|---:|---:|
| Independent | 15 settings for a programmed alternating step pattern and balance | 42 | 6 |
| H1 reuse | 5 settings for motor strength, timing, pose, ankle correction and joint offset | 6 | 2 |

| Run | Independent attempts | CPU seconds | H1 reuse attempts | CPU seconds |
|---|---:|---:|---:|---:|
| 1 | 4,200 (no pass) | 166.54 | 6 | 5.57 |
| 2 | 1,806 | 123.04 | 6 | 5.58 |
| 3 | 966 | 57.79 | 18 | 11.52 |

[Walking records](results/walking.csv) · Each row represents one run. The passes column counts successful attempts within that run.

**Interpretation.** Reuse took fewer attempts and less measured CPU time in these runs. CPU seconds add up processing time across simulation workers and include copying for reuse. They exclude H1 training, setup and development. The search spaces and implementations differ. These results cannot establish a general savings percentage.

## Experiment 2: Balance after a push

Both configurations used H1’s file. In 100 paired tests, earlier settings passed 39 times and updated settings passed 63 times. The changes helped in 27 cases and hurt in 3. Several motor settings changed together.

We used those records to estimate failure risk for a known push strength and direction. Adding one failure and one success keeps a small group of trials from producing a prediction of absolute certainty.

**Estimated risk = (failures + 1) / (matching trials + 2)**

The system chose the lower estimate before running both settings at 48 new push timings. Ties used the earlier settings. For example, in test 8 the estimates were 86% and 29%. T1 fell with the earlier settings and kept walking with the updated settings.

| Decision rule | Passed out of 48 |
|---|---:|
| Always use earlier settings | 24 |
| Always use updated settings | 32 |
| Choose using estimated risk | 33 |

[Paired push records](results/matched.csv) · Each row gives the forecast, choice and both observed outcomes for one push.

**Interpretation.** Updating the settings added eight passes. Choosing by risk added one more. This small difference needs further testing. The study covers simulated robots and known push conditions. It does not compare the safety of independent learning against transfer.

## Check the results

After setup, run these commands from the project folder.

```bat
.venv\Scripts\python.exe verify.py
.venv\Scripts\python.exe smoke.py
```

The first command checks the saved counts and choices. The second opens the windows and steps through all 11 stages with display delays disabled. To repeat the numerical searches on Linux, follow the [experiment guide](experiments/README.md).

## File guide

| Files | Purpose |
|---|---|
| [RUN.cmd](RUN.cmd), [requirements.txt](requirements.txt) | Start the Windows demo and install NumPy, MuJoCo and PySide6. |
| [setup_lab.py](setup_lab.py), [models_lab.json](models_lab.json) | Download T1 assets and check each file against its expected checksum. |
| [data/h1](data/h1) | H1 body definition, 3D shapes, pretrained weights and license. |
| [walk_first_live.py](walk_first_live.py), [lab_view.py](lab_view.py) | Handle button clicks, rendering, camera and session files. |
| [legs.py](legs.py), [transfer_physics.py](transfer_physics.py) | Calculate joint targets, apply motor forces and simulate contact and pushes. |
| [track_study.py](track_study.py) | Measure distance, final progress and balance to score a trial. |
| [track_results.json](track_results.json) | Earlier short push tests shown at step 5. |
| [Previous](walk_first_previous.json) and [updated](walk_first_candidate.json) settings | Store the two sets of motor settings and all 100 paired outcomes. |
| [experiments](experiments), [results](results) | Research scripts and published measurements. |
| [verify.py](verify.py), [smoke.py](smoke.py) | Check results and exercise the demo. |
| [.gitignore](.gitignore) | Keep local dependencies, downloaded T1 assets, sessions and generated trials out of Git. |

## Models and attribution

- [Unitree RL Gym](https://github.com/unitreerobotics/unitree_rl_gym/tree/276801e46c5d433564f24658bac64f254b7d2d4b) supplies the H1 model and pretrained motion controller converted to NumPy. [Unitree license](data/h1/UNITREE_LICENSE)
- [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie/tree/0b8773ab17a2472e819ac366cd9f73d4df352435/booster_t1) supplies the Booster T1 model. The setup script checks downloaded files against the pinned SHA-256 manifest.
