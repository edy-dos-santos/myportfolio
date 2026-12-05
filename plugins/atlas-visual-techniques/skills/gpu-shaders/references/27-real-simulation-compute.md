# 27 · Real numerical simulation (not decorative) via compute in the browser

**Says:** compute shaders don't have to serve only pretty particles. The same GPU solves the equations
of a real physical system (atmosphere, fluid, structure) entirely in the browser, with no server. The
page stops being a showcase and becomes an instrument: the visitor changes a variable and sees the
physics respond.
**Tier:** spectacular · ~170 KB for the wind tunnel demo · WebGPU, with a CPU fallback.

## How it works
The same compute shader that animates decorative particles solves time steps of a real equation
system on a grid. Visualization (color by variable, wind particles, isolines) is just a reading layer
on top of the simulated state.

## Recipe (wind tunnel: Lattice-Boltzmann D2Q9, BGK)
1. Describe the domain as a grid (regular, geodesic or particles) and allocate the physical state in
   GPU buffers. For LBM that is 9 distributions per cell plus an obstacle mask.
2. Each time step is a compute kernel that reads the previous state and writes the next (ping-pong):
   collide (BGK relaxation toward equilibrium), stream, then bounce back at obstacles.
3. Scenes: a von Kármán vortex street behind a cylinder, an obstacle the visitor drags, and a NACA 0012
   airfoil at an angle.
4. **Outlet sponge:** relax toward the inflow velocity near the exit, or the computation explodes.
5. On open, run a **real capability test** (a probe kernel, timed) and choose engine and resolution from
   the result, with a slower CPU engine as a safety net. Don't sniff the user agent.
6. Swap the visual layer without recomputing the simulation: the physical state is one thing, the way
   of looking at it another.

## Pitfalls
- Without a CPU fallback, the site simply doesn't open for people without WebGPU, which is worse than
  degrading quality.
- An outflow boundary that copies its own cell blows up the solution. Use a sponge.
- To read a buffer back from the GPU it needs `COPY_SRC`. Without it the read returns zeros, with no
  error.
- Initial state can be heavy (WebGCM: 98 MB desktop, 25 MB mobile). The simulation is light per frame
  once loaded.

## Accessibility and fallback
DOM captions per variable. Without WebGPU, fall back to a slower CPU engine rather than nothing.

## Don't use when
The goal is only decoration (flocking, attraction). The cheaper family is 23.

## References
WebGCM (Show HN): a live global climate model in WebGPU compute. It has a 27-level hydrostatic
atmosphere on a geodesic C-grid of ~100k–164k cells, moist convection and clouds, an 8-layer ocean,
sea ice, snow and soil over real topography. It tests real device capability on open to choose engine
and resolution: 128 subdivisions (~56 km cells) on desktop and 64 on mobile.
