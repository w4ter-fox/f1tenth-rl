"""Follow the Gap: rule-based LiDAR-only baseline."""
from dataclasses import dataclass

import numpy as np


@dataclass
class FTGConfig:
    fov: float = 4.7                     # LiDAR field of view [rad] (f1tenth_gym default)
    view_half_angle: float = np.pi / 2   # only use beams within +-90 deg
    max_range: float = 5.0               # clip far readings [m]
    smooth_window: int = 5               # moving-average width [beams]
    bubble_radius: float = 0.6           # free space cleared around closest point [m]
    gap_threshold: float = 1.0           # beams closer than this are blocked [m]
    steer_max: float = 0.4189            # [rad]
    speed_max: float = 5.0               # [m/s] on straights
    speed_min: float = 1.5               # [m/s] at full lock


class FollowTheGap:
    def __init__(self, cfg: FTGConfig | None = None):
        self.cfg = cfg or FTGConfig()
        self._angles = None

    def _angles_for(self, n: int) -> np.ndarray:
        if self._angles is None or len(self._angles) != n:
            # index 0 = right (-fov/2), last = left (+fov/2); positive steer = left
            self._angles = np.linspace(-self.cfg.fov / 2, self.cfg.fov / 2, n)
        return self._angles

    def __call__(self, scan: np.ndarray) -> np.ndarray:
        c = self.cfg
        scan = np.asarray(scan, dtype=np.float64).ravel()
        angles = self._angles_for(len(scan))
        front = np.abs(angles) <= c.view_half_angle
        r = np.clip(scan[front], 0.0, c.max_range)
        a = angles[front]

        r = np.convolve(r, np.ones(c.smooth_window) / c.smooth_window, mode="same")

        # Safety bubble around the closest obstacle (arc length ~ angle * distance)
        i_min = int(np.argmin(r))
        d_min = max(r[i_min], 1e-3)
        r[np.abs(a - a[i_min]) * d_min <= c.bubble_radius] = 0.0

        start, end = self._longest_run(r > c.gap_threshold)
        if start is None:
            return np.array([0.0, c.speed_min], dtype=np.float32)

        # Aim at the middle of the deepest part of the gap (avoids bias when many beams hit max_range)
        seg = r[start:end]
        deep = np.flatnonzero(seg >= seg.max() - 0.1)
        target = a[start + deep[len(deep) // 2]]

        steer = float(np.clip(target, -c.steer_max, c.steer_max))
        speed = c.speed_max - (c.speed_max - c.speed_min) * abs(steer) / c.steer_max
        return np.array([steer, speed], dtype=np.float32)

    @staticmethod
    def _longest_run(mask: np.ndarray):
        best, best_len, i, n = (None, None), 0, 0, len(mask)
        while i < n:
            if mask[i]:
                j = i
                while j < n and mask[j]:
                    j += 1
                if j - i > best_len:
                    best, best_len = (i, j), j - i
                i = j
            else:
                i += 1
        return best
