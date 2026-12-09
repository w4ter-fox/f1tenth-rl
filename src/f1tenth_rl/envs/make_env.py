"""Single entry point for building the F1TENTH environment.

Action layout is [steering_angle, speed] even though the gym config lists
control_input as ["speed", "steering_angle"]; verified with scripts/smoke_env.py.
"""
import gymnasium as gym

SIM_DT = 0.01      # f1tenth_gym physics step [s]
FRAME_SKIP = 5     # policy acts every FRAME_SKIP sim steps -> 20 Hz control


class ActionRepeat(gym.Wrapper):
    def __init__(self, env, repeat: int):
        super().__init__(env)
        self.repeat = repeat

    def step(self, action):
        total = 0.0
        for _ in range(self.repeat):
            obs, reward, terminated, truncated, info = self.env.step(action)
            total += reward
            if terminated or truncated:
                break
        return obs, total, terminated, truncated, info


def make_env(map_name: str = "Spielberg", render_mode: str | None = None,
             frame_skip: int = FRAME_SKIP, num_agents: int = 1):
    env = gym.make(
        "f1tenth_gym:f1tenth-v0",
        config={
            "map": map_name,
            "num_agents": num_agents,
            "timestep": SIM_DT,
            "observation_config": {"type": "original"},
        },
        render_mode=render_mode,
    )
    return ActionRepeat(env, frame_skip)
