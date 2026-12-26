# Experiment 001

## Question

Does a noisy planar Lennard-Jones system develop local sixfold coordination during cooling, and how does its neighbor graph change under a subsequent imposed strain?

## Procedure

1. Initialize 64 particles in a 9.6 by 8.4 periodic box. Start from a rectangular grid and perform eight randomized displacement sweeps, rejecting moves closer than 0.95 sigma. This initialization retains possible grid bias.
2. Draw Gaussian velocities with component standard deviation 0.35 and subtract the mean velocity.
3. Run 1,500 steps with thermostat friction 1 and linearly cool the bath from approximately 0.35 to 0.08.
4. Over 200 steps, apply multiplicative box strain to reach length ratios 1.2 and 1/1.2. Keep the bath at 0.08 and accumulate affine work.
5. Relax for 500 steps at bath temperature 0.08. Save initial, assembled, intermediate, strained and final snapshots.
6. From the final state, run 200 additional unthermostatted steps and report maximum energy deviation relative to max(1, |E_initial|). These diagnostic steps are outside the recorded experiment timeline.

Metrics are sampled every 50 steps and at stage boundaries. The target motif is local triangular coordination, assessed with sixfold bond order. The deformation target is a specified box aspect change. Neither target guarantees a crystalline final state. Compare neighbor graph overlap and affine-corrected RMS against the assembled snapshot.

## Interpretation

Compare initial and assembled psi6 and coordination before interpreting ordering. Inspect spatial snapshots for domains and defects. Compare intermediate, strained and final neighbor graphs with the assembled reference. The thermostat and affine work mean total energy need not stay constant during the experiment. Use the separate NVE diagnostic for numerical conservation.

For research use, repeat across seeds, vary system size and timestep, compare unstrained controls and test alternative initial conditions. A single trajectory cannot establish a phase transition or a material law.
