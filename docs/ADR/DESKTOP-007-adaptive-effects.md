# DESKTOP-007: Hardware-adaptive graphical effects

- Status: Accepted
- Date: 2026-12-08

## Context

Glass, blur, and shadows are part of the visual direction. On weak hardware they cost frame time and battery. Turning off security features to win that time is rejected by the security baseline.

## Decision

Blur, shadows, and translucency run when the machine can sustain them. The fallback is opaque surfaces and simpler effects. Frame pacing targets a steady 60 FPS and adapts to displays at 120 Hz and above.

Effects are measured. A visual change that misses frames on the reference hardware does not ship as the default.

## Consequences

- The compositor owns the effect level and the fallback.
- Reduced-motion settings also simplify animation (DESKTOP-008).
- Performance comparisons use the method in `docs/ARCHITECTURE.md`.
