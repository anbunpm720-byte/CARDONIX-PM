import numpy as np


def displacement(delta, box, periodic):
    return delta - box * np.rint(delta / box) if periodic else delta


def validate_box(box, cutoff, periodic):
    box = np.asarray(box, dtype=float)
    if box.shape != (2,) or not np.isfinite(box).all() or np.any(box <= 0):
        raise ValueError("Box must contain two positive finite lengths")
    if periodic and 2 * cutoff > np.min(box):
        raise ValueError("Periodic box lengths must be at least twice the cutoff")
    return box.copy()
