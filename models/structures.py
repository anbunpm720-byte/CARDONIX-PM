import numpy as np


def jittered_grid(nx, ny, box, rng, jitter=0.32, min_distance=0.95):
    """Randomly offset grid cells with periodic hard-core initialization."""
    box = np.asarray(box)
    grid = np.array([(i + 0.5, j + 0.5) for i in range(nx) for j in range(ny)])
    p = grid / [nx, ny] * box
    for _ in range(8):
        for i in rng.permutation(len(p)):
            candidate = (p[i] + rng.uniform(-jitter, jitter, 2) * box / [nx, ny]) % box
            d = candidate - np.delete(p, i, axis=0)
            d -= box * np.rint(d / box)
            if np.all(np.sum(d*d, axis=1) >= min_distance**2):
                p[i] = candidate
    return p
