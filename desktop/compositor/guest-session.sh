#!/usr/bin/env bash
# Run inside the live ISO. anvex-compositor modesets the virtio GPU, maps the panel, and maps the proof client.
set -euxo pipefail

root="/mnt/anvex"
compositor="${root}/target/release/anvex-compositor"
client="${root}/target/release/anvex-proof-client"
panel="${root}/target/release/anvex-panel"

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
installed=0
for attempt in 1 2 3; do
    if pacman -Sy --noconfirm mesa libglvnd wayland libxkbcommon seatd libdrm libinput; then
        installed=1
        break
    fi
    echo "ANVEX_SESSION_STAGE packages retry ${attempt}"
    sleep 3
done
test "${installed}" -eq 1

echo "ANVEX_SESSION_STAGE display"
modprobe virtio_gpu || true
modprobe virtio_input || true
mkdir -p /run/user/0
chmod 700 /run/user/0
export XDG_RUNTIME_DIR=/run/user/0
export LIBSEAT_BACKEND=seatd
echo "ANVEX_SESSION_STAGE dri $(ls /dev/dri 2>&1 | tr '\n' ' ')"

cat >/tmp/run-clients.sh <<EOF
#!/bin/bash
${panel} &
exec ${client}
EOF
chmod 755 /tmp/run-clients.sh
cat >/tmp/run-kms.sh <<EOF
#!/bin/bash
exec ${compositor} --kms -c /tmp/run-clients.sh
EOF
chmod 755 /tmp/run-kms.sh
seatd-launch /tmp/run-kms.sh
