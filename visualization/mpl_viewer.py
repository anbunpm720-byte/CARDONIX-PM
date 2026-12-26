import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button, Slider
from experiments.experiment_001 import make_sim
from analytics.metrics import local_order


def view(seed=42):
    """Desktop 3D fallback using Matplotlib's interactive backend."""
    sim = make_sim(seed)
    fig = plt.figure(figsize=(9, 7))
    ax = fig.add_axes([0.05, 0.24, 0.9, 0.72], projection="3d")
    p = sim.particles.position
    points = ax.scatter(p[:, 0], p[:, 1], np.zeros(len(p)), s=60, depthshade=False)
    ax.set_zlim(-2, 2)
    ax.set_zlabel("z (planar model)")
    ax.view_init(elev=45, azim=-55)
    state = {"paused": False, "structure": True, "strain": 0, "strained": False}
    pause = Button(fig.add_axes([0.08, 0.09, 0.17, 0.055]), "Pause")
    structure = Button(fig.add_axes([0.28, 0.09, 0.20, 0.055]), "Structure on")
    strain = Button(fig.add_axes([0.51, 0.09, 0.19, 0.055]), "Apply strain")
    speed = Slider(fig.add_axes([0.76, 0.11, 0.19, 0.03]), "Speed", 1, 20,
                   valinit=4, valstep=1)

    def on_pause(_):
        state["paused"] = not state["paused"]
        pause.label.set_text("Resume" if state["paused"] else "Pause")

    def on_structure(_):
        state["structure"] = not state["structure"]
        structure.label.set_text("Structure on" if state["structure"] else "Structure off")

    def on_strain(_):
        if not state["strained"]:
            state["strain"], state["strained"] = 100, True

    pause.on_clicked(on_pause)
    structure.on_clicked(on_structure)
    strain.on_clicked(on_strain)

    def update(_):
        if not state["paused"]:
            for _ in range(int(speed.val)):
                sim.step(temperature=0.15)
                if state["strain"]:
                    sim.deform(np.exp(np.log([1.2, 1/1.2]) / 100))
                    state["strain"] -= 1
        p = sim.particles.position
        points._offsets3d = (p[:, 0], p[:, 1], np.zeros(len(p)))
        if state["structure"]:
            q = local_order(p, sim.box)
            points.set_color(np.column_stack((1-q, np.full(len(q), 0.25), q)))
        else:
            points.set_color("cyan")
        ax.set_xlim(0, sim.box[0])
        ax.set_ylim(0, sim.box[1])
        e = sim.energy()
        ax.set_title(f"N {len(p)}   Step {sim.steps}   U {e['potential']:.2f}   "
                     f"K {e['kinetic']:.2f}   E {e['total']:.2f}")
        return points,

    animation = FuncAnimation(fig, update, interval=40, cache_frame_data=False)
    # Keep the animation alive until the window closes.
    plt.show()
    return animation
