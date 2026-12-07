# ANVEX Linux

<p align="center">
  <img src="distribution/branding/logo.png" alt="ANVEX Linux" width="480">
</p>

Performance without compromise.

ANVEX is an Arch-based Linux distribution with a custom Wayland desktop, a stable release channel, its own signed repositories, and a first-party installer. It is aimed at everyday desktop users, Linux enthusiasts, and developers, using one operating system and optional installation profiles.

This repository is the monorepo for that work. The version in `VERSION` is `0.1.0-dev`. The current target is **ANVEX 0.1 — First Boot**: an ANVEX-branded live ISO that boots in QEMU, brings up networking, detects virtual hardware, and starts a usable live environment. That ISO has not been built yet.

The source baseline is [docs/ANVEX_Linux_Technical_Blueprint.pdf](docs/ANVEX_Linux_Technical_Blueprint.pdf). Decisions move forward through records in [docs/ADR](docs/ADR/README.md).

## Locked baseline

- Arch Linux is the permanent upstream. ANVEX integrates Arch packages and owns its branding, desktop, installer, defaults, recipes, repositories, and release process.
- pacman and makepkg are the package tools. Archives are `.pkg.tar.zst`.
- Stable is the default edition. Feature releases land about every six months, and security and maintenance updates continue between them. Rolling is optional.
- The desktop is a Rust Wayland session. Panel, dock, launcher, and the other shell pieces run as separate processes. Smithay is the compositor candidate and still needs a proof of concept.
- The first ISO is produced with archiso.

## Layout

| Path | What belongs here |
|---|---|
| `distribution/` | Install profiles, system defaults, branding, release policy |
| `packages/` | PKGBUILDs and repository manifests |
| `repositories/` | Upstream sync, snapshots, channel metadata, signing policy |
| `build/` | makepkg configuration, workers, dependency checks, reproducibility, SBOMs |
| `release/` | Promotion, changelogs, advisories, rollback records |
| `installer/` | Graphical installer engine, UI, partitioning, hardware detection |
| `iso/` | archiso profile for the live image |
| `desktop/` | Compositor, shell, themes, and first-party desktop applications |
| `system/` | Boot, security, networking, and recovery design |
| `tests/` | Package, upgrade, boot, installer, hardware, and performance tests |
| `docs/` | Architecture, packaging, repositories, releases, development, ADRs |

## Status

Phase 1 is the foundation in this tree: layout, architecture notes, accepted decisions, and a local check for those files. No package has been built, no repository has been published, and no desktop session exists.

## Development

ISO builds, package builds, and boot tests run in a disposable Arch virtual machine. This checkout can sit on any host. See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

```bash
bash tests/foundation/check.sh
```
