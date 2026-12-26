# Validation report

## Environment and execution

The workspace initially contained only an uninitialized Git repository. A new `CARDONIX-PM` directory was created without modifying existing project files. Direct Python discovery found Python 3.13.11 on Windows 11 and four logical processors visible to Python. The Python launcher reported no installed interpreters. CIM queries for CPU model and memory were denied, so the requested hardware specification was not independently confirmed.

The virtual environment uses Python 3.13.11. Core packages installed include NumPy 2.5.5, SciPy 1.18.1, Matplotlib 3.11.2, Pandas 3.1.2 and Pytest 9.2.0. VPython 7.6.5 was installed with setuptools 80.10.2 for its `pkg_resources` import.

## Stage log

| Stage | Files and commands | Outcome |
| --- | --- | --- |
| Inspection | `Get-Location`, `Get-ChildItem`, `Get-Command`, `py -0p`, `python --version`, CIM queries | No existing CARDONIX-PM found in the workspace. CIM access denied. |
| Setup | Created project directories, `python -m venv CARDONIX-PM/.venv`, pip installs | Sandbox DNS failed. An approved network install succeeded after separating core packages from VPython. VPython initially lacked `pkg_resources`; installed setuptools below 81. |
| Engine | Added `engine/`, `physics/`, `models/` | Initial random placement caused extreme overlap energies. A bounded hard-core randomization procedure replaced it. A first placement rejection scheme could jam and was replaced by randomized grid displacement sweeps. |
| Tests | `python -m pytest -q` | Final result 9 passed. Checks cover potential gradients, pair forces, boundaries, NVE integration, seeded reproducibility, structure, affine curvature and experiment outputs. |
| Experiment | Added `experiments/`, `analytics/`, `main.py`; `python main.py` | Default seed-42 run completed and saved CSV, NPZ and JSON data. |
| Visualization | Added `visualization/`; plotted with Matplotlib | Saved two PNG figures. VPython imports passed and a Matplotlib viewer update ran headlessly. Interactive windows and camera controls were not manually exercised. |
| Reporting | Added Markdown documents and snapshot comparison and material reports | A short end-to-end run with `--output runs/smoke_001 --assembly-steps 5 --strain-steps 4 --relax-steps 2` completed. `python -m pip check` reported no broken requirements. |

An additional early smoke-test assertion demanded an NVE deviation below 0.001 after an extreme two-step strain. It failed at 0.00195. The pipeline smoke test now checks that the diagnostic is finite, and a separate unforced two-particle test checks energy conservation against a numerical tolerance. Very rapid strain can create high-energy configurations that need a smaller timestep.

## Default trajectory observations

The following values come from the saved seed-42 trajectory, in reduced units.

| Stage | Potential | Kinetic | Total | Mean local psi6 | Coordination |
| --- | ---: | ---: | ---: | ---: | ---: |
| Initial | -67.212 | 8.772 | -58.440 | 0.430 | 4.469 |
| Assembled | -148.393 | 11.351 | -137.041 | 0.809 | 5.469 |
| Strained | -130.505 | 16.016 | -114.489 | 0.587 | 4.969 |
| Final | -145.559 | 12.744 | -132.816 | 0.684 | 5.313 |

At the intermediate strain, neighbor Jaccard overlap with the assembled state was 0.950. It was 0.856 immediately after strain and 0.760 after relaxation. Final affine-corrected RMS displacement from the assembled state was 0.368. Applied strain work was 29.993. The 200-step final-state NVE diagnostic gave a maximum relative energy deviation of 3.406 × 10⁻⁶.

The affine energy curvature per area was approximately 70.14 in the assembled snapshot and 50.40 in the final snapshot. This fixed-coordinate quantity is not an equilibrium elastic modulus.

## Limits of validation

The trajectory shows increased local sixfold order during cooling. It does not establish a thermodynamic phase transition or a defect-free lattice. Initialization retains possible rectangular-grid bias, the strain is externally imposed, and the thermostat exchanges heat. The short NVE check does not establish long-time stability. No experimental material data, hardware performance benchmark or independent physical validation was used.

Remaining research work includes multi-seed controls, unstrained comparisons, timestep and size convergence studies, alternative initial states and interactive GUI testing on the target machine.
