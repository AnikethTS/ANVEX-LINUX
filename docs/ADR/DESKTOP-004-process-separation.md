# DESKTOP-004: Separate desktop processes

- Status: Accepted
- Date: 2026-12-08

## Context

A shell widget is not as critical as the compositor. If the dock or the panel shares the compositor's process, a bug in either ends the session.

## Decision

The compositor is its own process and owns window management, input, rendering, and workspaces. Panel, dock, launcher, quick settings, workspace overview, notifications, and settings are separate processes.

systemd user services manage component lifecycle. System services are reached over D-Bus. Desktop state and commands use versioned ANVEX D-Bus APIs. Audio uses PipeWire. Networking uses NetworkManager's D-Bus API. Notifications use the freedesktop notification protocol.

Proposed bus names, not yet implemented:

- `org.anvex.Desktop`
- `org.anvex.Compositor`
- `org.anvex.Dock`
- `org.anvex.Search`
- `org.anvex.Settings`
- `org.anvex.Control`

## Consequences

- Interfaces are documented and versioned before clients depend on them.
- D-Bus inputs are validated. Each privileged operation has an explicit authorization check.
- Desktop applications run as the user. Root is reserved for narrow system services.
- The launcher and settings services do not grow an unrestricted command-execution API.
