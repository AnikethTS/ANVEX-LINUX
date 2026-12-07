#!/usr/bin/env python3
"""Install ANVEX from the live ISO onto a disposable QEMU disk and boot it.

The disk is a qcow2 file. The installer is only allowed to erase that file.
"""

from __future__ import annotations

import argparse
import os
import socket
import subprocess
import sys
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
    """Read the serial console until marker, printing install progress as it arrives."""
    buf = b""
    shown = 0
    last_note = time.monotonic()
    while time.monotonic() < deadline:
        if marker in buf or b"Failed to install packages" in buf or b"partitions did not appear" in buf:
            _show_new(buf, shown)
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
        if not chunk and sock.fileno() < 0:
            break
    _show_new(buf, shown)
    return buf


def _show_new(buf: bytes, shown: int) -> int:
    window = buf[shown:]
    end = window.rfind(b"\n")
    if end == -1:
        return shown
    for raw in window[: end + 1].splitlines():
        line = raw.decode("utf-8", "replace")
        interesting = (
            "ANVEX_" in line
            or "error:" in line.lower()
            or "warning:" in line.lower()
            or "downloading" in line.lower()
            or "installing" in line.lower()
            or line.startswith("::")
            or "Packages (" in line
        )
        if interesting:
            print(line, flush=True)
    return shown + end + 1


def machine(serial_path: str, extra: list[str]) -> list[str]:
    return [
        "qemu-system-x86_64",
        "-machine", "q35,accel=kvm:tcg",
        "-cpu", "max",
        "-m", "2048",
        "-smp", "2",
        "-display", "none",
        "-serial", f"unix:{serial_path},server=on,wait=off",
        "-monitor", "none",
        "-netdev", "user,id=net0",
        "-device", "virtio-net-pci,netdev=net0",
        "-device", "virtio-rng-pci",
        *extra,
    ]


def start_qemu(args: list[str], serial_path: str) -> tuple[subprocess.Popen, socket.socket]:
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    sock = connect_serial(serial_path, 20)
    return proc, sock


def stop(proc: subprocess.Popen) -> None:
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=20)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=10)


def main() -> None:
    parser = argparse.ArgumentParser(description="Install ANVEX onto a disposable QEMU disk and boot it.")
    parser.add_argument("iso", type=Path)
    parser.add_argument("--disk", type=Path, default=Path("iso/out/anvex-installed.qcow2"))
    args = parser.parse_args()
    if not args.iso.is_file():
        raise SystemExit(f"ISO not found: {args.iso}")

    cache = (args.iso.parent / "pkg-cache").resolve()
    prepare_package_cache(cache)

    print("creating the disposable disk", flush=True)
    args.disk.parent.mkdir(parents=True, exist_ok=True)
    if args.disk.exists():
        args.disk.unlink()
    subprocess.run(["qemu-img", "create", "-f", "qcow2", str(args.disk), "16G"], check=True)

    serial_dir = tempfile.mkdtemp(prefix="anvex-install-")
    install_serial = str(Path(serial_dir) / "serial.sock")
    install_args = machine(install_serial, [
        "-drive", f"file={args.disk},if=virtio,format=qcow2",
        "-cdrom", str(args.iso),
        "-boot", "d",
        "-fsdev", f"local,id=pkgfs,path={cache},security_model=none",
        "-device", "virtio-9p-pci,fsdev=pkgfs,mount_tag=pkgcache",
    ])
    print("booting the live ISO", flush=True)
    proc, sock = start_qemu(install_args, install_serial)
    try:
        started = time.monotonic()
        ready = read_until(sock, b"ANVEX_LIVE_READY", started + 180)
        if b"ANVEX_LIVE_READY" not in ready:
            raise SystemExit("live image did not become ready")
        if b"[root@anvex" not in ready:
            ready += read_until(sock, b"[root@anvex", time.monotonic() + 20)
        sock.sendall(b"stty -echo\n")
        time.sleep(0.5)
        sock.sendall(
            b"modprobe 9pnet_virtio 2>/dev/null || true; "
            b"mkdir -p /var/cache/pacman/pkg; "
            b"if mount -t 9p -o trans=virtio,version=9p2000.L,msize=512000 pkgcache /var/cache/pacman/pkg; then "
            b"echo ANVEX_PKG_CACHE local; else echo ANVEX_PKG_CACHE network; fi; "
            b"if [[ ! -f /etc/pacman.d/gnupg/trustdb.gpg ]]; then "
            b"echo ANVEX_INSTALL_STAGE keyring; pacman-key --init; pacman-key --populate archlinux; fi; "
            b"anvex-install --disk /dev/vda --confirm --test-autologin\n"
        )
        installed = read_until(sock, b"ANVEX_INSTALL_DONE", time.monotonic() + 1200)
        text = installed.decode("utf-8", "replace")
        if "ANVEX_INSTALL_DONE" not in text:
            raise SystemExit("install did not finish\n" + text[-4000:])
        print(text[text.rfind("ANVEX_INSTALL_DONE"):].splitlines()[0])
    finally:
        sock.close()
        stop(proc)
        Path(install_serial).unlink(missing_ok=True)

    boot_serial = str(Path(serial_dir) / "boot.sock")
    code = "/usr/share/edk2/ovmf/OVMF_CODE.fd"
    vars_src = "/usr/share/edk2/ovmf/OVMF_VARS.fd"
    vars_path = Path(serial_dir) / "vars.fd"
    vars_path.write_bytes(Path(vars_src).read_bytes())
    boot_args = machine(boot_serial, [
        "-drive", f"if=pflash,format=raw,readonly=on,file={code}",
        "-drive", f"if=pflash,format=raw,file={vars_path}",
        "-drive", f"file={args.disk},format=qcow2,if=none,id=disk",
        "-device", "virtio-blk-pci,drive=disk",
    ])
    proc, sock = start_qemu(boot_args, boot_serial)
    try:
        booted = read_until(sock, b"ANVEX_INSTALLED_READY", time.monotonic() + 240)
        if b"ANVEX_INSTALLED_READY" not in booted:
            text = booted.decode("utf-8", "replace")
            raise SystemExit("installed disk did not boot\n" + text[-4000:])
        # The ready line is printed before findmnt and the subvolume list.
        if b"@snapshots/install" not in booted:
            booted += read_until(sock, b"@snapshots/install", time.monotonic() + 20)
        text = booted.decode("utf-8", "replace")
        root_line = ""
        for line in text.splitlines():
            if "ANVEX_ROOT" in line:
                root_line = line
        if "btrfs" not in root_line:
            raise SystemExit("installed root is not btrfs\n" + text[-2000:])
        if "@snapshots/install" not in text and "snapshots/install" not in text:
            raise SystemExit("install snapshot is missing\n" + text[-2000:])
        print("installed boot passed")
        print(f"disk: {args.disk}")
    finally:
        sock.close()
        stop(proc)


def prepare_package_cache(cache: Path) -> None:
    """Download the installed system once, on the host, so pacstrap does not fetch it inside QEMU."""
    cache.mkdir(parents=True, exist_ok=True)
    if any(cache.glob("linux-lts-*.pkg.tar.zst")) and any(cache.glob("filesystem-*.pkg.tar.zst")):
        print(f"using package cache {cache}", flush=True)
    else:
        print(f"downloading base and linux-lts into {cache}", flush=True)
        subprocess.run(
            [
                "sudo", "-n", "podman", "run", "--rm", "--network=host",
                "-v", f"{cache.resolve()}:/cache:z",
                "docker.io/library/archlinux:latest",
                "bash", "-euo", "pipefail", "-c",
                "pacman -Sy --noconfirm && "
                "mkdir -p /empty/var/lib/pacman && "
                "pacman --noconfirm --root /empty --dbpath /empty/var/lib/pacman --cachedir /cache "
                "-Syw base linux-lts btrfs-progs dosfstools",
            ],
            check=True,
        )
    subprocess.run(["sudo", "-n", "chown", "-R", f"{os.getuid()}:{os.getgid()}", str(cache)], check=True)


if __name__ == "__main__":
    main()
