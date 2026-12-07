#!/usr/bin/env bash
# Boot a built ANVEX live ISO and wait until anvex-live-info prints ANVEX_LIVE_READY.
# Usage: iso/boot-qemu.sh <image.iso> [bios|uefi]
set -euo pipefail

iso="${1:?usage: iso/boot-qemu.sh <image.iso> [bios|uefi]}"
mode="${2:-bios}"
log="${ANVEX_BOOT_LOG:-$(mktemp)}"
: >"${log}"

if [[ ! -f "${iso}" ]]; then
    echo "ISO not found: ${iso}" >&2
    exit 1
fi

args=(
    qemu-system-x86_64
    -machine "q35,accel=kvm:tcg"
    -cpu max
    -m 2048
    -smp 2
    -display none
    -serial "file:${log}"
    -monitor none
    -netdev user,id=net0
    -device virtio-net-pci,netdev=net0
    -cdrom "${iso}"
    -boot d
    -no-reboot
)

cleanup() {
    if [[ -n "${qemu_pid:-}" ]] && kill -0 "${qemu_pid}" 2>/dev/null; then
        kill "${qemu_pid}" 2>/dev/null || true
        wait "${qemu_pid}" 2>/dev/null || true
    fi
}
trap cleanup EXIT

limit=180
if [[ "${mode}" == "uefi" ]]; then
    code="/usr/share/edk2/ovmf/OVMF_CODE.fd"
    vars_src="/usr/share/edk2/ovmf/OVMF_VARS.fd"
    if [[ ! -f "${code}" || ! -f "${vars_src}" ]]; then
        echo "OVMF firmware was not found under /usr/share/edk2/ovmf." >&2
        exit 1
    fi
    vars="$(mktemp)"
    cp "${vars_src}" "${vars}"
    args+=(
        -drive "if=pflash,format=raw,readonly=on,file=${code}"
        -drive "if=pflash,format=raw,file=${vars}"
    )
    limit=240
elif [[ "${mode}" != "bios" ]]; then
    echo "firmware mode must be bios or uefi" >&2
    exit 1
fi

"${args[@]}" &
qemu_pid=$!

ready=0
for _ in $(seq 1 "${limit}"); do
    if grep -q "ANVEX_LIVE_READY" "${log}" 2>/dev/null; then
        ready=1
        break
    fi
    if ! kill -0 "${qemu_pid}" 2>/dev/null; then
        break
    fi
    sleep 1
done

cleanup
trap - EXIT

if [[ "${ready}" -ne 1 ]]; then
    echo "The live image did not print ANVEX_LIVE_READY within ${limit}s (${mode})." >&2
    echo "----- serial log -----" >&2
    tail -n 100 "${log}" >&2 || true
    exit 1
fi

grep -q "id: anvex" "${log}"
grep -E -q "virt: (kvm|qemu)" "${log}"
grep -E -q "10\\.0\\.2\\." "${log}"

echo "boot smoke passed (${mode})"
echo "log: ${log}"
