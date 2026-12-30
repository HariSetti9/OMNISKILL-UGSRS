# OMNISKILL

**Risk-aware robotic skill transfer in MuJoCo**  
Setti Appalanaidu · Marwadi University · UGSRS 2027

Can a robot predict whether acquiring another robot’s learned skill is safer, more beneficial and computationally cheaper than learning independently, and reuse that skill without retraining?

This study tests two parts of that question. Booster T1 reuses a pretrained Unitree H1 walking network. Its 29,802 values remain fixed while T1 motor settings are tuned. A second experiment tests whether previous falls help select settings for a new push.

## Windows demonstration

Install 64-bit Python 3.12 with the Python launcher and Git. In Command Prompt run

```bat
git clone --single-branch --branch main https://github.com/HariSetti9/OMNISKILL-UGSRS.git OMNISKILL-Study
cd OMNISKILL-Study
RUN.cmd
```

First launch installs packages and downloads the Booster T1 files. Subsequent launches use the local files. Run the demo on a desktop with OpenGL support.

1. Watch H1 walk and inspect the walking file and joint commands.
2. Inspect T1 before transfer. This pose check is excluded from walking scores.
3. Review earlier falls, copy the file and verify that every byte matches.
4. Compare the same forward push with earlier and updated motor settings. Both feet must advance and the robot must travel at least 50 cm before the push.
5. Review all 100 recorded outcomes. The displayed example was chosen to illustrate improvement.

The desktop app runs physics live. It displays saved tuning results. Local runs write to the ignored sessions directory.

## Experiments

| Walking method | Successful runs | Attempts per run | CPU seconds per run |
|---|---:|---:|---:|
| Independent practice | 2/3 | 966–4,200 | 57.79–166.54 |
| H1 reuse with T1 tuning | 3/3 | 6–18 | 5.57–11.52 |

A run passed when at least one attempt covered 2 m in 10.4 seconds, remained upright and advanced over 10 cm in the final second. We counted the complete search round. One independent run stopped after 4,200 attempts without a pass. [Walking results](results/walking.csv)

Independent practice searches 15 parameters of a programmed gait. Reuse searches five motor settings. CPU time counts simulation workers and the copy step for reuse. The implementations differ and exclude prior H1 training, setup and development. These measurements do not establish total savings.

The initial 100 push tests produced 39 and 63 passes. We used these records to estimate the risk of failure for each known push strength and direction. On [48 new timings](results/matched.csv), earlier settings passed 24 times, updated settings passed 32 times and choosing the lower estimated risk passed 33 times. Ties used earlier settings. One additional pass is limited evidence. All push tests used H1, so they do not establish safety relative to independent learning. Simulation only.

## Verification

Run `python verify.py` to check stored results. After setup, run `.venv\Scripts\python.exe smoke.py` to exercise all 11 stages with rendering. See [experiment instructions](experiments/README.md) to repeat the searches.

## Models and attribution

- [Unitree RL Gym](https://github.com/unitreerobotics/unitree_rl_gym/tree/276801e46c5d433564f24658bac64f254b7d2d4b) supplies the H1 model and pretrained motion controller converted to NumPy. [Unitree license](data/h1/UNITREE_LICENSE)
- [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie/tree/0b8773ab17a2472e819ac366cd9f73d4df352435/booster_t1) supplies the Booster T1 model. The setup script checks downloaded files against the pinned SHA-256 manifest.
