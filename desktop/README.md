# Desktop

A custom Wayland session written in Rust. The compositor is the critical process. Panel, dock, launcher, quick settings, workspace overview, notifications, and settings are separate processes so one of them can crash without ending the session.

| Path | Process | Language |
|---|---|---|
| `compositor/` | Window management, input, rendering, workspaces | Rust. The Smithay proof modesets one virtio-gpu connector in QEMU, opens libinput, and maps one client. Multi-monitor placement is still unevaluated. |
| `shell/` | Session manager | Rust |
| `panel/` | Top panel and application menu | Rust |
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

The compositor proof lives in `compositor/`. It modesets one connector, reads libinput on that seat, and maps one Wayland client. Smithay remains a candidate: the QEMU renderer was software EGL, and multi-monitor placement is still unevaluated.

Proposed D-Bus names, still unimplemented: `org.anvex.Desktop`, `org.anvex.Compositor`, `org.anvex.Dock`, `org.anvex.Search`, `org.anvex.Settings`, `org.anvex.Control`.

Rendering starts on an accelerated EGL/OpenGL path. A Vulkan backend waits until a benchmark justifies it. Blur and shadows follow the hardware. Weaker machines get opaque surfaces. Reduced motion is honored.
