import numpy as np


def drift(particles, dt, box, periodic):
    x = particles.position + dt * particles.velocity
    if periodic:
        particles.position[:] = x % box
    else:
        # Fold arbitrarily many wall crossings into the box.
        folded = x % (2 * box)
        reverse = folded >= box
        particles.position[:] = np.where(reverse, 2 * box - folded, folded)
        particles.velocity *= np.where(reverse, -1.0, 1.0)


def verlet(particles, force, dt, box, periodic, evaluate):
    particles.velocity += 0.5 * dt * force / particles.mass[:, None]
    drift(particles, dt, box, periodic)
    new_force, potential = evaluate(particles.position, box, periodic)
    particles.velocity += 0.5 * dt * new_force / particles.mass[:, None]
    return new_force, potential
