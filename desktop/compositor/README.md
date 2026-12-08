# Compositor

Smithay is still a candidate. `anvex-compositor` has two display paths.

The default path follows Smithay's smallvil example, which is MIT licensed. It opens a window on an existing Wayland or X11 display and places the client's toplevel at the origin.

`--kms` is the path Smithay drives itself. It opens the seat with libseat, modesets every connected DRM connector on that GPU, places each output to the right of the previous one, renders with EGL/GLES, and reads libinput devices on that seat. The session starts `anvex-panel` as its own process. The compositor gives that toplevel the width of the first output and a height of 32px, then places the proof client below it. `anvex-panel` paints the dark surface and accent tokens and prints `ANVEX_PANEL_CONFIGURED`. `anvex-proof-client` draws one window and prints `ANVEX_CLIENT_CONFIGURED`. The compositor prints `ANVEX_KMS_READY` for each output, `ANVEX_OUTPUTS` with the count, `ANVEX_INPUT_DEVICE` for each libinput device, `ANVEX_PANEL_MAPPED`, and `ANVEX_WINDOW_MAPPED anvex-proof`.

The QEMU check boots the live ISO with a 1 GiB overlay and runs `anvex-compositor --kms` on a virtio GPU with two scanouts through seatd. A passing run printed:

```text
ANVEX_KMS_READY Virtual-1 1280x800 x=0 driver=virtio_gpu software=yes
ANVEX_KMS_READY Virtual-2 1024x768 x=1280 driver=virtio_gpu software=yes
ANVEX_OUTPUTS 2
ANVEX_INPUT_DEVICE QEMU Virtio Keyboard
ANVEX_PANEL_MAPPED 1280x32 x=0
ANVEX_PANEL_CONFIGURED 1280x32
ANVEX_WINDOW_MAPPED anvex-proof
```

`software=yes` means the EGL renderer was Mesa's software path. Both outputs are heads of one virtio GPU. A hardware accelerated path is still part of the evaluation in DESKTOP-002.

```bash
bash desktop/compositor/build-container.sh
python3 desktop/compositor/qemu-session.py
```

The build runs in an Arch container. The host package set stays unchanged.
