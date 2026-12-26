import numpy as np
from scipy.spatial import cKDTree
from physics.interactions import displacement


def local_order(position, box, periodic=True, radius=1.45):
    p = np.asarray(position) % box if periodic else np.asarray(position)
    pairs = cKDTree(p, boxsize=box if periodic else None).query_pairs(radius, output_type="ndarray")
    sums = np.zeros(len(p), dtype=complex)
    counts = np.zeros(len(p), dtype=int)
    if len(pairs):
        i, j = pairs.T
        d = displacement(p[j] - p[i], box, periodic)
        z = np.exp(6j * np.arctan2(d[:, 1], d[:, 0]))
        np.add.at(sums, i, z)
        np.add.at(sums, j, z)
        np.add.at(counts, i, 1)
        np.add.at(counts, j, 1)
    return np.abs(sums) / np.maximum(counts, 1)


def structure(position, box, periodic=True, radius=1.45):
    """Local sixfold bond order, coordination and nematic bond anisotropy."""
    p = np.asarray(position) % box if periodic else np.asarray(position)
    if len(p) < 2:
        return {"psi6": 0.0, "coordination": 0.0, "anisotropy": 0.0}
    pairs = cKDTree(p, boxsize=box if periodic else None).query_pairs(radius, output_type="ndarray")
    if not len(pairs):
        return {"psi6": 0.0, "coordination": 0.0, "anisotropy": 0.0}
    i, j = pairs.T
    d = displacement(p[j] - p[i], box, periodic)
    theta = np.arctan2(d[:, 1], d[:, 0])
    z = np.exp(6j * theta)
    # Sixfold phase is unchanged when a bond is reversed.
    sums = np.zeros(len(p), dtype=complex)
    np.add.at(sums, i, z)
    np.add.at(sums, j, z)
    counts = np.bincount(np.concatenate((i, j)), minlength=len(p))
    local = np.abs(sums) / np.maximum(counts, 1)
    anisotropy = abs(np.mean(np.exp(2j * theta)))
    return {"psi6": float(local.mean()), "coordination": float(counts.mean()),
            "anisotropy": float(anisotropy)}


def measure(sim):
    return {**sim.energy(), **structure(sim.particles.position, sim.box, sim.config.periodic,
                                      1.45 * sim.config.sigma),
            "rms_displacement": float(np.sqrt(np.mean(np.sum(sim.travel**2, axis=1))))}


def compare_snapshots(reference, reference_box, current, current_box, radius=1.45):
    """Compare particle-indexed neighbor graphs and affine-corrected positions."""
    def edges(p, box):
        pairs = cKDTree(p % box, boxsize=box).query_pairs(radius, output_type="ndarray")
        return set(map(tuple, pairs))

    a, b = edges(reference, reference_box), edges(current, current_box)
    delta = displacement(current - reference * (current_box / reference_box), current_box, True)
    return {"neighbor_jaccard": len(a & b) / len(a | b) if a | b else 1.0,
            "bonds_lost": len(a - b), "bonds_gained": len(b - a),
            "affine_corrected_rms": float(np.sqrt(np.mean(np.sum(delta**2, axis=1)))),
            "box_length_ratios": (current_box / reference_box).tolist()}


def transition_report(snapshots):
    p, box = snapshots["assembled_position"], snapshots["assembled_box"]
    return {name: compare_snapshots(p, box, snapshots[name + "_position"],
                                    snapshots[name + "_box"])
            for name in ("intermediate", "strained", "final") if name + "_position" in snapshots}


def material_report(snapshots):
    from engine.configuration import Configuration
    from models.material_properties import affine_energy_curvature
    return {name: affine_energy_curvature(snapshots[name + "_position"],
                                          snapshots[name + "_box"], Configuration())
            for name in ("initial", "assembled", "intermediate", "strained", "final")}
