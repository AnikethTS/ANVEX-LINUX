# Releases

## Policy

- The default edition is ANVEX Stable (ADR-006).
- A feature release is planned about every six months (ADR-007).
- Security and maintenance updates continue in the months between feature releases.
- Rolling exists for users who opt into it.
- Dates and a formal support length are published when the project can keep them. A 12-month maintenance window per feature release is only a proposal.

## Proposed cadence

| Period | Work |
|---|---|
| Month 1 | Upstream integration, package review, snapshot planning |
| Month 2 | Feature work on the desktop and the system |
| Month 3 | Dependency integration and automated VM tests |
| Month 4 | Feature freeze; approved fixes only |
| Month 5 | Beta, release candidates, hardware tests, security review, upgrade tests |
| Month 6 | Stable release: signed promotion, ISO, release notes, upgrade guidance |

This calendar is a planning aid. It starts once a release train actually exists.

## First milestone

**ANVEX 0.1 — First Boot.** An ANVEX-branded Arch live ISO that boots in QEMU, provides networking, detects virtual hardware, and reaches a usable live environment. It is an engineering milestone. It is not a stability claim, and it does not require the custom desktop or the production installer.

`VERSION` stays at `0.1.0-dev` until that ISO has been built and has booted.

## Later phases

1. Foundation — this repository, ADRs, checks, and a disposable Arch VM.
2. First ISO.
3. Performance baseline harness and published method.
4. Snapshot repositories, signing, testing, and promotion.
5. Installer, proven on disposable QEMU disks.
6. Smithay proof of concept that runs Wayland clients. The compositor modesets two virtio-gpu connectors in QEMU, places them side by side, opens libinput on that seat, and maps one client. The measured outputs were Virtual-1 at 1280x800 from x=0 and Virtual-2 at 1024x768 from x=1280, driver `virtio_gpu`, with a software EGL renderer.
7. Panel, dock, launcher, workspaces, themes, and accessibility basics. The first slice is a separate panel process. In the QEMU session the compositor places it across the top of the first output at 32px, the 4px grid times eight, and the panel draws the dark surface `#1B1F27` with accent `#438BFF`. Dock, launcher, workspaces, and accessibility are still open.
8. Beta: hardware, security review, upgrade and recovery results.
9. Stable 1.0: support policy, signed artifacts, release notes, recovery guidance.

## Update transaction

When the update client exists, an update will:

1. Select an approved snapshot.
2. Download packages and verify signatures.
3. Validate the full dependency transaction.
4. Create a pre-update Btrfs snapshot where the install is configured for one.
5. Apply the full package transaction.
6. Regenerate the initramfs and boot artifacts when the transaction needs it.
7. Record the transaction, package set, and snapshot identifiers.
8. Verify the result and point at recovery guidance.

Recovery design is ADR-010.
