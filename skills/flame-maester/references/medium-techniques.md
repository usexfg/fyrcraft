# Medium-Specific Techniques

## High-End 3D / VFX

- Prefer volumetric emission + absorption (OpenVDB, NanoVDB, or equivalent).
- Drive density and temperature with a fluid solver or high-quality flipbook + curl noise.
- Use physically based emission (black-body or measured fire spectra).
- Shadow: path tracing or deep shadow maps.
- Heat haze: refractive volume or post-process distortion driven by the temperature field.

## Real-Time / Games / Engines

- Layered billboards or camera-facing cards with animated UV scroll + noise.
- Mesh cards with vertex animation for large-scale sway.
- Shader: multi-octave Perlin/Worley/curl noise, buoyancy term (upward advection), multi-frequency time modulation.
- Soft shadows via filtered shadow maps or screen-space techniques.
- Embers as GPU particles with short lifetime and high emission.

## Web / Canvas / WebGL / Node.js

- Canvas 2D: multiple overlapping radial gradients + noise-modulated alpha, updated each frame with independent frequency offsets.
- WebGL: fragment shader with 3D or 4D noise, domain warping for turbulence, and a simple buoyancy bias.
- Node.js generative: pure mathematical description (noise libraries) that can drive either canvas, SVG, or server-side image generation.
- Always expose the flicker frequencies as controllable parameters.

## Pixel Art & Limited Palette

- Design 4–8 carefully hand-crafted frames that cycle with non-uniform timing (respect the multi-frequency spectrum).
- Value hierarchy is more important than hue count: dark base → mid orange → bright core.
- Softness via dithering or ordered dither patterns that follow the flame silhouette.
- Shadows: reduce value and shift hue slightly cooler or toward the local ambient, never pure black.

## MS Paint / Crude Raster Tools

- Work from dark to light in successive passes.
- Use the airbrush / spray for soft outer envelopes.
- Freehand the bright core with a smaller brush, always slightly off-center and asymmetric.
- For animation: save successive frames and cycle them; introduce small positional and intensity offsets each frame.
- Never draw a perfect teardrop or symmetric shape.

## Generative / Procedural Code

- Core loop: density = f(noise(p + buoyancy*t), multi-frequency time terms)
- Color = black-body approximation or simple ramp based on density and a “temperature” proxy.
- Output can target any of the above media; keep the physical parameters (rise speed, turbulence scale, frequency bands) as the single source of truth.