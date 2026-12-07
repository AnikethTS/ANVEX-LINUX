# ADR-007: Six-month feature releases with security updates between them

- Status: Accepted
- Date: 2026-12-08

## Context

A stable edition needs a visible cadence. Freezing a system for half a year would withhold security fixes, which breaks the product promise.

## Decision

ANVEX plans one feature release about every six months. Security and maintenance updates continue between feature releases.

A published calendar and a formal support length wait until the project can sustain them. Twelve months of maintenance per feature release is a proposal, not a commitment.

## Consequences

- Critical fixes have a path that does not wait for the next feature release.
- The month-by-month cycle in `docs/RELEASES.md` is a planning aid for when a release train exists.
- Support copy in release notes stays inside what the project has actually staffed.
