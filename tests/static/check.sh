#!/usr/bin/env bash
# Checks that do not need an ISO, a container, or QEMU.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${root}"

echo "syntax"
while IFS= read -r script; do
    bash -n "${script}"
done < <(find . \
    \( -path './iso/work' -o -path './iso/out' -o -path './desktop/compositor/.cargo' -o -path './desktop/compositor/target' -o -path './.git' \) -prune \
    -o -name '*.sh' -print)

while IFS= read -r program; do
    python3 -m py_compile "${program}"
done < <(find . \
    \( -path './iso/work' -o -path './iso/out' -o -path './desktop/compositor/.cargo' -o -path './desktop/compositor/target' -o -path './.git' \) -prune \
    -o -name '*.py' -print)

echo "live boot command line"
for config in \
    iso/archiso/profiles/anvex/syslinux/syslinux-linux.cfg \
    iso/archiso/profiles/anvex/grub/grub.cfg \
    iso/archiso/profiles/anvex/grub/loopback.cfg \
    iso/archiso/profiles/anvex/efiboot/loader/entries/01-archiso-linux.conf
do
    grep -q "cow_spacesize=1G" "${config}"
    grep -q "console=ttyS0,115200" "${config}"
done

echo "compositor contract"
grep -q "ANVEX_COMPOSITOR_READY" desktop/compositor/anvex-compositor/src/main.rs
grep -q "ANVEX_KMS_READY" desktop/compositor/anvex-compositor/src/kms.rs
grep -q "ANVEX_OUTPUTS" desktop/compositor/anvex-compositor/src/kms.rs
grep -q "ANVEX_INPUT_DEVICE" desktop/compositor/anvex-compositor/src/kms.rs
grep -q -- "--kms" desktop/compositor/guest-session.sh
grep -q "ANVEX_WINDOW_MAPPED" desktop/compositor/anvex-compositor/src/handlers/xdg_shell.rs
grep -q "ANVEX_CLIENT_CONFIGURED" desktop/compositor/anvex-proof-client/src/main.rs
grep -q "anvex-proof" desktop/compositor/anvex-proof-client/src/main.rs
grep -q "anvex-panel" desktop/panel/src/main.rs
grep -q "ANVEX_PANEL_CONFIGURED" desktop/panel/src/main.rs
grep -q "ANVEX_PANEL_MAPPED" desktop/compositor/anvex-compositor/src/handlers/xdg_shell.rs
grep -q "anvex-panel" desktop/compositor/guest-session.sh
grep -q '#1B1F27' desktop/themes/tokens.toml
grep -q '#438BFF' desktop/themes/tokens.toml
grep -q '#1B1F27' desktop/panel/src/main.rs
grep -q '#438BFF' desktop/panel/src/main.rs

echo "installer confirm stops on a missing disk"
install="installer/engine/anvex-install"
if [[ -b /dev/vdz ]]; then
    echo "refusing to probe /dev/vdz because it is a real block device" >&2
    exit 1
fi
set +e
"${install}" --disk /dev/vdz --confirm >/tmp/anvex-install-missing.out 2>/tmp/anvex-install-missing.err
status=$?
set -e
test "${status}" -eq 1
grep -q "not a block device" /tmp/anvex-install-missing.err
grep -q "ANVEX install plan" /tmp/anvex-install-missing.out

echo "static checks passed"
