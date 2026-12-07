# Packaging

ANVEX uses pacman and makepkg. Build scripts wrap those tools. A new package manager, or a new archive format, needs its own ADR and a reason stronger than preference.

## Recipes

- PKGBUILDs are versioned in `packages/`.
- `packages/core/` feeds `anvex-core`.
- `packages/desktop/` feeds `anvex-desktop`.
- `packages/applications/` feeds `anvex-extra` unless a desktop component must ship in `anvex-desktop`.
- `packages/kernel/` holds kernel-related recipes if ANVEX ships any beyond Arch's `linux-lts`.
- The repository each package belongs to is declared in the recipe and matches `packages/manifests/repositories.toml`.

## Builds

Workers run makepkg in a clean, isolated environment. A published artifact records:

- the git revision of the recipe
- source checksums
- the build environment
- the build log
- an SBOM
- the artifact hash

Signature checks run before a snapshot can be promoted. See `repositories/signing/README.md` and `build/README.md`.

## Upgrades

pacman upgrades the system as one transaction. ANVEX snapshots preserve that model. Repository metadata for a channel moves in one publish, so a client never sees a half-updated database.

## What ANVEX rebuilds

ANVEX rebuilds a package when the product needs a default, a patch, or a desktop component Arch does not ship. Everything else is consumed from Arch and pinned by the snapshot. The point of a patch is a measured product benefit.
