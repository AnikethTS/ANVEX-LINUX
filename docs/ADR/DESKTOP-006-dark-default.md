# DESKTOP-006: Dark mode default, light mode supported

- Status: Accepted
- Date: 2026-12-08

## Context

The desktop needs a default appearance and a second theme that uses the same layout, so theme support is part of the component design from the start.

## Decision

Dark mode is the default. Light mode is a supported theme with its own tokens. Both themes share components, spacing, and motion rules.

## Consequences

- `desktop/themes/tokens.toml` defines both palettes.
- A component that only renders correctly in one theme is incomplete.
- The default is recorded in `distribution/defaults/baseline.toml`.
