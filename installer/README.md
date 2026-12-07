# Installer

The graphical installer is an ANVEX product. It uses Arch's disk and package tools where those tools already do the job, and it previews every destructive disk operation before it runs.

| Path | Contents |
|---|---|
| `engine/` | Install orchestration. |
| `frontend/` | Graphical UI. |
| `partitioning/` | Disk discovery, previews, Btrfs, ext4, and LUKS2. |
| `hardware/` | Firmware, network, and device detection. |
| `profiles/` | Profile selection during install. Reads `distribution/profiles/`. |

The installer is later than the first ISO. Partitioning experiments run against disposable QEMU disks. The backend library is still an open choice; see the open decisions in `docs/ARCHITECTURE.md`.
