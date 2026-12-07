# ADR-005: archiso builds the first ISO

- Status: Accepted
- Date: 2026-12-08

## Context

ANVEX needs a bootable image before it has a custom desktop or installer. Arch already has live-media tooling that matches the package base.

## Decision

The first ANVEX ISO is generated with archiso. The profile lives under `iso/archiso/profiles/`.

ANVEX 0.1 — First Boot is that image: branded, bootable in QEMU, networked, able to see virtual hardware, and able to start a live environment. The custom desktop and the production installer are later milestones.

## Consequences

- ISO builds run in the disposable Arch VM from `docs/DEVELOPMENT.md`.
- The graphical installer is a separate component under `installer/`. It reuses Arch disk and package tooling where that tooling is sufficient.
