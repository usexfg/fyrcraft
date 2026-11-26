---
name: gold-leaf-typography
description: Build realistic, 3D embossed gold leaf typography, metallic foil gradients, and luxury dark substrates for web interfaces. Use when the user asks for gold text effects, metallic foil typography, 3D embossed lettering, luxury brand wordmarks, OKLCH metallic gradients, SVG specular lighting text filters, or cursor-tracking gold glint components.
---
# Gold Leaf Typography

Generate photorealistic, tactile 24k gold leaf and hot-stamped foil typography using wide-gamut color spaces, procedural SVG 3D lighting filters, Z-axis pseudo-element extrusion, and interactive specular glints.

## When to Use

- The user wants gold, brass, bronze, or metallic foil typography that looks three-dimensional and embossed rather than flat yellow.
- The user asks for CSS, SVG, or vanilla JS techniques to render luxury brand wordmarks, headings, or hero titles with realistic metallic sheen.
- The user wants font recommendations or dark substrate styling paired with metallic foil effects.

## Core Rendering Stack

Combine four distinct layers so the metallic fill, physical bevel, and contact shadow never muddy each other:

### 1. Wide-Gamut Metallic Gradient (`oklch` + `display-p3`)

Avoid flat hex values (`#FFD700`) and standard RGB gradient interpolation, which passes through dull olive-gray midtones. Use at least 5 alternating dark-bronze and bright champagne stops interpolated in `oklch` with a `display-p3` specular peak and an sRGB fallback:

```css
.gold-leaf-text {
  /* sRGB Fallback */
  background-image: linear-gradient(
    135deg,
    #5e3a0c 0%,
    #c8963e 18%,
    #f7e488 36%,
    #fff9db 46%,
    #8a5c18 54%,
    #e5be5c 74%,
    #fff3b8 88%,
    #69420e 100%
  );
  /* Wide-Gamut OKLCH + P3 Upgrade */
  background-image: linear-gradient(
    in oklch 135deg,
    oklch(38% 0.09 65) 0%,
    oklch(71% 0.14 82) 18%,
    oklch(90% 0.16 92) 36%,
    color(display-p3 1 0.97 0.78) 46%,
    oklch(48% 0.11 70) 54%,
    oklch(81% 0.15 88) 74%,
    color(display-p3 1 0.95 0.72) 88%,
    oklch(40% 0.09 65) 100%
  );
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  filter: url(#gold-leaf-emboss);
}
```

### 2. Procedural SVG 3D Bevel and Foil Crinkle Filter

Include a hidden SVG filter once in the DOM to generate a rounded height map from `SourceAlpha`, blend micro-hammered foil texture via `feTurbulence`, and compute Phong specular highlights via `feSpecularLighting`:

```html
<svg width="0" height="0" aria-hidden="true" style="position:absolute;pointer-events:none;">
  <defs>
    <filter id="gold-leaf-emboss" x="-15%" y="-15%" width="130%" height="130%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.042" numOctaves="3" seed="11" result="foilCrinkle" />
      <feGaussianBlur in="SourceAlpha" stdDeviation="1.9" result="glyphBevel" />
      <feComposite in="glyphBevel" in2="foilCrinkle" operator="arithmetic" k1="0" k2="0.88" k3="0.12" k4="0" result="texturedHeightMap" />
      <feSpecularLighting in="texturedHeightMap" surfaceScale="5.5" specularConstant="1.2" specularExponent="26" lighting-color="#fff5c8" result="specularRim">
        <fePointLight id="gold-point-light" x="300" y="-60" z="75" />
      </feSpecularLighting>
      <feComposite in="specularRim" in2="SourceAlpha" operator="in" result="clippedSpecular" />
      <feComposite in="SourceGraphic" in2="clippedSpecular" operator="arithmetic" k1="0" k2="1" k3="0.85" k4="0" result="gildedSurface" />
      <feDropShadow dx="0" dy="2" stdDeviation="1.2" flood-color="#0d0600" flood-opacity="0.85" />
    </filter>
  </defs>
</svg>
```

### 3. Z-Axis Pseudo-Element Extrusion

Never apply `text-shadow` directly to an element with `background-clip: text; color: transparent`, as the shadow renders over the transparent fill and muddies the gold. Push physical 3D extrusion onto `::before` using `content: attr(data-text)` behind the main layer (`z-index: -1`), and place a diagonal specular glint sweep on `::after` (`z-index: 3`).

- **Raised Emboss:** Add a `1px` bright top-left highlight (`0 -1px 1px rgba(255, 248, 214, 0.65)`) and stacked dark bronze step shadows below (`0 1px 0 #6e4512`, `0 2px 0 #4d2e09`, `0 3px 0 #331d04`, `0 8px 16px rgba(0, 0, 0, 0.9)`).
- **Hot-Foil Deboss:** Invert the lighting with a dark inner top edge and a subtle catch-light along the bottom lip.

### 4. Interactive Light Tracking and Scroll Glint

- Update `<fePointLight>` `x` and `y` attributes smoothly via `requestAnimationFrame` on `pointermove` (using coordinates relative to the nearest gold element's bounding box) so bevel highlights tilt dynamically with the user's cursor.
- Drive a CSS custom property (`--glint-pos`) from scroll progress (`(vh - rect.top) / (vh + rect.height)`) to sweep a diagonal sheen across headings as they scroll through the viewport. Respect `prefers-reduced-motion: reduce`.

## Typography and Substrate Rules

- **Recommended Google Fonts:**
  - *Chiseled Roman / Luxury Wordmarks:* `Cinzel Decorative` or `Cinzel` (weights 700-900, uppercase, `letter-spacing: 0.08em`).
  - *High-Contrast Bond-Certificate Serif:* `Playfair Display` (weights 700-800) or `Cormorant Garamond` (weights 600-700).
  - *Heavy Editorial Display:* `DM Serif Display` (weight 400 display).
  - *Soft-Bevel Hot-Stamp Variable Font:* `Fraunces` (weights 700-800 with `font-variation-settings: "SOFT" 50, "opsz" 72`).
  - *Architectural / Modern Bullion:* `Goldman` (weight 700) or `Syne` (weights 700-800).
- **Minimum Weight Floor:** Use font weights of `600` or heavier (except naturally heavy display faces like `DM Serif Display`). Thin hairline scripts vanish under `feGaussianBlur` bevel filters.
- **Mobile Optical Gain:** Below `480px` viewport width, add `-webkit-text-stroke: 0.35px rgba(212, 166, 76, 0.35)` so thin serifs do not antialias away.
- **Dark Textured Substrate:** Pair gold foil with deep off-black warm charcoal (`#0a0806`), espresso (`#140d07`), or midnight navy (`#080e1c`) layered with subtle SVG fractal noise (`opacity: 0.045`) to simulate cotton-rag paper or matte leather.

## Gotchas

- Always require a `data-text` attribute on the HTML element matching its inner text so `::before` and `::after` pseudo-elements render exact glyph geometry.
- Ensure at least `0.04em` letter-spacing on all-caps titles so stacked 3D `text-shadow` layers do not collide across adjacent characters.
- Only include the `<svg>` filter definition once per document to avoid duplicate ID collisions.
