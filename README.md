# CARDONIX PM

A CPU-oriented, coarse-grained particle simulation for exploring local ordering and externally driven structural changes. This is a numerical model, with no claim of manufacturing or manipulating atoms.

## Web laboratory

Open `docs/index.html` in a browser to run the self-contained interactive particle demo. It uses a JavaScript implementation of the planar shifted-force Lennard-Jones model. Drag to rotate, scroll to zoom, and use the controls to pause, reset or apply strain. The recorded order chart comes from the Python seed-42 experiment. The browser trajectory runs independently.

To serve locally, run `python -m http.server 8000 --directory docs` and open [http://localhost:8000](http://localhost:8000). GitHub Pages can serve the `docs/` folder from the main branch.

## Windows setup

From PowerShell in this directory, using an installed compatible Python (3.11 or newer)

```powershell
python --version
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe -m pytest -q
```

The project environment was created with Python 3.13.11 on Windows 11. Activation is unnecessary when using the explicit interpreter. VPython pulls in Jupyter dependencies and may take substantially longer to install than the core stack. For core-only use, install `numpy scipy matplotlib pandas pytest` and select the Matplotlib viewer.

## Run

```powershell
./.venv/Scripts/python.exe main.py --output runs/run_002
./.venv/Scripts/python.exe main.py --viewer
./.venv/Scripts/python.exe main.py --viewer --viewer-backend matplotlib
```

Choose a fresh output directory for each run. Existing output files are protected by the CLI. The default run uses seed 42, 1,500 assembly steps, 200 strain steps and 500 relaxation steps. Change these with `--seed`, `--assembly-steps`, `--strain-steps` and `--relax-steps`. The viewer supports rotation and zoom through the plotting window, pause/resume, steps per frame, local-order coloring and one applied strain cycle. VPython opens a browser scene. Matplotlib requires an interactive GUI backend and a desktop display.

## Outputs

The included first run is in `data/` and `reports/`. CSV contains sampled metrics, JSON contains run settings and the NVE diagnostic, and NPZ contains particle snapshots. Reports include energy/order plots, snapshots, neighbor-graph comparisons and affine energy curvature. The `runs/` directory and virtual environment are ignored by Git.

## Layout

| Directory | Responsibility |
| --- | --- |
| engine | Configuration, time integration and simulation state |
| physics | Particle state, pair forces, boundaries and energy |
| models | Potential, initialization and reduced material observables |
| experiments | Seeded assembly and strain protocol |
| analytics | Local order, neighbor comparisons and energy drift |
| visualization | Interactive viewers and saved plots |
| tests | Automated numerical checks |

See [SCIENTIFIC_MODEL.md](SCIENTIFIC_MODEL.md), [EXPERIMENT_PROTOCOL.md](EXPERIMENT_PROTOCOL.md) and [VALIDATION_REPORT.md](VALIDATION_REPORT.md) for assumptions, measured results and limitations.
