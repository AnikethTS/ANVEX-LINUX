# Release

Promotion from a tested snapshot to a channel, plus the human-facing records around that promotion.

| Path | Contents |
|---|---|
| `manifests/` | Signed manifests for promoted snapshots. |
| `promotion/` | Promotion tooling and approval records. |
| `changelogs/` | Release notes. |
| `security-advisories/` | Published advisories. |
| `rollback/` | Recovery guidance tied to a snapshot. |

A promotion publishes repository metadata atomically. Clients always see a coherent package set. Partial upgrades are out of policy.
