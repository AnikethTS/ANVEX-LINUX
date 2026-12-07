# ADR-009: Promote tested snapshots from testing to stable

- Status: Proposed
- Date: 2026-12-08

## Context

Stable users should receive a snapshot that has already been built, checked, and booted. That path has to be the same one Rolling and testing use, with a stricter gate at the end.

## Decision

The promotion pipeline is:

1. Synchronize and record upstream package versions.
2. Create an immutable candidate snapshot.
3. Build ANVEX packages in isolated workers.
4. Run dependency, signature, SBOM, and provenance checks.
5. In QEMU, test install, boot, upgrade, rollback, and the desktop.
6. Validate the hardware the snapshot claims to support.
7. Publish to the testing repository.
8. Require a human release approval.
9. Atomically promote the snapshot to stable.

## Consequences

- Tooling belongs in `build/` and `release/promotion/`.
- A green package build is not a release. The QEMU transaction tests and the human approval are part of the gate.
- This record stays proposed until those stages exist and have been run once.
