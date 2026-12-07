# Repositories

ANVEX publishes pacman repositories. The groups are `anvex-core`, `anvex-desktop`, and `anvex-extra`, described in `packages/manifests/repositories.toml`.

| Path | Contents |
|---|---|
| `upstream/sync/` | Records of Arch package versions ANVEX has synchronized. |
| `upstream/snapshots/` | Immutable candidate snapshots. The directory name is the sha256 of the package set. |
| `stable/`, `testing/`, `rolling/` | Channel pointers. A pointer names one snapshot. It is replaced with one atomic rename. |
| `signing/` | Public development key and signing policy. Private keys are never stored here. |

The first candidate is the package set installed in the ANVEX 0.1.0-dev live image. Its manifest is signed with the development snapshot key. It is not on the stable channel. Stable promotion still requires the testing pointer, a named approval, and the QEMU install and upgrade run described in ADR-009.

Create, check, sign, and promote with `release/promotion/snapshot.py`.
