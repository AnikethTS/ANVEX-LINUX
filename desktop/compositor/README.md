# Compositor

Smithay is still a candidate. `anvex-compositor` has two display paths.

The default path follows Smithay's smallvil example, which is MIT licensed. It opens a window on an existing Wayland or X11 display and places the client's toplevel at the origin.

`--kms` is the path Smithay drives itself. It opens the seat with libseat, modesets one connected DRM connector, renders with EGL/GLES, and reads libinput devices on that seat. `anvex-proof-client` draws one window titled for the check and prints `ANVEX_CLIENT_CONFIGURED` after the compositor configures it. The compositor prints `ANVEX_KMS_READY`, `ANVEX_INPUT_DEVICE` for each libinput device, and `ANVEX_WINDOW_MAPPED anvex-proof`.

The QEMU check boots the live ISO with a 1 GiB overlay and runs `anvex-compositor --kms` on the virtio GPU through seatd. A passing run printed:

```text
ANVEX_KMS_READY Virtual-1 1280x800 driver=virtio_gpu software=yes
ANVEX_INPUT_DEVICE QEMU Virtio Keyboard
ANVEX_WINDOW_MAPPED anvex-proof
```

`software=yes` means the EGL renderer was Mesa's software path, not a GPU scanout engine. Multi-monitor placement remains part of the evaluation in DESKTOP-002.

```bash
bash desktop/compositor/build-container.sh
python3 desktop/compositor/qemu-session.py
```

The build runs in an Arch container. The host package set stays unchanged.
