#!/usr/bin/env bash
# Build the ANVEX live ISO in a disposable Arch container.
# This does not install packages on the host. pacstrap needs a privileged container.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
work="${ANVEX_ISO_WORK:-${root}/iso/work}"
out="${ANVEX_ISO_OUT:-${root}/iso/out}"
image="${ANVEX_BUILD_IMAGE:-docker.io/library/archlinux:latest}"

if ! command -v podman >/dev/null 2>&1; then
    echo "podman is required. The build runs in an Arch container so the host package set stays unchanged." >&2
    exit 1
fi
if ! sudo -n podman info >/dev/null 2>&1; then
    echo "pacstrap has to mount /sys inside the build container. Rootless podman cannot do that on this host, so the build uses sudo." >&2
    exit 1
fi

sudo rm -rf "${work}"
mkdir -p "${work}" "${out}"

sudo podman run --rm --privileged --network=host \
    -v "${root}:/src:ro,Z" \
    -v "${work}:/src/iso/work:Z" \
    -v "${out}:/src/iso/out:Z" \
    "${image}" \
    bash -euo pipefail -c '
        pacman -Sy --noconfirm archiso grub
        pacman -Q archiso grub
        mkarchiso -v -w /src/iso/work -o /src/iso/out /src/iso/archiso/profiles/anvex
    '

iso="$(find "${out}" -maxdepth 1 -type f -name "anvex-linux-*.iso" | sort | tail -n 1)"
if [[ -z "${iso}" ]]; then
    echo "mkarchiso finished without an anvex-linux ISO in ${out}" >&2
    exit 1
fi
echo "ISO: ${iso}"
