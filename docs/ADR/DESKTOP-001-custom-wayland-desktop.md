# DESKTOP-001: Custom Wayland desktop

- Status: Accepted
- Date: 2026-12-08

## Context

ANVEX's product difference includes the session itself: how it looks, how fast it responds, and how the pieces fit together.

## Decision

ANVEX ships a custom Wayland desktop. The locked direction is a polished, macOS-inspired layout built from ANVEX's own surfaces and icons: translucent glass where the hardware can afford it, a top panel, a floating dock, a workspace overview, and fluid animation.

The panel carries the application menu on the left and network, Bluetooth, audio, battery, clock, and quick settings on the right. The dock shows pinned and running applications. The overview shows window thumbnails and workspace management. Quick settings and notifications are first-party surfaces.

ANVEX borrows interaction principles. It does not copy another vendor's assets, icons, layouts, or branding.

## Consequences

- Shell components are listed in `desktop/README.md`.
- Visual constants live in `desktop/themes/tokens.toml` (DESKTOP-005).
- First-party apps on the roadmap are Search, Control, Settings, Notifications, and Files.
