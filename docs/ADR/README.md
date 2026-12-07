# Architecture Decision Records

Accepted records are the baseline. Proposed records still need a prototype or an explicit acceptance before implementation depends on them. The December 2026 blueprint is the source of these decisions; later ADRs supersede it where they say so.

| ID | Title | Status |
|---|---|---|
| [ADR-001](ADR-001-arch-linux-foundation.md) | Arch Linux is the permanent upstream foundation | Accepted |
| [ADR-002](ADR-002-pacman-makepkg.md) | pacman and makepkg are the package tools | Accepted |
| [ADR-003](ADR-003-signed-repositories.md) | ANVEX publishes signed package repositories | Accepted |
| [ADR-004](ADR-004-rust-wayland-desktop.md) | Custom Wayland desktop in Rust, with selected C++ | Accepted |
| [ADR-005](ADR-005-archiso.md) | archiso builds the first ISO | Accepted |
| [ADR-006](ADR-006-stable-and-rolling.md) | Stable is the default edition; Rolling is optional | Accepted |
| [ADR-007](ADR-007-six-month-releases.md) | Six-month feature releases with security updates between them | Accepted |
| [ADR-008](ADR-008-versioned-snapshots.md) | Coherent versioned repository snapshots | Proposed |
| [ADR-009](ADR-009-snapshot-promotion.md) | Promote tested snapshots from testing to stable | Proposed |
| [ADR-010](ADR-010-btrfs-recovery.md) | Btrfs snapshots inside a complete recovery design | Proposed |
| [DESKTOP-001](DESKTOP-001-custom-wayland-desktop.md) | Custom Wayland desktop | Accepted |
| [DESKTOP-002](DESKTOP-002-smithay.md) | Investigate Smithay for the compositor | Evaluation required |
| [DESKTOP-003](DESKTOP-003-rust-first.md) | Rust-first desktop implementation | Accepted |
| [DESKTOP-004](DESKTOP-004-process-separation.md) | Separate desktop processes | Accepted |
| [DESKTOP-005](DESKTOP-005-design-tokens.md) | Centralized design tokens | Accepted |
| [DESKTOP-006](DESKTOP-006-dark-default.md) | Dark mode default, light mode supported | Accepted |
| [DESKTOP-007](DESKTOP-007-adaptive-effects.md) | Hardware-adaptive graphical effects | Accepted |
| [DESKTOP-008](DESKTOP-008-accessibility.md) | Accessibility and reduced motion | Accepted |

## Adding a record

1. Take the next free `ADR-` number, or the next `DESKTOP-` number for a desktop-only decision.
2. Set the status to `Proposed` until the approach has been tried.
3. Link the record from this index.
4. Point `docs/ARCHITECTURE.md` at it if the baseline changes.
