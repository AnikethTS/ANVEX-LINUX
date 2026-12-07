# ISO

ANVEX 0.1 — First Boot is a branded Arch live image. It boots in QEMU, brings up Ethernet with systemd-networkd, detects the hypervisor, and opens a root shell. The custom desktop and the installer are later milestones.

The profile is `archiso/profiles/anvex/`, written for archiso 92. It follows that release's baseline profile: BIOS via syslinux, UEFI via GRUB, and an erofs root. The installed system still uses systemd-boot and linux-lts. Those apply when the installer exists. The live kernel is Arch's current `linux` package, which is the kernel this archiso release boots.

## Build

The build runs in a disposable Arch container and does not install packages on the workstation. pacstrap mounts `/sys` in that container, which rootless podman cannot do here, so the script uses `sudo`.

```bash
bash iso/build-container.sh
```

The image is written to `iso/out/anvex-linux-*.iso`. `iso/work/` and `iso/out/` are build output and are not committed.

## Boot check

```bash
bash iso/boot-qemu.sh iso/out/anvex-linux-*.iso bios
bash iso/boot-qemu.sh iso/out/anvex-linux-*.iso uefi
```

The script waits until the live shell runs `anvex-live-info`. A passing boot prints `id: anvex`, `virt: kvm` or `virt: qemu`, a QEMU user-network address, and `ANVEX_LIVE_READY`.

UEFI firmware on this workstation is `/usr/share/edk2/ovmf/OVMF_CODE.fd`. Inside an Arch guest the usual path is `/usr/share/edk2/x64/OVMF_CODE.4m.fd`; point the script at that file if you boot there.

## Live system

- Hostname `anvex`, `/etc/os-release` ID `anvex`.
- Root has an empty password, and tty1 plus the serial console log in automatically. This matches a live image and is not an installed-system default.
- Ethernet uses DHCP through systemd-networkd. NetworkManager is the installed-system network service and is not on this image.
- `qemu-guest-agent`, Hyper-V integration, open-vm-tools, and the VirtualBox guest utilities are installed so virtual hardware has its drivers.
- `anvex-live-info` prints the version, kernel, hypervisor, addresses, and block devices.
