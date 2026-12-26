import numpy as np


def energy_drift(energies):
    e = np.asarray(energies, dtype=float)
    if not len(e) or not np.isfinite(e).all():
        raise ValueError("Expected a nonempty finite energy series")
    return float(np.max(np.abs(e - e[0])) / max(1.0, abs(e[0])))
