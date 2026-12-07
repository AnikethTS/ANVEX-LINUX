# ADR-003: ANVEX publishes signed package repositories

- Status: Accepted
- Date: 2026-12-08

## Context

Users need a place to get ANVEX packages and defaults that is distinct from Arch's own repositories, with a trust path ANVEX controls.

## Decision

ANVEX maintains signed pacman repositories:

- `anvex-core` for essential system packages, defaults, and integration
- `anvex-desktop` for the compositor, shell, desktop services, and first-party desktop applications
- `anvex-extra` for additional applications and optional utilities

Clients verify package and repository signatures. Build credentials and the release-signing key are different. Private keys stay out of git.

## Consequences

- Signing policy lives in `repositories/signing/`.
- The key ceremony and public-key distribution are still to be specified before the first public repository.
- SBOMs and build provenance are part of publication, as described in `docs/PACKAGING.md`.
