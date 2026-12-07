# Repositories

ANVEX publishes pacman repositories. The groups are `anvex-core`, `anvex-desktop`, and `anvex-extra`, described in `packages/manifests/repositories.toml`.

| Path | Contents |
|---|---|
| `upstream/sync/` | Records of Arch package versions ANVEX has synchronized. |
| `upstream/snapshots/` | Immutable candidate snapshots. |
| `stable/`, `testing/`, `rolling/` | Channel metadata for promoted snapshots. |
| `signing/` | Signing policy. Private keys are never stored here. |

Snapshot format and atomic promotion are proposed in ADR-008 and ADR-009. Those directories stay empty until that design is implemented.
