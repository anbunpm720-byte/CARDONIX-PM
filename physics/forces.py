import numpy as np
from .interactions import displacement


class PairForces:
    """Cached unordered pair indices. Intended for small research systems."""

    def __init__(self, count, potential):
        self.i, self.j = np.triu_indices(count, 1)
        self.count = count
        self.potential = potential

    def evaluate(self, position, box, periodic):
        d = displacement(position[self.i] - position[self.j], box, periodic)
        r2 = np.einsum("ij,ij->i", d, d)
        active = r2 < self.potential.cutoff ** 2
        r = np.sqrt(r2[active])
        u, radial = self.potential.evaluate(r)
        pair = d[active] * (radial / r)[:, None]
        force = np.zeros((self.count, 2))
        ia, ja = self.i[active], self.j[active]
        for axis in range(2):
            force[:, axis] = (np.bincount(ia, weights=pair[:, axis], minlength=self.count)
                              - np.bincount(ja, weights=pair[:, axis], minlength=self.count))
        return force, float(u.sum())
