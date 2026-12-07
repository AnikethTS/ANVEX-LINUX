# ADR-008: Coherent versioned repository snapshots

- Status: Proposed
- Date: 2026-12-08

## Context

A stable channel is only predictable if the set of packages a user receives is a known, tested whole. Promoting packages one by one lets clients assemble combinations nobody tested.

## Decision

Every candidate and every promoted channel state is an immutable snapshot. The snapshot records exact package versions and the repository database state. ANVEX retains the artifacts required to reproduce and support that snapshot.

Tests run against the full repository transaction. Promotion updates repository metadata atomically. The supported upgrade is pacman's full-system upgrade of one snapshot onto the previous one.

## Consequences

- Snapshot files will live under `repositories/upstream/snapshots/` and the channel directories.
- Partial upgrade guidance is out of policy.
- This record stays proposed until a snapshot can be built, stored, and installed in the VM.
