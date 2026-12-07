# ADR-010: Btrfs snapshots inside a complete recovery design

- Status: Proposed
- Date: 2026-12-08

## Context

Btrfs snapshots are the usual way to undo a bad upgrade. A snapshot of the root filesystem can still leave the system unbootable or inconsistent if the package database, kernel, initramfs, EFI binaries, or home subvolume moved differently from the root tree.

## Decision

The default filesystem is Btrfs. Recovery uses subvolumes, the pacman database, boot entries, and the EFI system partition as one design. LUKS2 covers encrypted installs. The installer may also offer ext4 where that path is supported.

A pre-update snapshot is created when the install is configured for one. Rollback restores a coherent system state. Copying an old filesystem tree back by itself is not the recovery procedure.

## Consequences

- Subvolume layout is a blocker for the installer and for update transactions.
- `system/recovery/` holds that design before either tool writes disks.
- Disk experiments use disposable QEMU images.
- This record stays proposed until the subvolume layout and a tested rollback exist.
