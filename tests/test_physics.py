import numpy as np
import pytest
from models.potentials import ShiftedForceLJ
from physics.forces import PairForces
from physics.particles import Particles
from physics.interactions import displacement, validate_box
from engine.configuration import Configuration
from engine.simulation import Simulation
from engine.integrator import drift
from analytics.metrics import structure, local_order, compare_snapshots
from analytics.stability import energy_drift
from experiments.experiment_001 import make_sim


def test_potential_and_gradient():
    pot = ShiftedForceLJ()
    for r in (0.95, 1.15, 1.7, 2.49):
        h = 1e-6
        u, f = pot.evaluate(r)
        derivative = (pot.evaluate(r+h)[0] - pot.evaluate(r-h)[0]) / (2*h)
        assert float(f) == pytest.approx(-float(derivative), rel=1e-5, abs=1e-7)
    assert float(pot.evaluate(2.5)[0]) == 0
    assert abs(float(pot.evaluate(2.5-1e-7)[1])) < 1e-7
    with pytest.raises(ValueError):
        pot.evaluate(0)


def test_pair_force_and_energy():
    pairs = PairForces(2, ShiftedForceLJ())
    p = np.array([[1., 1.], [2.2, 1.]])
    box = np.array([8., 8.])
    force, u = pairs.evaluate(p, box, True)
    h = 1e-6
    p[0, 0] += h
    up = pairs.evaluate(p, box, True)[1]
    p[0, 0] -= 2*h
    down = pairs.evaluate(p, box, True)[1]
    assert force[0, 0] == pytest.approx(-(up-down)/(2*h), rel=1e-6)
    assert np.allclose(force.sum(axis=0), 0)
    assert u == pytest.approx(float(ShiftedForceLJ().evaluate(1.2)[0]))


def test_periodic_and_reflecting():
    box = np.array([5., 6.])
    assert np.allclose(displacement(np.array([4.8, -5.8]), box, True), [-0.2, 0.2])
    with pytest.raises(ValueError):
        validate_box([4, 6], 2.5, True)
    p = Particles([[4.9, 0.1]], [[1., -1.]], [1.])
    drift(p, 0.2, box, True)
    assert np.allclose(p.position, [[0.1, 5.9]])
    p = Particles([[4.9, 0.1]], [[1., -1.]], [1.])
    drift(p, 0.2, box, False)
    assert np.allclose(p.position, [[4.9, 0.1]])
    assert np.allclose(p.velocity, [[-1., 1.]])


def test_verlet_nve():
    p = Particles([[2., 2.], [3.2, 2.]], [[0., 0.1], [0., -0.1]], [1., 1.])
    sim = Simulation(p, [8, 8], Configuration(dt=0.001))
    energy = [sim.energy()["total"]]
    for _ in range(1000):
        sim.step()
        energy.append(sim.energy()["total"])
    assert energy_drift(energy) < 1e-4


def test_reproducibility_and_stability():
    a, b = make_sim(123), make_sim(123)
    for _ in range(100):
        a.step(temperature=0.2)
        b.step(temperature=0.2)
    assert np.array_equal(a.particles.position, b.particles.position)
    assert np.isfinite(a.energy()["total"])
    old = a.energy()["total"]
    work = a.deform([1.01, 1/1.01])
    assert a.energy()["total"] - old == pytest.approx(work)


def test_sixfold_structure():
    angles = np.arange(6) * np.pi / 3
    ring = np.column_stack((np.cos(angles), np.sin(angles))) + 4
    p = np.vstack(([4., 4.], ring))
    order = local_order(p, np.array([8., 8.]), False, 1.1)
    assert order[0] == pytest.approx(1)
    assert structure(p, np.array([8., 8.]), False, 1.1)["coordination"] > 0
    with pytest.raises(ValueError):
        energy_drift([0, np.nan])


def test_affine_comparison():
    p = np.array([[1., 1.], [2.1, 1.], [4., 4.]])
    box = np.array([8., 8.])
    factors = np.array([1.2, 1/1.2])
    result = compare_snapshots(p, box, p * factors, box * factors)
    assert result["affine_corrected_rms"] == pytest.approx(0)
    assert result["box_length_ratios"] == pytest.approx(factors)
    assert result["neighbor_jaccard"] == pytest.approx(1)


def test_affine_curvature():
    from models.material_properties import affine_energy_curvature
    p = np.array([[2., 2.], [3.12, 2.]])
    value = affine_energy_curvature(p, np.array([8., 8.]), Configuration())
    assert np.isfinite(value) and value > 0


def test_experiment_outputs(tmp_path):
    from experiments.experiment_001 import run
    frame, snapshots, summary = run(tmp_path, seed=7, assembly_steps=2,
                                    strain_steps=2, relax_steps=1)
    assert frame.iloc[-1].phase == "final"
    assert "intermediate_position" in snapshots
    # This deliberately extreme two-step strain is a pipeline smoke test.
    # Conservation is tested separately on an unforced two-particle system.
    assert np.isfinite(summary["nve_max_relative_energy_deviation"])
    assert all((tmp_path / ("experiment_001." + ext)).exists()
               for ext in ("csv", "npz", "json"))
