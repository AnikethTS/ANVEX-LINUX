# ADR-001: Arch Linux is the permanent upstream foundation

- Status: Accepted
- Date: 2026-12-08

## Context

ANVEX needs a permanent base with a large, maintained package set and a normal Linux userspace. The desktop, installer, and release process are the product. Rebuilding the operating system from scratch would spend the project on bootstrap work.

## Decision

Arch Linux is the permanent upstream foundation. ANVEX is an Arch-based distribution for x86_64. It consumes and integrates Arch packages. ANVEX owns its branding, desktop, installer, system defaults, package recipes, repositories, and release engineering.

The inherited baseline is glibc, systemd, Linux LTS, systemd-boot, dracut, Mesa, PipeWire, and NetworkManager. Further architectures are future scope.

## Consequences

- Upstream changes reach users through ANVEX snapshots, not through an independent operating-system bootstrap.
- ANVEX maintains its own packages and patches where they produce a clear product benefit.
- Developers need an Arch environment for package and ISO work. See `docs/DEVELOPMENT.md`.
