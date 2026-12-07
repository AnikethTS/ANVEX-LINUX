#!/usr/bin/env python3
"""Measure live-image boot time, idle CPU, and memory in QEMU.

See METHOD.md. Example:

    python3 tests/performance/measure.py iso/out/anvex-linux-0.1.0-dev-x86_64.iso
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import socket
import statistics
import subprocess
import tempfile
import time
from pathlib import Path

GUEST_SAMPLE = r"""
read -r _ u1 n1 s1 i1 w1 q1 f1 st1 _ < /proc/stat
sleep 10
read -r _ u2 n2 s2 i2 w2 q2 f2 st2 _ < /proc/stat
dt=$((u2 + n2 + s2 + i2 + w2 + q2 + f2 + st2 - u1 - n1 - s1 - i1 - w1 - q1 - f1 - st1))
di=$((i2 - i1))
dw=$((w2 - w1))
echo "ANVEX_PERF cpu_total=$dt cpu_idle=$di cpu_iowait=$dw"
echo "ANVEX_PERF kernel=$(uname -r)"
echo "ANVEX_PERF virt=$(systemd-detect-virt 2>/dev/null || echo none)"
while read -r key val _; do
    case "$key" in
        MemTotal:|MemAvailable:|MemFree:|Buffers:|Cached:|Slab:)
            echo "ANVEX_PERF mem_${key%:}=$val"
            ;;
    esac
done < /proc/meminfo
systemd-analyze | while IFS= read -r line; do
    printf 'ANVEX_PERF analyze %s\n' "$line"
done
echo "ANVEX_PERF_$(printf DONE)"
"""


def host_facts() -> dict:
    os_release = {}
    release = Path("/etc/os-release")
    if release.exists():
        for line in release.read_text().splitlines():
            if "=" not in line:
                continue
            key, value = line.split("=", 1)
            os_release[key] = value.strip().strip('"')
    cpu = "unknown"
    for line in Path("/proc/cpuinfo").read_text().splitlines():
        if line.startswith("model name"):
            cpu = line.split(":", 1)[1].strip()
            break
    qemu = subprocess.check_output(["qemu-system-x86_64", "--version"], text=True).splitlines()[0].strip()
    return {
        "os": os_release.get("PRETTY_NAME", platform.platform()),
        "kernel": platform.release(),
        "cpu": cpu,
        "qemu": qemu,
        "kvm": Path("/dev/kvm").exists(),
    }


def percentile_summary(values: list[float]) -> dict:
    ordered = sorted(values)
    return {
        "trials": len(ordered),
        "min": ordered[0],
        "median": statistics.median(ordered),
        "max": ordered[-1],
    }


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
    while time.monotonic() < deadline:
        if marker in buf:
            return buf
        try:
            chunk = sock.recv(65536)
        except socket.timeout:
            continue
        if not chunk:
            break
        buf += chunk
    return buf


def parse_sample(text: str) -> dict:
    sample: dict = {"analyze": []}
    for line in text.splitlines():
        if "ANVEX_PERF " not in line:
            continue
        payload = line.split("ANVEX_PERF ", 1)[1].strip()
        if payload.startswith("analyze "):
            sample["analyze"].append(payload.removeprefix("analyze ").strip())
            continue
        for token in payload.split():
            if "=" not in token:
                continue
            key, value = token.split("=", 1)
            sample[key] = value
    return sample


def parse_analyze(lines: list[str]) -> dict:
    parsed: dict = {"raw": lines}
    for line in lines:
        if not line.startswith("Startup finished"):
            continue
        parsed["startup"] = line
        for number, unit, label in re.findall(r"([\d.]+)\s*(ms|s)\s+\(([^)]+)\)", line):
            seconds = float(number) / 1000 if unit == "ms" else float(number)
            parsed[label] = round(seconds, 3)
        total = re.search(r"=\s*([\d.]+)\s*(ms|s)", line)
        if total:
            number, unit = total.groups()
            parsed["total"] = round(float(number) / 1000 if unit == "ms" else float(number), 3)
    return parsed


def run_trial(iso: Path, mode: str, settle_s: int, index: int) -> dict:
    serial_dir = tempfile.mkdtemp(prefix="anvex-perf-")
    serial_path = str(Path(serial_dir) / "serial.sock")
    args = [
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
        "-cdrom", str(iso),
        "-boot", "d",
        "-no-reboot",
    ]
    vars_path = None
    if mode == "uefi":
        code = "/usr/share/edk2/ovmf/OVMF_CODE.fd"
        vars_src = "/usr/share/edk2/ovmf/OVMF_VARS.fd"
        if not Path(code).exists() or not Path(vars_src).exists():
            raise SystemExit("OVMF firmware was not found under /usr/share/edk2/ovmf.")
        vars_file = tempfile.NamedTemporaryFile(prefix="anvex-ovmf-", delete=False)
        vars_path = vars_file.name
        vars_file.close()
        Path(vars_path).write_bytes(Path(vars_src).read_bytes())
        args.extend([
            "-drive", f"if=pflash,format=raw,readonly=on,file={code}",
            "-drive", f"if=pflash,format=raw,file={vars_path}",
        ])
    elif mode != "bios":
        raise SystemExit("mode must be bios or uefi")

    limit = 240 if mode == "uefi" else 180
    started = time.monotonic()
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    sock = None
    try:
        sock = connect_serial(serial_path, 15)
        ready_buf = read_until(sock, b"ANVEX_LIVE_READY", started + limit)
        if b"ANVEX_LIVE_READY" not in ready_buf:
            err = proc.stderr.read().decode("utf-8", "replace") if proc.stderr else ""
            raise RuntimeError(
                f"trial {index} did not reach ANVEX_LIVE_READY\n{err}\n{ready_buf[-2000:].decode('utf-8', 'replace')}"
            )
        ready_s = round(time.monotonic() - started, 3)
        if b"[root@anvex" not in ready_buf:
            ready_buf += read_until(sock, b"[root@anvex", time.monotonic() + 20)
        script = GUEST_SAMPLE.replace("sleep 10", f"sleep {settle_s}")
        sock.sendall(b"stty -echo\n")
        time.sleep(0.5)
        sock.sendall(script.encode() + b"\n")
        sample_buf = read_until(sock, b"ANVEX_PERF_DONE", time.monotonic() + settle_s + 60)
        text = sample_buf.decode("utf-8", "replace")
        if "ANVEX_PERF_DONE" not in text:
            raise RuntimeError(f"trial {index} did not finish the guest sample\n{text[-2000:]}")
        sample = parse_sample(text)
        if "cpu_total" not in sample:
            raise RuntimeError(f"trial {index} sample was incomplete\n{text[-3000:]}")
        total = int(sample["cpu_total"])
        idle = int(sample["cpu_idle"])
        iowait = int(sample["cpu_iowait"])
        mem_total = int(sample["mem_MemTotal"])
        mem_available = int(sample["mem_MemAvailable"])
        return {
            "trial": index,
            "firmware": mode,
            "host_to_ready_s": ready_s,
            "kernel": sample.get("kernel"),
            "virt": sample.get("virt"),
            "cpu_idle_pct": round(idle / total * 100, 2),
            "cpu_iowait_pct": round(iowait / total * 100, 2),
            "cpu_busy_pct": round((total - idle - iowait) / total * 100, 2),
            "mem_total_kib": mem_total,
            "mem_available_kib": mem_available,
            "mem_used_kib": mem_total - mem_available,
            "systemd_analyze": parse_analyze(sample.get("analyze", [])),
        }
    finally:
        if sock is not None:
            sock.close()
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=10)
        if vars_path:
            Path(vars_path).unlink(missing_ok=True)
        Path(serial_path).unlink(missing_ok=True)
        os.rmdir(serial_dir)


def main() -> None:
    parser = argparse.ArgumentParser(description="Measure the ANVEX live image in QEMU.")
    parser.add_argument("iso", type=Path)
    parser.add_argument("--mode", choices=("uefi", "bios"), default="uefi")
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--settle", type=int, default=10)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.trials < 1:
        raise SystemExit("run at least 1 trial")
    if not args.iso.is_file():
        raise SystemExit(f"ISO not found: {args.iso}")

    trials = [run_trial(args.iso.resolve(), args.mode, args.settle, i) for i in range(1, args.trials + 1)]
    report = {
        "measured_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "iso": args.iso.name,
        "method": "tests/performance/METHOD.md",
        "firmware": args.mode,
        "settle_s": args.settle,
        "qemu": {
            "machine": "q35",
            "memory_mib": 2048,
            "smp": 2,
            "accel": "kvm:tcg",
            "nic": "virtio-net-pci",
            "network": "user",
        },
        "host": host_facts(),
        "not_measured": [
            "login-to-usable-desktop",
            "application launch",
            "input latency",
            "frame pacing",
            "disk throughput",
            "battery",
            "thermals",
        ],
        "trials": trials,
        "summary": {
            "host_to_ready_s": percentile_summary([t["host_to_ready_s"] for t in trials]),
            "cpu_busy_pct": percentile_summary([t["cpu_busy_pct"] for t in trials]),
            "mem_used_kib": percentile_summary([t["mem_used_kib"] for t in trials]),
        },
    }
    userspace = [t["systemd_analyze"].get("userspace") for t in trials if "userspace" in t["systemd_analyze"]]
    kernel = [t["systemd_analyze"].get("kernel") for t in trials if "kernel" in t["systemd_analyze"]]
    if userspace:
        report["summary"]["userspace_s"] = percentile_summary(userspace)
    if kernel:
        report["summary"]["kernel_s"] = percentile_summary(kernel)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report["summary"], indent=2))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
