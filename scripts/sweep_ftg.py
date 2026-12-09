"""Headless parameter sweep for Follow the Gap on one map."""
import itertools

from f1tenth_rl.baselines.follow_the_gap import FollowTheGap, FTGConfig
from f1tenth_rl.envs.make_env import FRAME_SKIP, SIM_DT, make_env


def run(cfg: FTGConfig, map_name="Spielberg", seed=0, max_seconds=120.0):
    env = make_env(map_name)
    ftg = FollowTheGap(cfg)
    obs, _ = env.reset(seed=seed)
    dt = SIM_DT * FRAME_SKIP
    outcome = "timeout"
    for step in range(int(max_seconds / dt)):
        obs, *_ = env.step(ftg(obs["scans"][0])[None, :])
        if obs["collisions"][0] > 0:
            outcome = "collision"
            break
        if obs["lap_counts"][0] >= 1:
            outcome = "lap"
            break
    env.close()
    x, y = float(obs["poses_x"][0]), float(obs["poses_y"][0])
    return outcome, (step + 1) * dt, x, y


def main():
    print(f"{'speed_max':>9} {'bubble':>6} | {'outcome':>9} {'time[s]':>7} {'x':>7} {'y':>7}")
    for speed_max, bubble in itertools.product([2.0, 3.0, 4.0, 5.0], [0.4, 0.6]):
        cfg = FTGConfig(speed_max=speed_max, bubble_radius=bubble)
        outcome, t, x, y = run(cfg)
        print(f"{speed_max:9.1f} {bubble:6.1f} | {outcome:>9} {t:7.2f} {x:7.2f} {y:7.2f}")


if __name__ == "__main__":
    main()
