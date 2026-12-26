import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="CARDONIX PM reduced-unit simulation")
    parser.add_argument("--viewer", action="store_true", help="Launch interactive VPython viewer")
    parser.add_argument("--viewer-backend", choices=("auto", "vpython", "matplotlib"), default="auto")
    parser.add_argument("--output", type=Path, help="New output directory containing data and reports")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--assembly-steps", type=int, default=1500)
    parser.add_argument("--strain-steps", type=int, default=200)
    parser.add_argument("--relax-steps", type=int, default=500)
    args = parser.parse_args()
    if args.assembly_steps < 0 or args.strain_steps < 2 or args.relax_steps < 0:
        parser.error("Require nonnegative steps and at least two strain steps")
    if args.viewer:
        import importlib.util
        backend = args.viewer_backend
        if backend == "auto":
            backend = "vpython" if importlib.util.find_spec("vpython") else "matplotlib"
        if backend == "vpython":
            from visualization.viewer import view
        else:
            from visualization.mpl_viewer import view
        view(args.seed)
        return
    from experiments.experiment_001 import run
    from visualization.plots import plot_results
    from analytics.metrics import transition_report, material_report
    root = Path(__file__).resolve().parent
    if args.output:
        data, reports = args.output / "data", args.output / "reports"
    else:
        data, reports = root / "data", root / "reports"
    targets = [data / ("experiment_001." + ext) for ext in ("csv", "npz", "json")]
    targets += [reports / name for name in ("experiment_001_metrics.png",
                "experiment_001_structure.png", "experiment_001_transitions.json",
                "experiment_001_material.json")]
    if any(p.exists() for p in targets):
        parser.error("Output files already exist. Choose a fresh directory with --output.")
    frame, snapshots, summary = run(data, args.seed, args.assembly_steps,
                                    args.strain_steps, args.relax_steps)
    plot_results(frame, snapshots, reports)
    (reports / "experiment_001_transitions.json").write_text(
        json.dumps(transition_report(snapshots), indent=2), encoding="utf-8")
    (reports / "experiment_001_material.json").write_text(
        json.dumps(material_report(snapshots), indent=2), encoding="utf-8")
    print("Experiment complete. NVE maximum relative energy deviation:",
          summary["nve_max_relative_energy_deviation"])


if __name__ == "__main__":
    main()
