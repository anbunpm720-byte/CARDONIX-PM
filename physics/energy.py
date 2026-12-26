import numpy as np


def kinetic(particles):
    return float(0.5 * np.sum(particles.mass[:, None] * particles.velocity ** 2))


def energies(particles, potential_energy):
    k = kinetic(particles)
    return {"potential": float(potential_energy), "kinetic": k,
            "total": float(potential_energy + k)}
