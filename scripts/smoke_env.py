"""Smoke test for f1tenth_gym v1.0.0: config, spaces, LiDAR, and stepping speed."""
import pprint
import time

import gymnasium as gym
import numpy as np
from f1tenth_gym.envs.f110_env import F110Env


def describe(x, prefix=""):
    if isinstance(x, dict):
        for k, v in x.items():
            describe(v, f"{prefix}{k}.")
        return
    a = np.asarray(x)
    rng = f"min={a.min():.3f} max={a.max():.3f}" if a.size and a.dtype.kind in "fiub" else ""
    print(f"  {prefix[:-1]:30s} shape={a.shape} dtype={a.dtype} {rng}")


def main():
    print("=== default config ===")
    pprint.pprint(F110Env.default_config(), sort_dicts=False)

    env = gym.make(
        "f1tenth_gym:f1tenth-v0",
        config={"map": "Spielberg", "num_agents": 1, "observation_config": {"type": "original"}},
    )
    print("=== action space ===\n ", env.action_space)
    print("=== observation space ===\n ", env.observation_space)

    obs, info = env.reset(seed=0)
    print("=== observation after reset ===")
    describe(obs)

    # [steer, speed] in the order used by examples/waypoint_follow.py
    action = np.array([[0.0, 2.0]])
    n_steps = 500
    t0 = time.perf_counter()
    for i in range(n_steps):
        obs, reward, terminated, truncated, info = env.step(action)
        if terminated or truncated:
            print(f"episode ended at step {i} (terminated={terminated}, truncated={truncated})")
            break
    dt = time.perf_counter() - t0

    print("=== observation after stepping ===")
    describe(obs)
    print(f"reward(last)={reward}  info keys={list(info.keys())}")
    print(f"steps/sec (no render): {(i + 1) / dt:.0f}")
    env.close()


if __name__ == "__main__":
    main()
