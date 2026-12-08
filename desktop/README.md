# Desktop

A custom Wayland session written in Rust. The compositor is the critical process. Panel, dock, launcher, quick settings, workspace overview, notifications, and settings are separate processes so one of them can crash without ending the session.

| Path | Process | Language |
|---|---|---|
| `compositor/` | Window management, input, rendering, workspaces | Rust. The Smithay proof modesets two virtio-gpu connectors side by side in QEMU, opens libinput, and maps the panel and one client. |
| `shell/` | Session manager | Rust |
| `panel/` | Top panel and application menu | Rust. The proof process spans the first output and paints the dark surface and accent tokens. The application menu is still open. |
| `dock/` | Pinned and running applications | Rust |
| `launcher/` | Search, files, settings, calculator, commands | Rust |
| `workspace-overview/` | Window thumbnails and workspace management | Rust |
| `control-center/` | Quick settings | Rust |
| `notifications/` | Notification presentation and history | Rust |
| `settings/` | System configuration | Rust, with Qt/C++ only where a prototype justifies it |
| `applications/` | First-party apps, including Files | Rust or Qt/C++ |
| `shared/` | Common library code once a crate exists | Rust |
| `themes/` | Design tokens | `tokens.toml` |
| `services/` | systemd user units and D-Bus interface notes | — |
| `tests/` | Desktop tests | — |

The compositor proof lives in `compositor/`. It modesets two connectors on one GPU, places the second to the right of the first, reads libinput on that seat, and maps the panel plus one Wayland client. The panel is its own process under `panel/`. Smithay remains a candidate: the QEMU renderer was software EGL. Layer-shell is not implemented, so the panel is an xdg toplevel.

Proposed D-Bus names, still unimplemented: `org.anvex.Desktop`, `org.anvex.Compositor`, `org.anvex.Dock`, `org.anvex.Search`, `org.anvex.Settings`, `org.anvex.Control`.

Rendering starts on an accelerated EGL/OpenGL path. A Vulkan backend waits until a benchmark justifies it. Blur and shadows follow the hardware. Weaker machines get opaque surfaces. Reduced motion is honored.
