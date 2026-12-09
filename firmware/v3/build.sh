#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd ~/qmk_firmware_master
src=keyboards/xvx/m67/keymaps
if [ -e "$src/rgb_v3" ]; then echo 'rgb_v3 already exists; move it before rebuilding'; exit 1; fi
mkdir "$src/rgb_v3"
cp "$src/default/keymap.c" "$src/rgb_v3/keymap.c"
cat "$here/extension.c" >> "$src/rgb_v3/keymap.c"
printf 'VIA_ENABLE = yes\n' > "$src/rgb_v3/rules.mk"
make xvx/m67:rgb_v3
sha256sum xvx_m67_rgb_v3.bin
