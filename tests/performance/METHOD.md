# Performance method

This harness measures the ANVEX live image. It does not measure the desktop, because that session does not exist yet. Launch time, input latency, frame pacing, battery, and thermals are recorded as not measured.

Numbers from this harness are comparable only when the machine, firmware, QEMU version, memory, CPU count, and ISO are the same. A result from one computer is not a result for another.

## What one trial does

1. Start QEMU with KVM when `/dev/kvm` is present, otherwise TCG. The machine is `q35`, 2048 MiB RAM, 2 vCPUs, a virtio NIC on user networking, and the ISO as a CD-ROM.
2. UEFI trials use the host OVMF firmware and a fresh variable store. BIOS trials use the ISO's syslinux menu.
3. Record host time from process start until the serial console prints `ANVEX_LIVE_READY`. That span includes the boot menu. The UEFI menu waits 15 seconds. The BIOS menu waits 3 seconds.
4. On the guest shell, wait 10 seconds and sample `/proc/stat` across that window. Idle is the `idle` column. I/O wait is `iowait`. Busy is the remainder of the CPU total.
5. Read `MemTotal` and `MemAvailable` from `/proc/meminfo` at the end of that window. Used memory is total minus available.
6. Record the `systemd-analyze` line. That split is kernel and userspace inside the guest. It does not include the boot menu.

Each published result contains every trial. The summary is the minimum, median, and maximum. A single best run is not the result.

## Guest workload during the sample

The live image is running systemd, systemd-networkd, systemd-resolved, OpenSSH, and cloud-init. Their CPU time is part of the idle sample. This is the live image baseline, not an installed desktop.

## Comparisons

The same script can boot another ISO only after that image prints `ANVEX_LIVE_READY` or the script is pointed at a different ready marker. Arch, Fedora, CachyOS, and Ubuntu comparisons wait until those images are measured here with this method.
