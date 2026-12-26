from pathlib import Path
import json
import numpy as np
import pandas as pd
from engine.configuration import Configuration
from engine.simulation import Simulation
from physics.particles import Particles
from models.structures import jittered_grid
from models.material_properties import state_properties
from analytics.metrics import measure
from analytics.stability import energy_drift


def make_sim(seed=42):
    rng = np.random.default_rng(seed)
    box = np.array([9.6, 8.4])
    pos = jittered_grid(8, 8, box, rng)
    vel = rng.normal(0, 0.35, pos.shape)
    vel -= vel.mean(axis=0)
    return Simulation(Particles(pos, vel, np.ones(len(pos))), box, Configuration(seed=seed))


def run(output, seed=42, assembly_steps=1500, strain_steps=200, relax_steps=500):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    sim = make_sim(seed)
    rows, snapshots = [], {}
    work = 0.0

    def record(phase, snapshot=None):
        rows.append({"step": sim.steps, "phase": phase, "strain_work": work,
                     **measure(sim), **state_properties(sim)})
        if snapshot:
            snapshots[snapshot + "_position"] = sim.particles.position.copy()
            snapshots[snapshot + "_box"] = sim.box.copy()

    record("initial", "initial")
    for k in range(assembly_steps):
        # Gradual cooling allows rearrangements without prescribing sites.
        temp = 0.35 + (0.08 - 0.35) * (k + 1) / max(1, assembly_steps)
        sim.step(temperature=temp, friction=1.0)
        if (k + 1) % 50 == 0:
            record("assembly")
    record("assembled", "assembled")
    for k in range(strain_steps):
        # Multiplicative increments reach net factors (1.2, 1/1.2).
        sim.step(temperature=0.08)
        work += sim.deform(np.exp(np.log([1.2, 1 / 1.2]) / strain_steps))
        if k + 1 == max(1, strain_steps // 2):
            record("strain", "intermediate")
        elif (k + 1) % 50 == 0:
            record("strain")
    record("strained", "strained")
    for k in range(relax_steps):
        sim.step(temperature=0.08)
        if (k + 1) % 50 == 0:
            record("relaxation")
    record("final", "final")
    # Separate unthermostatted diagnostic starting at the final state.
    nve = [sim.energy()["total"]]
    for _ in range(200):
        sim.step()
        nve.append(sim.energy()["total"])
    summary = {"seed": seed, "assembly_steps": assembly_steps, "strain_steps": strain_steps,
               "relax_steps": relax_steps, "nve_steps": 200,
               "nve_max_relative_energy_deviation": energy_drift(nve),
               "strain_work": work, "initial": rows[0], "final": rows[-1]}
    pd.DataFrame(rows).to_csv(output / "experiment_001.csv", index=False)
    np.savez_compressed(output / "experiment_001.npz", **snapshots)
    (output / "experiment_001.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return pd.DataFrame(rows), snapshots, summary
