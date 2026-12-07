#!/usr/bin/env bash
# shellcheck disable=SC2034
# Live image profile for archiso 92. Boot modes match that release's baseline profile.

iso_name="anvex-linux"
iso_label="ANVEX_$(date --date="@${SOURCE_DATE_EPOCH:-$(date +%s)}" +%Y%m)"
iso_publisher="ANVEX Linux <https://github.com/AnikethTS/ANVEX-LINUX>"
iso_application="ANVEX Linux live environment"
_anvex_version_file="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../../../VERSION"
if [[ -f "${_anvex_version_file}" ]]; then
    iso_version="$(tr -d '[:space:]' < "${_anvex_version_file}")"
else
    iso_version="0.1.0-dev"
fi
unset _anvex_version_file
install_dir="anvex"
bootmodes=('bios.syslinux'
           'uefi.grub')
pacman_conf="pacman.conf"
airootfs_image_type="erofs"
airootfs_image_tool_options=('-zlzma,109' -E 'ztailpacking')
bootstrap_tarball_compression=(xz -9e)
file_permissions=(
  ["/etc/shadow"]="0:0:400"
  ["/usr/local/bin/anvex-live-info"]="0:0:755"
  ["/usr/local/bin/anvex-install"]="0:0:755"
)
