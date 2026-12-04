---
version: "DESIGN-NVIDIA.md"
name: NVIDIA DLI Satellite Vitrine
description: >-
  Visual tokens for the entire AgroGuard web front: command center (index.html),
  satellite vitrine (satellite.html), README figures, and portfolio screenshots.
colors:
  background: "#000000"
  surface: "#0d0d0d"
  text: "#ffffff"
  text-muted: "#b3b3b3"
  link: "#76B900"
  link-hover: "#8fd100"
  border: "#333333"
typography:
  body:
    fontFamily: "Inter, Segoe UI, system-ui, sans-serif"
    fontSize: 16px
    lineHeight: 1.5
  mono:
    fontFamily: "IBM Plex Mono, Consolas, monospace"
layout:
  maxWidth: 1120px
  footerColumns: 4
  gutter: 24px
---

# NVIDIA DLI front (command center + satellite)

Apply these tokens to **`web/index.html`** (`styles.css` / `app.js`) and **`web/satellite.html`** (`satellite.css`), plus README figures and portfolio screenshots. `docs/DESIGN.md` is retained as historical Palantir analysis only.

## Palette

| Token | Hex | Use |
|-------|-----|-----|
| Background | `#000000` | Page canvas |
| Surface | `#0d0d0d` | Cards, code blocks |
| Text | `#ffffff` | Headlines, body |
| Muted | `#b3b3b3` | Captions, meta |
| NVIDIA green | `#76B900` | Links, CTAs, accents |
| Green hover | `#8fd100` | Link hover |
| Hairline | `#333333` | Dividers |

## Typography

- **Headlines:** Inter 600, white on black.
- **Body:** Inter 400.
- **Labels / pipeline steps:** IBM Plex Mono 10–12px, muted or green.

## Layout (DLI footer pattern)

- Hero: one-line value prop + green primary CTA.
- **Four columns** below the fold: Pipelines | Data | Train | Links (or project-specific equivalents).
- Footer bar: copyright left, green text links right.

## CTAs

- Primary button: `#76B900` fill, black text, no radius > 4px.
- Secondary: 1px `#76B900` outline, white text.

## Cross-links

- Command center (Palantir): `web/index.html` → `/0.7` Flood.
- Docs: `docs/ARCHITECTURE.md` — two-pillar architecture (lakehouse + satellite).

## References (content, not assets)

- NASA IMPACT ETCI / citizen-science flood segmentation ([bit.ly/etci-code](https://bit.ly/etci-code)).
- NVIDIA DLI geospatial / Sen1Floods11 flood detection coursework.
- GTC geospatial remote sensing (Sentinel-1 VV/VH).