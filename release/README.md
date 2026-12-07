# Release

Promotion from a tested snapshot to a channel, plus the human-facing records around that promotion.

| Path | Contents |
|---|---|
| `manifests/` | Signed manifests for promoted snapshots. |
| `promotion/` | `snapshot.py` creates a snapshot from a pacman local database, checks that every dependency is inside the set, signs the manifest, and promotes a channel pointer. |
| `changelogs/` | Release notes. |
| `security-advisories/` | Published advisories. |
| `rollback/` | Recovery guidance tied to a snapshot. |

A promotion publishes repository metadata atomically. Clients always see a coherent package set. Partial upgrades are out of policy.
