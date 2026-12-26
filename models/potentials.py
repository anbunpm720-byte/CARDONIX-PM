import numpy as np


class ShiftedForceLJ:
    """Lennard-Jones potential with energy and radial force zero at cutoff."""

    def __init__(self, epsilon=1.0, sigma=1.0, cutoff=2.5):
        if not all(np.isfinite(v) and v > 0 for v in (epsilon, sigma, cutoff)):
            raise ValueError("Invalid potential parameters")
        self.epsilon, self.sigma, self.cutoff = epsilon, sigma, cutoff
        self.uc, self.fc = self._raw(cutoff)

    def _raw(self, r):
        s6 = (self.sigma / r) ** 6
        return (4 * self.epsilon * (s6 * s6 - s6),
                24 * self.epsilon * (2 * s6 * s6 - s6) / r)

    def evaluate(self, r):
        r = np.asarray(r, dtype=float)
        if np.any(~np.isfinite(r)) or np.any(r <= 0):
            raise ValueError("Pair distances must be finite and positive")
        u = np.zeros_like(r)
        f = np.zeros_like(r)
        inside = r < self.cutoff
        raw_u, raw_f = self._raw(r[inside])
        u[inside] = raw_u - self.uc + (r[inside] - self.cutoff) * self.fc
        f[inside] = raw_f - self.fc
        return u, f
