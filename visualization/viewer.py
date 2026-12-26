from experiments.experiment_001 import make_sim
from analytics.metrics import local_order


def view(seed=42):
    """Live planar dynamics in a rotatable VPython scene."""
    from vpython import (canvas, sphere, vector, color, rate, button, slider,
                         wtext, curve, label)

    sim = make_sim(seed)
    scene = canvas(title="CARDONIX PM", width=900, height=600,
                   background=vector(0.06, 0.08, 0.12))
    scene.center = vector(sim.box[0]/2, sim.box[1]/2, 0)
    scene.range = max(sim.box) * 0.65
    scene.forward = vector(-0.4, -0.6, -1)
    scene.userspin = scene.userzoom = scene.userpan = True
    balls = [sphere(pos=vector(*p, 0), radius=0.42, color=vector(0.2, 0.75, 0.95))
             for p in sim.particles.position]
    border = curve(color=color.gray(0.6), radius=0.025)

    def draw_border():
        x, y = sim.box
        border.clear()
        for a, b in [(0, 0), (x, 0), (x, y), (0, y), (0, 0)]:
            border.append(vector(a, b, 0))

    draw_border()
    state = {"paused": False, "speed": 4, "structure": True, "strain": 0, "strained": False}

    def pause(event):
        state["paused"] = not state["paused"]
        event.text = "Resume" if state["paused"] else "Pause"

    def speed(event):
        state["speed"] = int(event.value)

    def structure(event):
        state["structure"] = not state["structure"]
        event.text = "Structure: on" if state["structure"] else "Structure: off"

    def strain(_):
        if not state["strained"]:
            state["strain"] = 100
            state["strained"] = True

    button(text="Pause", bind=pause)
    scene.append_to_caption("  Steps/frame ")
    slider(min=1, max=20, step=1, value=4, bind=speed)
    scene.append_to_caption("  ")
    button(text="Structure: on", bind=structure)
    scene.append_to_caption("  ")
    button(text="Apply strain", bind=strain)
    scene.append_to_caption("\n")
    status = wtext(text="")
    while True:
        rate(30)
        if not state["paused"]:
            for _ in range(state["speed"]):
                sim.step(temperature=0.15)
                if state["strain"]:
                    import numpy as np
                    sim.deform(np.exp(np.log([1.2, 1/1.2]) / 100))
                    state["strain"] -= 1
                    draw_border()
        order = local_order(sim.particles.position, sim.box) if state["structure"] else None
        for index, (ball, p) in enumerate(zip(balls, sim.particles.position)):
            ball.pos = vector(*p, 0)
            ball.color = vector(1 - order[index], 0.25, order[index]) if order is not None else color.white
        e = sim.energy()
        status.text = (f"Particles {len(balls)}    Step {sim.steps}    "
                       f"U {e['potential']:.3f}    K {e['kinetic']:.3f}    E {e['total']:.3f}")
