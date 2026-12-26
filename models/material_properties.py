from physics.energy import kinetic
from physics.forces import PairForces
from models.potentials import ShiftedForceLJ
import numpy as np


def state_properties(sim):
    """Reduced 2D number density and kinetic temperature (2 degrees per particle)."""
    n = len(sim.particles.mass)
    area = float(sim.box.prod())
    return {"number_density": n / area,
            "kinetic_temperature": kinetic(sim.particles) / n if n else 0.0}


def affine_energy_curvature(position, box, config, strain=1e-4):
    """Fixed-coordinate, area-preserving log-strain energy curvature per area."""
    from physics.interactions import validate_box
    if not np.isfinite(strain) or strain <= 0:
        raise ValueError("Strain must be positive and finite")
    pairs = PairForces(len(position), ShiftedForceLJ(config.epsilon, config.sigma, config.cutoff))

    def energy(s):
        factors = np.exp([s, -s])
        b = validate_box(box * factors, config.cutoff, config.periodic)
        return pairs.evaluate(position * factors, b, config.periodic)[1]

    return float((energy(strain) - 2 * energy(0) + energy(-strain)) /
                 (strain**2 * np.prod(box)))
