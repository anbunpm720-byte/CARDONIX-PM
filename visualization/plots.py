from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def plot_results(frame, snapshots, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), constrained_layout=True)
    for name in ("potential", "kinetic", "total"):
        axes[0, 0].plot(frame.step, frame[name], label=name)
    axes[0, 0].set_ylabel("Reduced energy")
    axes[0, 0].legend()
    for name in ("psi6", "anisotropy"):
        axes[0, 1].plot(frame.step, frame[name], label=name)
    axes[0, 1].set_ylabel("Bond order")
    axes[0, 1].legend()
    axes[1, 0].plot(frame.step, frame.rms_displacement)
    axes[1, 0].set_ylabel("RMS non-affine displacement")
    axes[1, 1].plot(frame.step, frame.strain_work)
    axes[1, 1].set_ylabel("Applied strain work")
    for ax in axes.flat:
        ax.set_xlabel("Step")
        ax.grid(alpha=0.25)
    fig.savefig(output / "experiment_001_metrics.png", dpi=140)
    plt.close(fig)
    names = [n for n in ("initial", "assembled", "intermediate", "final")
             if n + "_position" in snapshots]
    fig, axes = plt.subplots(1, len(names), figsize=(3 * len(names), 3.5), squeeze=False,
                             constrained_layout=True)
    for ax, name in zip(axes[0], names):
        p, box = snapshots[name + "_position"], snapshots[name + "_box"]
        ax.scatter(p[:, 0], p[:, 1], s=16)
        ax.set(xlim=(0, box[0]), ylim=(0, box[1]), title=name, aspect="equal")
    fig.savefig(output / "experiment_001_structure.png", dpi=140)
    plt.close(fig)
