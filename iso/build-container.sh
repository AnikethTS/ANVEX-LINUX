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

# Prefer Docker. On GitHub-hosted runners Podman can finish mkarchiso inside
# the container while the bind-mounted output directory on the host stays empty.
engine=()
volume_suffix=""
if command -v docker >/dev/null 2>&1 && docker info >/dev/null 2>&1; then
    engine=(docker)
elif command -v docker >/dev/null 2>&1 && sudo -n docker info >/dev/null 2>&1; then
    engine=(sudo -n docker)
elif command -v podman >/dev/null 2>&1 && sudo -n podman info >/dev/null 2>&1; then
    engine=(sudo -n podman)
    volume_suffix=",Z"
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

# Work and output stay outside the read-only source mount. A nested mount
# under /src is read-only when the parent bind is read-only.
container_name="anvex-iso-build"
cleanup_container() {
    "${engine[@]}" rm -f "${container_name}" >/dev/null 2>&1 || true
}
trap cleanup_container EXIT
cleanup_container

"${engine[@]}" run --name "${container_name}" --privileged --network=host \
    -v "${root}:/src:ro${volume_suffix}" \
    -v "${work}:/work${volume_suffix}" \
    -v "${out}:/out${volume_suffix}" \
    "${image}" \
    bash -euo pipefail -c '
        pacman -Sy --noconfirm archiso grub
        pacman -Q archiso grub
        mkarchiso -v -w /work -o /out /src/iso/archiso/profiles/anvex
    '

iso="$(find "${out}" -maxdepth 1 -type f -name "anvex-linux-*.iso" | sort | tail -n 1)"
if [[ -z "${iso}" ]]; then
    "${engine[@]}" cp "${container_name}:/out/." "${out}/"
    iso="$(find "${out}" -maxdepth 1 -type f -name "anvex-linux-*.iso" | sort | tail -n 1)"
fi
cleanup_container
trap - EXIT
if [[ -z "${iso}" ]]; then
    echo "mkarchiso finished without an anvex-linux ISO in ${out}" >&2
    ls -la "${out}" >&2 || true
    exit 1
fi
echo "ISO: ${iso}"
