# Contributing

ANVEX is a monorepo. Keep a component here until it has its own release cycle, owners, or contribution needs.

## Working rules

- Read the current tree and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) before changing it.
- Describe the change, then implement the smallest increment that moves a milestone forward.
- Add or update a test when the change has behavior to check. `bash tests/foundation/check.sh` is the host suite. Pull requests also compile the compositor and boot the live image.
- Run the relevant checks and record the exact result.
- Record architecture changes as an ADR in `docs/ADR/` before the code depends on them.
- Accepted ADRs are the project baseline. Proposed ADRs still need a prototype or an explicit acceptance.
- Leave a feature undocumented rather than describing it as done. A feature is done when it has been tested.
- Do not overwrite existing files without looking at them first.
- Do not install packages or change configuration on a developer workstation. ISO, partitioning, installer, and boot work belongs in a disposable Arch VM. Say why root is required before asking for it.
- Keep build artifacts, logs, checksums, and provenance. Do not commit them, and do not commit private signing keys.

## Change size

A pull request should do one of these:

- extend the foundation (docs, ADRs, manifests, checks)
- add one package recipe or one build step
- add one installer or ISO slice
- add one desktop component or a focused proof of concept

Cross-cutting rewrites wait until the smaller piece has landed.

## Decisions

Copy the heading style in `docs/ADR/`. Use the next free number. Status is `Proposed` until the change has been validated, then `Accepted`. Desktop-only decisions use the `DESKTOP-` prefix.

## Licensing

Project licensing is not chosen yet. See `LICENSES/README.md`. Do not add a license header that picks one.
