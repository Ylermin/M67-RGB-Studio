#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd ~/qmk_firmware_master
src=keyboards/xvx/m67/keymaps
if [ -e "$src/rgb_v4" ]; then echo 'rgb_v4 already exists; move it before rebuilding'; exit 1; fi
mkdir "$src/rgb_v4"
cp "$src/default/keymap.c" "$src/rgb_v4/keymap.c"
cat "$here/extension.c" >> "$src/rgb_v4/keymap.c"
printf 'VIA_ENABLE = yes\n' > "$src/rgb_v4/rules.mk"
printf "#pragma once\n#undef RGB_MATRIX_LED_FLUSH_LIMIT\n#define RGB_MATRIX_LED_FLUSH_LIMIT 4\n" > "$src/rgb_v4/config.h"
make xvx/m67:rgb_v4
sha256sum xvx_m67_rgb_v4.bin
