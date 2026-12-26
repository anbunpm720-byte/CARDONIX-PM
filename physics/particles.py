from dataclasses import dataclass
import numpy as np


@dataclass
class Particles:
    position: np.ndarray
    velocity: np.ndarray
    mass: np.ndarray

    def __post_init__(self):
        self.position = np.array(self.position, dtype=float, copy=True)
        self.velocity = np.array(self.velocity, dtype=float, copy=True)
        self.mass = np.array(self.mass, dtype=float, copy=True)
        if (self.position.ndim != 2 or self.position.shape[1] != 2
                or self.velocity.shape != self.position.shape
                or self.mass.shape != (len(self.position),)
                or not np.all(self.mass > 0)
                or not all(np.isfinite(a).all() for a in
                           (self.position, self.velocity, self.mass))):
            raise ValueError("Expected finite planar positions, velocities and positive masses")
