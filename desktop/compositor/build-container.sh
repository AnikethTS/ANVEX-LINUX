#!/usr/bin/env bash
# Build the compositor in a disposable Arch container. Nothing is installed on the host.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
image="${ANVEX_BUILD_IMAGE:-docker.io/library/archlinux:latest}"
cache="${root}/desktop/compositor/.cargo"

if ! sudo -n podman info >/dev/null 2>&1; then
    echo "The compositor build uses sudo podman so it can download Arch packages." >&2
    exit 1
fi

mkdir -p "${cache}"
sudo podman run --rm --network=host \
    -v "${root}:/src:Z" \
    -v "${cache}:/cargo:Z" \
    -e CARGO_HOME=/cargo \
    -e CARGO_HTTP_MULTIPLEXING=false \
    -e CARGO_TERM_COLOR=never \
    "${image}" \
    bash -euo pipefail -c '
        pacman -Sy --noconfirm rust gcc pkgconf wayland libxkbcommon mesa libglvnd libdrm libinput seatd
        cargo build --release --manifest-path /src/desktop/Cargo.toml --target-dir /src/desktop/compositor/target
    '

echo "built ${root}/desktop/compositor/target/release/anvex-compositor"
echo "built ${root}/desktop/compositor/target/release/anvex-proof-client"
echo "built ${root}/desktop/compositor/target/release/anvex-panel"
