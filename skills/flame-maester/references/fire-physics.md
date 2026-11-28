# Fire Physics Reference

## Plume Dynamics

- Base region: relatively laminar for small flames (candles, matches). Transition to turbulence occurs within a few flame widths.
- Rise velocity scales roughly with the square root of the heat release rate for buoyant plumes.
- Entrainment: surrounding air is continuously mixed into the rising column, cooling and diluting the mixture.
- Large-scale structures: coherent vortices form on the order of the flame diameter and control the overall swaying motion.

## Temperature & Color

Approximate black-body / chemiluminescence correspondence (order-of-magnitude):

- < 1000 K → deep red / barely visible
- 1000–1400 K → orange-red
- 1400–1700 K → bright orange-yellow
- 1700–2000 K → yellow-white
- > 2000 K (lean, oxygen-rich zones) → blue chemiluminescence (CH*, C2*)

Soot continuum emission dominates the warm colors in most diffusion flames. Blue is usually restricted to the primary reaction zone near the fuel source in laminar flames.

## Flicker Spectrum

Real flame luminance time series contain:

- Low-frequency sway / bulk motion: 0.1–0.8 Hz (driven by large vortices and ambient air currents)
- Mid-frequency “licking” / detachment: 1–4 Hz
- High-frequency noise / crackle: 5–20 Hz (small-scale turbulence and combustion instability)

A convincing digital flame should superpose at least two or three of these bands with independent phase and amplitude. Pure sinusoidal flicker looks artificial.

## Heat Distortion

Refractive index of air decreases with temperature. Optical path length differences produce the characteristic shimmering. In rendering this is usually approximated by:

- Screen-space distortion driven by a low-frequency noise field whose intensity scales with local heat
- Or by actual ray bending in path tracers when volume density and temperature fields are available

## Embers & Soot

- Glowing embers: small Lagrangian particles with high emission and short lifetime, advected by the velocity field and subject to drag.
- Soot: dark, absorbing particles or density that reduce optical thickness and create the black trails often seen on the lee side of a flame.