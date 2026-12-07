# DESKTOP-008: Accessibility and reduced motion

- Status: Accepted
- Date: 2026-12-08

## Context

A polished desktop that only works for a narrow set of users fails the product pillar of simplicity and accessibility. Animation, contrast, and keyboard access have to be designed with the components, not added after the session looks finished.

## Decision

The desktop supports:

- keyboard navigation through shell surfaces
- display scaling
- readable contrast for both themes
- screen-reader access to shell UI
- a reduced-motion setting that shortens or removes the 120–220 ms transitions

Contrast for the starting tokens is still unchecked. Those tokens are not final until that check passes.

## Consequences

- Shell components expose an accessibility tree as they are built.
- Motion in `desktop/themes/tokens.toml` honors `respect_reduced_motion`.
- A feature demo that cannot be completed from the keyboard is incomplete.
