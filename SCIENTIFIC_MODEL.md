# Scientific model

## Assumptions

Particles move in a two-dimensional plane. The interactive scene is rendered in three dimensions to allow camera inspection. Particles are classical, isotropic, identical in the experiment, and represent coarse-grained degrees of freedom. The simulation uses reduced units with energy epsilon, length sigma, mass m and time sigma sqrt(m/epsilon). The default epsilon, sigma and mass are 1. There is no atomistic parameter calibration.

## Interaction

For separation r, the Lennard-Jones potential is U(r) = 4 epsilon [(sigma/r)^12 - (sigma/r)^6]. Its outward radial force is f(r) = 24 epsilon/r [2(sigma/r)^12 - (sigma/r)^6]. With cutoff rc, the implemented potential below rc is U_s(r) = U(r) - U(rc) + (r - rc) f(rc). Its radial force is f_s(r) = f(r) - f(rc). Both vanish at and beyond rc. For d = x_i - x_j, the force on i is f_s(r) d/r and the force on j is its negative. Coincident particles are rejected.

Periodic boundaries use the nearest image in a rectangular box. Each box length must be at least twice the cutoff. Nonperiodic boundaries use specular reflection at the walls. These choices omit long-range corrections, internal degrees of freedom and many-body interactions.

## Dynamics and energy

Velocity Verlet applies a half force kick, a position drift and a second half kick. The default step is 0.002 reduced time units. Potential energy sums each unordered pair once. Kinetic energy is sum_i m_i |v_i|²/2. Their sum is conserved approximately in unforced, unthermostatted NVE dynamics.

During assembly and relaxation, symmetric Ornstein-Uhlenbeck velocity updates surround the Verlet step. For friction gamma and half-step h, v is updated to exp(-gamma h) v plus Gaussian noise with component variance T (1-exp(-2 gamma h))/m. The Boltzmann constant is 1 in reduced units. The seeded generator controls noise and initialization. Thermostatted energy can change through heat exchange.

## Structural measurements

For neighbors within 1.45 sigma, local sixfold order is |sum_j exp(6 i theta_ij)/n_i|. The reported psi6 is the mean of these magnitudes, with zero for isolated particles. High local values can indicate triangular coordination but do not establish a single crystal. Coordination is the mean neighbor count. Anisotropy is |mean_bonds exp(2 i theta)| and is sensitive to the chosen neighbor radius.

RMS displacement accumulates per-step minimum-image motion, excluding affine box deformation. Snapshot comparisons use particle-indexed neighbor edges and their Jaccard overlap. Affine-corrected RMS compares current positions with the scaled reference using the current minimum image. It measures net periodic displacement, not total path length. The comparison assumes periodic boundaries.

## Reconfiguration

The experiment imposes a volume-preserving planar strain by multiplying x by 1.2 and y by 1/1.2 over the strain stage. Positions and box lengths scale together, while velocities remain unchanged. The sum of potential-energy changes at each affine update is the recorded external work. This is a driven deformation, and the resulting topology can relax through dynamics. No particle is assigned a final lattice site.

## Scope

Number density and kinetic temperature are simple state observables. The temperature estimate uses two velocity degrees of freedom per particle and does not subtract center-of-mass motion.

The material report estimates the fixed-coordinate energy curvature per area under infinitesimal area-preserving log strain. It uses a centered finite difference with strain 0.0001. This affine quantity omits relaxation and thermal fluctuations and should not be interpreted as an equilibrium elastic modulus. The model does not predict calibrated elastic constants, real material properties or experimentally verified behavior. Pair evaluation stores all unordered pairs and scales quadratically in memory and time. It is intended for small systems.
