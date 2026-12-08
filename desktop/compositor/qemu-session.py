#!/usr/bin/env python3
"""Boot the live ISO in QEMU and require the compositor to map the panel and the proof client."""

from __future__ import annotations

import os
import re
import socket
import subprocess
import tempfile
import time
from pathlib import Path


def connect_serial(path: str, timeout: float) -> socket.socket:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if os.path.exists(path):
            sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            try:
                sock.connect(path)
            except ConnectionRefusedError:
                sock.close()
                time.sleep(0.05)
                continue
            sock.settimeout(1.0)
            return sock
        time.sleep(0.05)
    raise TimeoutError(f"serial socket did not appear: {path}")


def read_until(sock: socket.socket, marker: bytes, deadline: float) -> bytes:
    buf = b""
    shown = 0
    last_note = time.monotonic()
    while time.monotonic() < deadline:
        if marker in buf:
            _show_new(buf, shown)
            _show_tail(buf, shown)
            return buf
        try:
            chunk = sock.recv(65536)
        except socket.timeout:
            chunk = b""
        if chunk:
            buf += chunk
            shown = _show_new(buf, shown)
            last_note = time.monotonic()
        elif time.monotonic() - last_note >= 15:
            print("still working; waiting for the guest", flush=True)
            last_note = time.monotonic()
    _show_new(buf, shown)
    return buf


def _show_tail(buf: bytes, shown: int) -> None:
    line = buf[shown:].decode("utf-8", "replace").strip()
    if line and ("ANVEX_" in line or line.startswith("::") or "error" in line.lower()):
        print(line, flush=True)


def _show_new(buf: bytes, shown: int) -> int:
    window = buf[shown:]
    end = window.rfind(b"\n")
    if end == -1:
        return shown
    for raw in window[: end + 1].splitlines():
        line = raw.decode("utf-8", "replace")
        if "ANVEX_" in line or line.startswith("::") or "error" in line.lower():
            print(line, flush=True)
    return shown + end + 1


def extract_boot(iso: Path, dest: Path) -> tuple[Path, Path, str]:
    """Take the live kernel and add room for packages on top of the read-only image."""
    cfg = dest / "syslinux-linux.cfg"
    kernel = dest / "vmlinuz-linux"
    initrd = dest / "initramfs-linux.img"
    subprocess.run(
        ["xorriso", "-osirrox", "on", "-indev", str(iso), "-extract", "/boot/syslinux/syslinux-linux.cfg", str(cfg)],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    text = cfg.read_text()
    append = ""
    for line in text.splitlines():
        if line.startswith("APPEND "):
            append = line[len("APPEND "):].strip()
        if line.startswith("LINUX "):
            linux = line.split(maxsplit=1)[1]
        if line.startswith("INITRD "):
            initramfs = line.split(maxsplit=1)[1]
    if "cow_spacesize=" not in append:
        append += " cow_spacesize=1G"
    subprocess.run(
        ["xorriso", "-osirrox", "on", "-indev", str(iso), "-extract", linux, str(kernel), "-extract", initramfs, str(initrd)],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    return kernel, initrd, append


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    iso = root / "iso/out/anvex-linux-0.1.0-dev-x86_64.iso"
    release = root / "desktop/compositor/target/release"
    compositor = release / "anvex-compositor"
    client = release / "anvex-proof-client"
    if not iso.is_file():
        raise SystemExit(f"ISO not found: {iso}")
    if not compositor.is_file() or not client.is_file():
        raise SystemExit("build the compositor first: bash desktop/compositor/build-container.sh")

    serial_dir = Path(tempfile.mkdtemp(prefix="anvex-compositor-"))
    kernel, initrd, append = extract_boot(iso, serial_dir)
    serial = str(serial_dir / "serial.sock")
    args = [
        "qemu-system-x86_64",
        "-machine", "q35,accel=kvm:tcg",
        "-cpu", "max",
        "-m", "4096",
        "-smp", "2",
        "-display", "none",
        "-vga", "none",
        "-device",
        '{"driver":"virtio-gpu-pci","max_outputs":2,"outputs":[{"name":"left","xres":1280,"yres":800},{"name":"right","xres":1024,"yres":768}]}',
        "-device", "virtio-rng-pci",
        "-device", "virtio-keyboard-pci",
        "-device", "virtio-mouse-pci",
        "-serial", f"unix:{serial},server=on,wait=off",
        "-monitor", "none",
        "-netdev", "user,id=net0",
        "-device", "virtio-net-pci,netdev=net0",
        "-kernel", str(kernel),
        "-initrd", str(initrd),
        "-append", append,
        "-cdrom", str(iso),
        "-fsdev", f"local,id=comp,path={root / 'desktop/compositor'},security_model=none,readonly=on",
        "-device", "virtio-9p-pci,fsdev=comp,mount_tag=compositor",
    ]
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    sock = connect_serial(serial, 20)
    try:
        ready = read_until(sock, b"ANVEX_LIVE_READY", time.monotonic() + 180)
        if b"ANVEX_LIVE_READY" not in ready:
            raise SystemExit("live image did not become ready")
        if b"[root@anvex" not in ready:
            ready += read_until(sock, b"[root@anvex", time.monotonic() + 20)
        sock.sendall(b"stty -echo\n")
        time.sleep(0.5)
        sock.sendall(
            b"mkdir -p /mnt/anvex; "
            b"modprobe 9pnet_virtio 2>/dev/null || true; "
            b"mount -t 9p -o trans=virtio,version=9p2000.L,msize=512000,ro compositor /mnt/anvex; "
            b"bash /mnt/anvex/guest-session.sh\n"
        )
        mapped = read_until(sock, b"ANVEX_WINDOW_MAPPED anvex-proof", time.monotonic() + 900)
        text = mapped.decode("utf-8", "replace")
        if "ANVEX_WINDOW_MAPPED anvex-proof" not in text:
            raise SystemExit("compositor did not map a window\n" + text[-4000:])
        for marker in (
            b"ANVEX_OUTPUTS 2",
            b"ANVEX_INPUT_DEVICE",
            b"ANVEX_CLIENT_CONFIGURED 256x256",
            b"ANVEX_PANEL_MAPPED",
            b"ANVEX_PANEL_CONFIGURED",
            b"ANVEX_PANEL_THEME",
        ):
            if marker not in mapped:
                mapped += read_until(sock, marker, time.monotonic() + 30)
        text = mapped.decode("utf-8", "replace")
        missing = [
            marker
            for marker in (
                "ANVEX_OUTPUTS 2",
                "ANVEX_INPUT_DEVICE",
                "ANVEX_CLIENT_CONFIGURED 256x256",
                "ANVEX_PANEL_MAPPED",
                "ANVEX_PANEL_CONFIGURED",
                "ANVEX_PANEL_THEME surface=#1B1F27 accent=#438BFF",
            )
            if marker not in text
        ]
        panel_mapped = re.search(r"ANVEX_PANEL_MAPPED (\d+x32) x=0", text)
        panel_configured = re.search(r"ANVEX_PANEL_CONFIGURED (\d+x32)", text)
        if panel_mapped is None or panel_configured is None or panel_mapped.group(1) != panel_configured.group(1):
            missing.append("panel size")
        origins = []
        for line in text.splitlines():
            if "ANVEX_KMS_READY" not in line:
                continue
            origin = next((part.split("=", 1)[1] for part in line.split() if part.startswith("x=")), None)
            origins.append(origin)
        if missing or origins.count("0") != 1 or len(origins) < 2:
            raise SystemExit(
                "compositor session missed a second output "
                + ", ".join(missing)
                + f" origins={origins}\n"
                + text[-4000:]
            )
        print("compositor session passed")
    finally:
        sock.close()
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=20)
            except subprocess.TimeoutExpired:
                proc.kill()


if __name__ == "__main__":
    main()
