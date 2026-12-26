from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class Configuration:
    dt: float = 0.002
    epsilon: float = 1.0
    sigma: float = 1.0
    cutoff: float = 2.5
    mass: float = 1.0
    periodic: bool = True
    seed: int = 42

    def __post_init__(self):
        if not all(np.isfinite(x) and x > 0 for x in
                   (self.dt, self.epsilon, self.sigma, self.cutoff, self.mass)):
            raise ValueError("Physical parameters must be finite and positive")
        if self.cutoff <= self.sigma:
            raise ValueError("Cutoff must exceed sigma")
