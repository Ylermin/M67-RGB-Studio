#!/usr/bin/env bash
# Reconstruct the V4 source tree from the previously recorded M67 QMK revision.
# No USB operations, no flash. The owner's exact V4 checkout is not independently verified.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
v2="$(realpath "$1")"
out="$(realpath -m "$2")"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cd "$root"
python -c "from backend.firmware_install import checked_image; checked_image('resources/firmware/xvx_m67_rgb_v4_dna.bin', 4)"
tar -xzf "$v2" -C "$tmp"
mv "$tmp/QMK-M67-V2" "$tmp/QMK-M67-V4"
qmk="$tmp/QMK-M67-V4"
python firmware/v4/prepare_dna.py --repo "$root" --qmk "$qmk"
mkdir -p "$qmk/M67-V4-patches"
cp firmware/v4/extension.c firmware/v4/dna_native.c firmware/v4/prepare_dna.py "$qmk/M67-V4-patches/"
cat > "$qmk/M67-BUILD.md" <<'EOF'
# XVX M67 RGB Studio V4 DNA (experimental)
Target: wired XVX M67 JadeStone, KC65 REV1.0, WB32FQ95.
This tree reconstructs the V4 custom keymap from the exact distributed patch
scripts and the QMK revision recorded for V2, 37ae0396e055f85afff615c05c38d4902e17f878.
The local V4 base checkout and submodule revisions have not been independently
confirmed; this archive is a reconstruction, not a proven bit-for-bit match.
Original V4 compiler log: ARM GCC 15.2.0, QMK toolchains a55a2b0.
Build: make xvx/m67:rgb_v4_dna
Candidate binary: 38932 bytes.
SHA-256: d63f5aafb0895d5a4403e6ab98b807273dd70c271979d74d0fb3614fdabbf85b
Keep the tested V2 and original device backup. Do not flash unknown revisions.
QMK and the modifications are distributed under their applicable GPL and other notices.
EOF
tar --exclude-vcs -czf "$out" -C "$tmp" QMK-M67-V4
sha256sum "$out"
