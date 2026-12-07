# Installer

The graphical installer comes later. The engine in `engine/anvex-install` can already install a bootable system onto one whole disk.

It prints the partition plan and writes nothing unless `--confirm` is present. It refuses the live CD. The layout is a GPT disk with a FAT32 EFI system partition and a btrfs root. Subvolumes are `@`, `@home`, and `@snapshots`. The bootloader is systemd-boot and the kernel is linux-lts. After the files are in place it creates a read-only snapshot, `@snapshots/install`.

`--test-autologin` is only for the disposable QEMU check. It logs in on the serial console so the boot can be observed.

```bash
bash tests/installer/test_guard.sh
python3 installer/qemu-install.py iso/out/anvex-linux-0.1.0-dev-x86_64.iso
```

The QEMU command creates `iso/out/anvex-installed.qcow2`, installs from the live ISO, then boots that disk with UEFI. It does not touch a physical disk. The first run downloads `base` and `linux-lts` into `iso/out/pkg-cache` and prints each stage. Later runs reuse that cache.
