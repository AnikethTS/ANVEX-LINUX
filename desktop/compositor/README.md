# Compositor

Smithay is still a candidate. This crate is the first proof: a nested compositor that accepts a Wayland client and maps its window.

`anvex-compositor` follows the structure of Smithay's smallvil example, which is MIT licensed. It opens a window on an existing Wayland or X11 display, creates its own `WAYLAND_DISPLAY`, and places the client's toplevel at the origin. `anvex-proof-client` draws one window titled for the check and prints `ANVEX_CLIENT_CONFIGURED` after the compositor configures it. The compositor prints `ANVEX_WINDOW_MAPPED anvex-proof`.

The QEMU check boots the live ISO with a 1 GiB overlay, starts Weston 15 on the virtio GPU, and runs this compositor inside that session. Weston owns DRM/KMS. This process maps the proof client's window and prints `ANVEX_WINDOW_MAPPED anvex-proof`. The guest renderer in that run was Mesa llvmpipe. Smithay is not driving DRM/KMS itself yet. libinput on the hardware seat, a GLES scanout path owned by this process, and multi-monitor placement remain part of the evaluation in DESKTOP-002.

```bash
bash desktop/compositor/build-container.sh
python3 desktop/compositor/qemu-session.py
```

The build runs in an Arch container. The host package set stays unchanged.
