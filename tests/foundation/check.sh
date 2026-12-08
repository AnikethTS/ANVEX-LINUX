#!/usr/bin/env bash
# Verify the Phase 1 foundation is present and internally consistent.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root"

fail=0

need() {
  if [[ ! -e "$1" ]]; then
    echo "missing: $1" >&2
    fail=1
  fi
}

need VERSION
need README.md
need CONTRIBUTING.md
need SECURITY.md
need LICENSES/README.md
need distribution/defaults/baseline.toml
need distribution/profiles/desktop.toml
need distribution/profiles/developer.toml
need distribution/branding/logo.png
need packages/manifests/repositories.toml
need desktop/themes/tokens.toml
need docs/ARCHITECTURE.md
need docs/PACKAGING.md
need docs/REPOSITORIES.md
need docs/RELEASES.md
need docs/DEVELOPMENT.md
need docs/ANVEX_Linux_Technical_Blueprint.pdf
need docs/ADR/README.md
need iso/archiso/profiles/anvex/profiledef.sh
need iso/archiso/profiles/anvex/packages.x86_64
need iso/archiso/profiles/anvex/airootfs/etc/os-release
need iso/archiso/profiles/anvex/airootfs/usr/local/bin/anvex-live-info
need iso/build-container.sh
need iso/boot-qemu.sh
need tests/performance/METHOD.md
need tests/performance/measure.py

while IFS= read -r record; do
  need "docs/ADR/${record}"
done <<'RECORDS'
ADR-001-arch-linux-foundation.md
ADR-002-pacman-makepkg.md
ADR-003-signed-repositories.md
ADR-004-rust-wayland-desktop.md
ADR-005-archiso.md
ADR-006-stable-and-rolling.md
ADR-007-six-month-releases.md
ADR-008-versioned-snapshots.md
ADR-009-snapshot-promotion.md
ADR-010-btrfs-recovery.md
DESKTOP-001-custom-wayland-desktop.md
DESKTOP-002-smithay.md
DESKTOP-003-rust-first.md
DESKTOP-004-process-separation.md
DESKTOP-005-design-tokens.md
DESKTOP-006-dark-default.md
DESKTOP-007-adaptive-effects.md
DESKTOP-008-accessibility.md
RECORDS

version="$(tr -d '[:space:]' < VERSION)"
if [[ "$version" != "0.1.0-dev" ]]; then
  echo "VERSION is '$version', expected 0.1.0-dev" >&2
  fail=1
fi

python3 - <<'PY'
import pathlib, sys
root = pathlib.Path(".")
errors = []

baseline = root.joinpath("distribution/defaults/baseline.toml").read_text()
for needle in ("upstream = \"arch\"", "kernel = \"linux-lts\"", "bootloader = \"systemd-boot\"", "default_channel = \"stable\"", "compositor_candidate = \"smithay\""):
    if needle not in baseline:
        errors.append(f"baseline.toml missing {needle}")

repos = root.joinpath("packages/manifests/repositories.toml").read_text()
for name in ("anvex-core", "anvex-desktop", "anvex-extra"):
    if name not in repos:
        errors.append(f"repositories.toml missing {name}")

tokens = root.joinpath("desktop/themes/tokens.toml").read_text()
for needle in ("#101216", "#438BFF", "#F5F6F8", "#286FDC", 'default = "dark"'):
    if needle not in tokens:
        errors.append(f"tokens.toml missing {needle}")

desktop = root.joinpath("distribution/profiles/desktop.toml").read_text()
developer = root.joinpath("distribution/profiles/developer.toml").read_text()
if 'default = true' not in desktop:
    errors.append("desktop profile is not the default")
if 'extends = "desktop"' not in developer:
    errors.append("developer profile does not extend desktop")

logo = root.joinpath("distribution/branding/logo.png").read_bytes()[:8]
if logo != b"\x89PNG\r\n\x1a\n":
    errors.append("distribution/branding/logo.png is not a PNG")

profile = root.joinpath("iso/archiso/profiles/anvex/profiledef.sh").read_text()
for needle in ('iso_name="anvex-linux"', 'install_dir="anvex"', "uefi.grub", "bios.syslinux"):
    if needle not in profile:
        errors.append(f"profiledef.sh missing {needle}")

packages = root.joinpath("iso/archiso/profiles/anvex/packages.x86_64").read_text().splitlines()
for name in ("base", "linux", "mkinitcpio-archiso", "qemu-guest-agent", "openssh", "arch-install-scripts", "btrfs-progs", "dosfstools"):
    if name not in packages:
        errors.append(f"live package list missing {name}")

os_release = root.joinpath("iso/archiso/profiles/anvex/airootfs/etc/os-release").read_text()
if "ID=anvex" not in os_release:
    errors.append("live os-release is not ANVEX")

info = root.joinpath("iso/archiso/profiles/anvex/airootfs/usr/local/bin/anvex-live-info").read_text()
if "ANVEX_LIVE_READY" not in info:
    errors.append("anvex-live-info does not print the ready marker")

method = root.joinpath("tests/performance/METHOD.md").read_text()
measure = root.joinpath("tests/performance/measure.py").read_text()
if "10 seconds" not in method:
    errors.append("performance method does not define the settle window")
if "ANVEX_LIVE_READY" not in measure or "cpu_busy_pct" not in measure:
    errors.append("performance harness is missing the live-image sample")

index = root.joinpath("docs/ADR/README.md").read_text()
for record in [
    "ADR-001-arch-linux-foundation.md",
    "DESKTOP-008-accessibility.md",
]:
    if record not in index:
        errors.append(f"ADR index missing {record}")

if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
PY

if [[ "$fail" -ne 0 ]]; then
  exit 1
fi

python3 tests/packages/test_snapshot.py
bash tests/installer/test_guard.sh
bash tests/static/check.sh
python3 tests/performance/test_parse.py
echo "foundation check passed ($version)"
