# Development

The git checkout can live on any workstation. Package builds, ISO builds, partitioning, and boot tests run inside a disposable Arch Linux virtual machine. This repository does not install packages or change configuration on the host.

The current host for this checkout is a Fedora machine. pacman and archiso belong in the Arch VM.

## What you can do on the host

```bash
bash tests/foundation/check.sh
```

That script checks the baseline documents, manifests, design tokens, and logo. It does not build an ISO.

## Disposable Arch VM

Create the VM when ISO or package work starts. Use a disk image you can delete. Suggested shape:

- UEFI firmware (OVMF / edk2)
- 4 GiB RAM or more
- 4 vCPUs
- a disposable qcow2 disk of at least 32 GiB
- the current Arch Linux ISO as install media

Inside the guest, after the install plan is reviewed, the Phase 2 toolchain is:

- `base-devel`
- `git`
- `rust`
- `cargo`
- `archiso`
- `squashfs-tools`
- `dosfstools`
- `xorriso`
- `qemu-base`
- `edk2-ovmf`

Install those in the guest. Ask before installing them on the workstation, and say why root is required.

Mount this repository into the guest, or clone it there. From the repository root:

```bash
bash iso/build-container.sh
bash iso/boot-qemu.sh iso/out/anvex-linux-*.iso bios
bash iso/boot-qemu.sh iso/out/anvex-linux-*.iso uefi
```

`iso/build-container.sh` runs `mkarchiso` in a disposable Arch container. On a machine that already has archiso and grub, the same profile builds with:

```bash
sudo mkarchiso -v -w iso/work -o iso/out iso/archiso/profiles/anvex
```

See [iso/README.md](../iso/README.md) for what the live image contains.

## What stays off the host

- Installing Arch packages or archiso on Fedora
- Partitioning physical disks
- Running the installer against a real drive
- Generating or storing release-signing keys in the checkout

## Rust

Desktop components will be Rust crates under `desktop/`. No crate is created until the Smithay proof of concept. Use the `rust` and `cargo` packages from Arch inside the VM so the toolchain matches the build workers.
