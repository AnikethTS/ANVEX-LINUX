# System

Boot, security, networking, and recovery design for the installed system.

| Path | Baseline |
|---|---|
| `boot/` | UEFI, systemd-boot, dracut, Linux LTS. An optional newer kernel is undecided. |
| `security/` | Signature verification, LUKS2, and the future Secure Boot model. |
| `networking/` | NetworkManager over D-Bus. |
| `recovery/` | Btrfs subvolumes, package database, boot entries, and the EFI system partition as one recovery story. ADR-010 is still proposed. |

Audio on the desktop is PipeWire. Service management is systemd, including user services for desktop components.
