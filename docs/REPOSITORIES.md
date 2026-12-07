# Repositories

Three pacman repositories:

| Repository | Purpose |
|---|---|
| `anvex-core` | System packages, defaults, and integration |
| `anvex-desktop` | Compositor, shell, desktop services, first-party desktop apps |
| `anvex-extra` | Additional applications and optional utilities |

Three channels:

| Channel | Who it is for | What lands there |
|---|---|---|
| `stable` | Everyone, by default | Approved snapshots only |
| `testing` | Testers and contributors | Release candidates and integration builds |
| `rolling` | People who want newer upstream packages | Packages that have passed ANVEX checks and are published continuously |

A package has one history. The channel records which snapshot a user is subscribed to.

## Snapshot contents

A snapshot records the exact package versions and the repository database state. ANVEX keeps the artifacts required to rebuild and to support that snapshot. Manifests, checksums, provenance, SBOMs, and test results stay with it.

The on-disk format is proposed in ADR-008. Directories under `repositories/` are reserved for that format.

## Promotion

ADR-009 proposes the path from an upstream sync to an atomic stable publish, with a human approval after testing. Promotion tooling will live in `release/promotion/`.

## Legal and mirror shape

Whether ANVEX mirrors all of Arch or retains curated snapshots is open. Either choice has to be reproducible and has to respect upstream licenses. That choice becomes an ADR before a public mirror exists.
