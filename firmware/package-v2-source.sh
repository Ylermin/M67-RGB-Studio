#!/usr/bin/env bash
# Package the complete corresponding QMK source tree for the recorded V2 build.
# This script never flashes or accesses any USB device.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="${1:-$root/QMK-M67-V2-Sources.tar.gz}"
out="$(realpath -m "$out")"
commit=37ae0396e055f85afff615c05c38d4902e17f878
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cd "$root"
printf '%s  %s\n' '529561f87509911a7a8327b1f17970f6d599dd551a004be8d889b2d0ea1364fd' 'resources/firmware/xvx_m67_rgb_v2.bin' | sha256sum --check
printf '%s  %s\n' 'f2fe437f223ae0ca9105ec4b3cc8b5e062b2d8460de117f797bd9bded9b00cd2' 'firmware/keymap.c' 'c694b71bc1323fe6d0c312d9d2c0fbc039eb4a08bef54b99ec8fa99c9930ed6a' 'firmware/rules.mk' | sha256sum --check
git init "$tmp/QMK-M67-V2"
git -C "$tmp/QMK-M67-V2" remote add origin https://github.com/jonylee1986/qmk_firmware_master.git
git -C "$tmp/QMK-M67-V2" fetch --depth 1 origin "$commit"
git -C "$tmp/QMK-M67-V2" checkout --detach FETCH_HEAD
test "$(git -C "$tmp/QMK-M67-V2" rev-parse HEAD)" = "$commit"
git -C "$tmp/QMK-M67-V2" submodule update --init --recursive --depth 1
qmk="$tmp/QMK-M67-V2"
test -f "$qmk/keyboards/xvx/m67/keyboard.json"
mkdir -p "$qmk/keyboards/xvx/m67/keymaps/rgb_v2"
cp "$root/firmware/keymap.c" "$root/firmware/rules.mk" "$qmk/keyboards/xvx/m67/keymaps/rgb_v2/"
git -C "$qmk" submodule status --recursive > "$qmk/M67-SUBMODULES.txt"
cp "$root/docs/source-manifest.json" "$qmk/M67-SOURCE-MANIFEST.json"
cat > "$qmk/M67-BUILD.md" <<'EOF'
# XVX M67 RGB Studio V2
Target: XVX M67 JadeStone wired, KC65 REV1.0, WB32FQ95.
The recorded upstream revision is 37ae0396e055f85afff615c05c38d4902e17f878.
Custom files are keyboards/xvx/m67/keymaps/rgb_v2/keymap.c and rules.mk.
Original compiler log: arm-none-eabi-gcc 15.2.0, crosstool-NG 1.27.0.82_7f9d704, qmk/qmk_toolchains @ a55a2b0.
Install QMK's build dependencies and the compatible ARM toolchain, then run:
    make xvx/m67:rgb_v2
Expected tested binary SHA-256:
    529561f87509911a7a8327b1f17970f6d599dd551a004be8d889b2d0ea1364fd
The archive reconstructs the recorded source checkout and keymap. A bit-for-bit
rebuild has not been independently demonstrated; do not flash an unmatched binary.
No bootloader, vendor factory firmware or personal device backup is distributed.
QMK and the modifications are distributed under their applicable GPL and other notices.
EOF
tar --exclude-vcs -czf "$out" -C "$tmp" QMK-M67-V2
sha256sum "$out"
