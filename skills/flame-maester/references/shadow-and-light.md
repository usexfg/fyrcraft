# Shadow & Light from Fire

## Light Characteristics

- Spectral power distribution is strongly biased toward the red-orange-yellow range. Never treat fire light as neutral white.
- Intensity fluctuates with the same multi-frequency spectrum as the visible flame.
- Spatial extent of the source is large and changing; therefore shadows are soft and time-varying.
- Inverse-square falloff is modulated by atmospheric absorption and scattering (especially in smoky or dusty environments).

## Soft Shadow Techniques by Medium

**Offline / high-quality**
- Area lights or mesh lights whose shape follows the current flame volume.
- Path-traced soft shadows or multi-sampled shadow maps with large penumbra.
- Colored bounce and subsurface scattering on nearby materials.

**Real-time**
- Cascaded or exponential shadow maps with large filter kernels.
- Screen-space soft shadows or contact-hardening shadows.
- Secondary light probes or lightmaps that capture the warm fill.

**Stylized / limited**
- Paint or dither a soft gradient from the lit side into the shadow, using the same warm palette.
- Avoid hard black silhouettes; let the shadow edge contain residual orange or red.

## Interaction with Environment

- Nearby surfaces receive both direct emission and indirect bounce.
- Smoke and heat haze further soften and tint the light.
- Reflective or specular materials will show moving caustics or specular highlights that dance with the flame.

## Practical Checklist

When placing fire in a scene, always answer:

1. Where is the brightest core relative to the objects?
2. How soft and what color are the primary shadows?
3. Is there warm fill light on surfaces that face the fire?
4. Does the shadow edge itself move and breathe?