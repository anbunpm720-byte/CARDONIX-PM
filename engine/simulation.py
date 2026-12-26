import numpy as np
from .integrator import verlet
from .configuration import Configuration
from physics.forces import PairForces
from physics.energy import energies
from physics.interactions import validate_box, displacement
from models.potentials import ShiftedForceLJ


class Simulation:
    def __init__(self, particles, box, config=None):
        self.config = config or Configuration()
        c = self.config
        self.particles = particles
        self.box = validate_box(box, c.cutoff, c.periodic)
        if np.any(particles.position < 0) or np.any(particles.position > self.box):
            raise ValueError("Initial positions must lie in the box")
        self.rng = np.random.default_rng(c.seed)
        self.pairs = PairForces(len(particles.mass), ShiftedForceLJ(c.epsilon, c.sigma, c.cutoff))
        self.force, self.potential = self.pairs.evaluate(particles.position, self.box, c.periodic)
        self.steps = 0
        self.travel = np.zeros_like(particles.position)

    def step(self, temperature=None, friction=1.0):
        # Symmetric Ornstein-Uhlenbeck velocity updates around a Verlet step.
        c, p = self.config, self.particles
        if temperature is not None:
            if temperature < 0 or friction < 0:
                raise ValueError("Temperature and friction must be nonnegative")
            a = np.exp(-friction * c.dt / 2)
            scale = np.sqrt((1 - a*a) * temperature / p.mass[:, None])
            p.velocity[:] = a * p.velocity + scale * self.rng.normal(size=p.velocity.shape)
        before = p.position.copy()
        self.force, self.potential = verlet(p, self.force, c.dt, self.box, c.periodic,
                                             self.pairs.evaluate)
        delta = displacement(p.position - before, self.box, True) if c.periodic else p.position - before
        self.travel += delta
        if temperature is not None:
            p.velocity[:] = a * p.velocity + scale * self.rng.normal(size=p.velocity.shape)
        self.steps += 1
        if not np.isfinite(p.position).all() or not np.isfinite(p.velocity).all():
            raise FloatingPointError("Nonfinite simulation state")

    def energy(self):
        return energies(self.particles, self.potential)

    def deform(self, factors):
        """Affine box and position change at fixed velocities; return energy work."""
        factors = np.asarray(factors, dtype=float)
        if factors.shape != (2,) or not np.isfinite(factors).all() or np.any(factors <= 0):
            raise ValueError("Expected two positive strain factors")
        box = validate_box(self.box * factors, self.config.cutoff, self.config.periodic)
        old = self.potential
        pos = self.particles.position * factors
        force, potential = self.pairs.evaluate(pos, box, self.config.periodic)
        self.box, self.force, self.potential = box, force, potential
        self.particles.position[:] = pos
        return potential - old
