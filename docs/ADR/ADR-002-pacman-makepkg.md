# ADR-002: pacman and makepkg are the package tools

- Status: Accepted
- Date: 2026-12-08

## Context

Arch already has a package manager, a build tool, and an archive format that the rest of the ecosystem understands. Replacing them at the start would isolate ANVEX from Arch packages.

## Decision

ANVEX uses pacman and makepkg. Build workers wrap makepkg with a controlled configuration. Published archives are `.pkg.tar.zst`.

A different package manager requires a later ADR and a concrete reason.

## Consequences

- Repositories stay pacman-compatible.
- Recipes in `packages/` are PKGBUILDs.
- Upgrades follow pacman's full-system transaction model. See ADR-008.
