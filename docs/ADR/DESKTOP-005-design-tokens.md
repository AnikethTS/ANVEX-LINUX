# DESKTOP-005: Centralized design tokens

- Status: Accepted
- Date: 2026-12-08

## Context

Panel, dock, launcher, and settings need the same spacing, color, type, and motion. Hard-coding those values in each component will drift.

## Decision

The desktop uses one token set, stored in `desktop/themes/tokens.toml`.

Starting values:

| Token | Dark | Light |
|---|---|---|
| Background | `#101216` | `#F5F6F8` |
| Surface | `#1B1F27` | `#FFFFFF` |
| Elevated surface | `#272D38` | `#E9EDF3` |
| Primary text | `#F3F5F8` | `#171B22` |
| Secondary text | `#9CA6B5` | `#596474` |
| Accent | `#438BFF` | `#286FDC` |

Corner radii are 8, 12, 18, and 20 px. Spacing uses a 4 px grid. Typical motion is 120–220 ms. Typography is a variable sans-serif; the typeface is not chosen yet. Icons are one original family.

## Consequences

- Components read tokens from this file or from a generated form of it.
- The values stay provisional until contrast and device checks pass.
- A new color or radius is added to the token file first.
