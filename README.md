# f1tenth-rl

Learning to drive through **blind corners** with **2D LiDAR only**, on the F1TENTH simulator.

A car that cannot see around a corner has to decide how much to slow down for what it cannot see.
This project trains that behavior with reinforcement learning and distills it into a LiDAR-only policy.

> Work in progress — environment and rule-based baseline are done; RL training is next.

## Approach

| Component | Observation | Method |
| --- | --- | --- |
| Teacher | Privileged state (track geometry, obstacle positions) | PPO (Stable-Baselines3) |
| Student | 2D LiDAR + own speed/steering | 1D CNN, behavior cloning → DAgger |
| Baseline | 2D LiDAR | Follow the Gap (rule-based) |
| ROS 2 | — | rosbag data collection and RViz demo (Docker) |

## Progress

- [x] Environment: f1tenth_gym (v1.0.0 branch) on Python 3.11, pinned and scripted
- [x] Smoke test: spaces, LiDAR, stepping speed
- [x] Rule-based baseline (Follow the Gap) completes a lap on Spielberg
- [x] Video recorder for policies / checkpoints
- [ ] Teacher PPO on an obstacle-free track
- [ ] Blind-corner tracks with randomized obstacles
- [ ] Student (behavior cloning, DAgger)
- [ ] ROS 2 node + RViz demo
- [ ] (stretch) Overtaking a slower opponent

## Results so far

**Follow the Gap is fragile.** On Spielberg, a 0.2 m change in the safety-bubble radius
decides between crashing at the same corner and completing the lap, regardless of speed.

| speed_max [m/s] | bubble 0.4 m | bubble 0.6 m |
| --- | --- | --- |
| 4.0 | collision at 9.0 s | lap in 95.1 s |
| 5.0 | collision at 7.4 s | lap in 79.3 s |

Untrained (random) policy: collision after 0.8 s.

## Setup

Tested on WSL2 (Ubuntu 26.04), Python 3.11, RTX 3080.

```bash
uv venv --python 3.11 .venv && source .venv/bin/activate
uv pip install -r requirements.txt
bash scripts/setup_external.sh   # pinned f1tenth_gym + race tracks
uv pip install -e .

python scripts/smoke_env.py
python scripts/record_policy.py --policy ftg --max-seconds 120
```

## Repository layout
cat > docs/devlog.md << 'EOF'
# Dev log

Decisions and pitfalls, newest first.

## 2026-12-10 — Baseline and recording

- **Control rate: 20 Hz.** Physics runs at 0.01 s; the policy repeats each action for 5 sim steps.
  Deciding every 0.01 s makes RL slower and less stable, and real F1TENTH LiDARs run at tens of Hz.
  The same rate must be used by teacher, student and the ROS 2 node, so it lives in one place
  (`envs/make_env.py`).
- **Follow the Gap tuning.** Swept speed × safety bubble headless instead of guessing.
  With a 0.4 m bubble every speed crashed at the same point (x≈-33.6, y≈-8.1): the policy cut the inner
  corner, so speed was not the cause. 0.6 m completes the lap. Chosen default: 5.0 m/s, 0.6 m.
- **Videos for the README.** Checkpoints will be saved on a log scale of environment steps and recorded
  afterwards under the same start pose, obstacle layout and seed, with completion rates over
  20 episodes, so the progression is a fair comparison rather than a cherry-picked clip.

## 2026-12-09 — Environment

- **f1tenth_gym `main` does not install on Python 3.11.** It pins `gym==0.19.0` and `numpy<=1.22`.
  The `v1.0.0` branch uses gymnasium 0.29 and installs cleanly; pinned to commit `5a301bd`.
  That branch has not been updated since 2024-09, so fixes must come from this repo.
- **Track auto-download fetches old file names** (`Spielberg.yaml` instead of `Spielberg_map.yaml`).
  Tracks are taken from `f1tenth_racetracks` at a pinned commit and symlinked (`scripts/setup_external.sh`).
- **Action layout is `[steering_angle, speed]`**, although the config lists
  `control_input: ["speed", "steering_angle"]`. Verified from the action-space bounds and the resulting velocity.
- **Built-in reward is elapsed time (0.01 per step)** — unusable for learning; the reward will be custom.
- **Speed:** ~4,600 sim steps/s for one env without rendering (~46× real time).
  PPO with a small MLP will run on CPU with parallel envs; the GPU is mainly for the student CNN.
- **Python 3.11 via uv**, since Ubuntu 26.04 ships Python 3.14 and the simulator's dependencies lag behind.

## 2026-12-07 — Repository

- ROS 2 will run in Docker: `f1tenth_gym_ros` is tested on ROS 2 Foxy / Ubuntu 20.04,
  while the host is Ubuntu 26.04. Training stays outside Docker for fast iteration.
