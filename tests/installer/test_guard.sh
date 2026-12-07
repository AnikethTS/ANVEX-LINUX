#!/bin/bash
# The installer must describe a disk and refuse to write without --confirm.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
install="${root}/installer/engine/anvex-install"
shipped="${root}/iso/archiso/profiles/anvex/airootfs/usr/local/bin/anvex-install"
cmp -s "${install}" "${shipped}"

set +e
"${install}" >/tmp/anvex-install-usage.out 2>/tmp/anvex-install-usage.err
status=$?
set -e
test "${status}" -eq 1
grep -q "usage:" /tmp/anvex-install-usage.err

set +e
"${install}" --disk /dev/sr0 --confirm >/tmp/anvex-install-sr.out 2>/tmp/anvex-install-sr.err
status=$?
set -e
test "${status}" -eq 1
grep -q "live medium" /tmp/anvex-install-sr.err

set +e
"${install}" --disk /dev/vda >/tmp/anvex-install-plan.out 2>/tmp/anvex-install-plan.err
status=$?
set -e
test "${status}" -eq 2
grep -q "ANVEX install plan" /tmp/anvex-install-plan.out
grep -q "no changes written" /tmp/anvex-install-plan.err
grep -q "systemd-boot" /tmp/anvex-install-plan.out
grep -q "linux-lts" /tmp/anvex-install-plan.out
echo "installer guard passed"
