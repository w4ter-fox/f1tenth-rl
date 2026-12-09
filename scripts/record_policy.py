"""Run a policy for one episode, save a labelled video, and print the outcome."""
import argparse
from pathlib import Path

import cv2
import imageio.v2 as imageio
import numpy as np

from f1tenth_rl.baselines.follow_the_gap import FollowTheGap
from f1tenth_rl.envs.make_env import FRAME_SKIP, SIM_DT, make_env


def build_policy(name: str, env):
    if name == "random":
        return lambda obs: env.action_space.sample()
    if name == "ftg":
        ftg = FollowTheGap()
        return lambda obs: ftg(obs["scans"][0])[None, :]
    raise ValueError(f"unknown policy: {name}")


def label(frame: np.ndarray, text: str) -> np.ndarray:
    frame = np.ascontiguousarray(frame)
    cv2.putText(frame, text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 0), 4, cv2.LINE_AA)
    cv2.putText(frame, text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2, cv2.LINE_AA)
    return frame


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--policy", choices=["random", "ftg"], required=True)
    p.add_argument("--map", default="Spielberg")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--max-seconds", type=float, default=60.0)
    p.add_argument("--label", default=None)
    p.add_argument("--out", default=None)
    args = p.parse_args()

    env = make_env(args.map, render_mode="rgb_array")
    policy = build_policy(args.policy, env)
    text = args.label or args.policy
    out = Path(args.out or f"videos/{args.policy}_{args.map}_seed{args.seed}.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)

    obs, info = env.reset(seed=args.seed)
    env.action_space.seed(args.seed)
    frames = [label(env.render(), text)]
    dt = SIM_DT * FRAME_SKIP
    max_steps = int(args.max_seconds / dt)
    outcome = "timeout"

    for step in range(max_steps):
        obs, reward, terminated, truncated, info = env.step(policy(obs))
        frames.append(label(env.render(), text))
        if obs["collisions"][0] > 0:
            outcome = "collision"
            break
        if obs["lap_counts"][0] >= 1:
            outcome = "lap"
            break
        if terminated or truncated:
            outcome = f"ended (terminated={terminated}, truncated={truncated})"
            break

    env.close()
    imageio.mimsave(out, frames, fps=int(round(1 / dt)))
    print(f"outcome={outcome}  sim_time={(step + 1) * dt:.2f}s  "
          f"lap_time={float(obs['lap_times'][0]):.2f}s  frames={len(frames)}  "
          f"frame_shape={frames[0].shape}  -> {out}")


if __name__ == "__main__":
    main()
