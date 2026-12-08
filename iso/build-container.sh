#!/usr/bin/env bash
# Build the ANVEX live ISO in a disposable Arch container.
# This does not install packages on the host. pacstrap needs a privileged container.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
work="${ANVEX_ISO_WORK:-${root}/iso/work}"
out="${ANVEX_ISO_OUT:-${root}/iso/out}"
image="${ANVEX_BUILD_IMAGE:-docker.io/library/archlinux:latest}"

if ! command -v podman >/dev/null 2>&1 && ! command -v docker >/dev/null 2>&1; then
    echo "podman or docker is required. The build runs in an Arch container so the host package set stays unchanged." >&2
    exit 1
fi

engine=()
volume_suffix=""
if command -v podman >/dev/null 2>&1 && sudo -n podman info >/dev/null 2>&1; then
    engine=(sudo -n podman)
    volume_suffix=",Z"
elif command -v docker >/dev/null 2>&1 && docker info >/dev/null 2>&1; then
    engine=(docker)
elif command -v docker >/dev/null 2>&1 && sudo -n docker info >/dev/null 2>&1; then
    engine=(sudo -n docker)
else
    echo "pacstrap has to mount /sys inside the build container. Rootless podman cannot do that here, and docker is not available either." >&2
    exit 1
fi

if [[ "${engine[0]}" == "sudo" ]]; then
    sudo rm -rf "${work}"
else
    rm -rf "${work}"
fi
mkdir -p "${work}" "${out}"

"${engine[@]}" run --rm --privileged --network=host \
    -v "${root}:/src:ro${volume_suffix}" \
    -v "${work}:/src/iso/work${volume_suffix}" \
    -v "${out}:/src/iso/out${volume_suffix}" \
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
