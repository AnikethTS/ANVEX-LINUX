#!/usr/bin/env bash
# Run inside the live ISO. Weston owns the display. anvex-compositor maps the proof client.
set -euxo pipefail

root="/mnt/anvex"
compositor="${root}/target/release/anvex-compositor"
client="${root}/target/release/anvex-proof-client"

if ! grep -q '^Server ' /etc/pacman.d/mirrorlist; then
    printf 'Server = https://geo.mirror.pkgbuild.com/$repo/os/$arch\n' >/etc/pacman.d/mirrorlist
fi
if ! getent hosts geo.mirror.pkgbuild.com >/dev/null; then
    printf 'nameserver 10.0.2.3\nnameserver 1.1.1.1\n' >/etc/resolv.conf
fi
if [[ ! -f /etc/pacman.d/gnupg/trustdb.gpg ]]; then
    echo "ANVEX_SESSION_STAGE keyring"
    pacman-key --init
    pacman-key --populate archlinux
fi

echo "ANVEX_SESSION_STAGE packages"
pacman -Sy --noconfirm weston wayland libxkbcommon mesa libglvnd

echo "ANVEX_SESSION_STAGE display"
modprobe virtio_gpu || true
mkdir -p /run/user/0
chmod 700 /run/user/0
export XDG_RUNTIME_DIR=/run/user/0
export LIBSEAT_BACKEND=seatd
echo "ANVEX_SESSION_STAGE dri $(ls /dev/dri 2>&1 | tr '\n' ' ')"
if ! command -v seatd-launch >/dev/null; then
    pacman -S --noconfirm seatd
fi

run_weston() {
    local backend="$1"
    shift
    echo "ANVEX_SESSION_STAGE weston ${backend}"
    cat >/tmp/run-weston.sh <<EOF
#!/bin/bash
exec weston --backend=${backend} --socket=anvex-nested $* -- ${compositor} -c ${client}
EOF
    chmod 755 /tmp/run-weston.sh
    set +e
    if [[ "${backend}" == headless* ]]; then
        /tmp/run-weston.sh 2>&1 | sed -u 's/^/ANVEX_LOG /'
    else
        seatd-launch /tmp/run-weston.sh 2>&1 | sed -u 's/^/ANVEX_LOG /'
    fi
    local status=${PIPESTATUS[0]}
    echo "ANVEX_WESTON_EXIT ${backend} ${status}"
    return "${status}"
}

if [[ -d /dev/dri ]]; then
    run_weston drm-backend.so && exit 0
    run_weston drm && exit 0
fi
run_weston headless-backend.so --width=1280 --height=720 && exit 0
run_weston headless --width=1280 --height=720
exit $?
