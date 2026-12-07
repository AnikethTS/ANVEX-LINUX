# Architecture

ANVEX Linux is a performance-focused Arch-based distribution. Everyday desktop use, enthusiast control, and developer workflows share one system. Profiles add optional pieces. They do not become separate editions.

The product promise is a responsive desktop, a stable default with an optional Rolling channel, a macOS-inspired Wayland session built from ANVEX's own interface, an installer that can encrypt a disk safely, and developer tools that stay optional.

Tagline: **Performance without compromise.**

This document follows the December 2026 blueprint. When the two disagree, the accepted ADR wins. The blueprint PDF is kept beside this file for the original wording.

## Layers

```
ANVEX Desktop
  compositor, shell, panel, dock, launcher, settings
        |
ANVEX System Layer
  defaults, services, networking, security, recovery
        |
ANVEX Package and Release Infrastructure
  recipes, builds, snapshots, signing, promotion
        |
Arch Linux
  pacman, glibc, systemd, kernel, Mesa, core userspace
```

ANVEX owns the top three layers. The core operating system stays Arch. A fork of an upstream package needs a product reason and an ADR.

## Technology baseline

| Component | Decision | Record |
|---|---|---|
| Upstream | Arch Linux, permanently | ADR-001 |
| Architecture | x86_64 | ADR-001 |
| Packages | pacman, makepkg, `.pkg.tar.zst` | ADR-002 |
| Repositories | Signed `anvex-core`, `anvex-desktop`, `anvex-extra` | ADR-003 |
| Kernel | Linux LTS by default | Open: optional newer kernel |
| Init | systemd | ADR-001 |
| Boot | systemd-boot, UEFI-first | ADR-001 |
| Initramfs | dracut | ADR-001 |
| Filesystem | Btrfs, with ext4 offered where the installer supports it | ADR-010 |
| Encryption | LUKS2 | ADR-010 |
| Desktop | Custom Wayland session, Rust first | ADR-004, DESKTOP-001, DESKTOP-003 |
| Compositor framework | Smithay, pending a proof of concept | DESKTOP-002 |
| Graphics | Mesa, EGL/OpenGL first | DESKTOP-007 |
| Audio | PipeWire | — |
| Networking | NetworkManager | — |
| ISO | archiso | ADR-005 |
| Editions | Stable default, Rolling optional | ADR-006 |
| Cadence | Six-month feature releases, security updates in between | ADR-007 |

Defaults are also recorded in `distribution/defaults/baseline.toml`.

## Releases

Channels are promotion policies, not three forks of the package set.

1. Record the Arch versions ANVEX will consume.
2. Freeze an immutable candidate snapshot.
3. Build ANVEX packages on isolated workers.
4. Check dependencies, signatures, SBOMs, and provenance for the whole transaction.
5. Run QEMU install, boot, upgrade, rollback, and desktop tests.
6. Validate hardware that the current matrix claims to support.
7. Publish to the testing repository.
8. Require a human approval.
9. Promote repository metadata atomically to stable.

ADR-008 and ADR-009 describe that pipeline and are still proposed. The support window is also open. Twelve months per feature release is a proposal, and it stays unpublished until the project can sustain it.

## Desktop

The session is compositor-led and split across processes. systemd user services supervise the shell components. System integration uses D-Bus. Windows and input use Wayland protocols. Notifications use the freedesktop notification protocol.

The visual direction is a dark, glassy desktop: top panel, floating dock, workspace overview, and short animations (120–220 ms) that turn off when the user asks for reduced motion. Light mode uses the same components. Tokens live in `desktop/themes/tokens.toml`.

First-party applications on the roadmap are Search, Control, Settings, Notifications, and Files.

Provisional interaction targets, for reference hardware, once that hardware is named:

| Interaction | Target |
|---|---|
| Launcher visible | Under 150 ms |
| Panel feedback | Under 50 ms |
| Animation | 60 FPS, adapting to 120 Hz and higher |

These are engineering targets. They are not measurements.

Performance measurements for the live image are `tests/performance/measure.py`, with the method in `tests/performance/METHOD.md`. Each published run keeps every trial and reports minimum, median, and maximum. Boot time is host start to the live shell, plus the guest's kernel and userspace split. Login-to-desktop, launch time, input latency, and frame pacing begin when the desktop session exists. Comparisons with other distributions use this same harness on the same machine.

## Installer and ISO

archiso produces the live image. The first milestone is a branded ISO that boots in QEMU. The graphical installer comes after that and must show a preview before it writes a partition table, creates LUKS, or touches another operating system.

## Monorepo

Components stay in this repository until one of them needs an independent release or a separate set of contributors. The directory map is in the root README.

## Open decisions

Each of these needs a prototype or an ADR before code depends on it.

| Topic | Current position |
|---|---|
| Support lifetime | 12 months is a proposal. |
| Newer kernel | LTS is the default. An optional current kernel is undecided. |
| Mirror vs retained snapshots | Must stay reproducible and legally distributable. |
| Smithay scope | Multi-GPU, multi-monitor, session, rendering, and protocols need a proof of concept. |
| Shared UI toolkit | Pick after a small prototype. One toolkit family. |
| Secure Boot | Keys, enrollment, and user trust are undefined. |
| Installer backend | Evaluate existing disk libraries before writing low-level partitioning code. |
| Hardware matrix | Minimum and recommended hardware follow real-device testing. |
| Project license | Undecided. See `LICENSES/README.md`. |

## Risks worth designing for

Arch will change underneath a snapshot, so promotion tests the whole transaction. The desktop is large, so components stay separate and features arrive in stages. Rollback has to include the package database and boot chain. Installer bugs can destroy data, so disk tests use disposable virtual disks. Support promises wait until someone can keep them.
