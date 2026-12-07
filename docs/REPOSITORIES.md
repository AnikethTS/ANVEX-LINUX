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

A snapshot records the exact package names, versions, dependencies, and provides from a pacman local database. The snapshot id is the sha256 of that package list. `release/promotion/snapshot.py` refuses a set whose dependencies are not satisfied inside the set.

The first candidate is the 204 packages installed in the ANVEX 0.1.0-dev live image, under `repositories/upstream/snapshots/`. The manifest is signed with the development snapshot key. The original `.pkg.tar.zst` files are not in git. A pacman repository database for those files is still to be published.

## Promotion

`snapshot.py promote` writes `pointer.json` for a channel with one atomic replace. Testing and rolling accept a signed, coherent snapshot. Stable accepts that snapshot only when testing already points at it and the command includes an approval name.

The live-image snapshot has not been promoted. ADR-009 still requires a QEMU install, upgrade, and rollback of the snapshot before stable.

## Legal and mirror shape

Whether ANVEX mirrors all of Arch or retains curated snapshots is open. Either choice has to be reproducible and has to respect upstream licenses. That choice becomes an ADR before a public mirror exists.
