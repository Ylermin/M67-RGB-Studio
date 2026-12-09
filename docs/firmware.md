# Firmware provenance and scope

Target: XVX M67 Jadestone, PCB reported as KC65 REV1.0, WB32FQ95 MCU, WB32 DFU bootloader, WS2812 on C15, 5×15 matrix, 67 keys / 77 LEDs. Only one physical revision has been reported as tested by the owner. This is not a guarantee for every M67 product revision.

The existing local `rgb_v2/keymap.c` and `rules.mk` were copied without changes. The first file retains `Copyright 2024 jonylee@hfd` and `SPDX-License-Identifier: GPL-2.0-or-later`. The official `keyboard.json` was copied from the same local QMK checkout and checked against the public XVX branch. See `source-manifest.json` for hashes and comparison evidence.

The custom V2 implementation keeps `custom_rgb` and a 77×3 color buffer in RAM. Its VIA extension implements only operations 0x10, 0x11, 0x12 and 0x13 described in [protocol.md](protocol.md). `rgb_matrix_indicators_user` applies the stored buffer while enabled. Returning to native mode does not rewrite a keymap or EEPROM.

Sources and references:

- [Original XVX port](https://github.com/jonylee1986/qmk_firmware_master/tree/xvx_m67/keyboards/xvx/m67)
- [Original upstream pull request 24824](https://github.com/qmk/qmk_firmware/pull/24824)
- [Official keyboard mapping](https://raw.githubusercontent.com/jonylee1986/qmk_firmware_master/xvx_m67/keyboards/xvx/m67/keyboard.json)
- [QMK documentation](https://docs.qmk.fm/)

The public source distribution intentionally includes **no `.bin` files**. The private local test package may include the owner-provided custom V2 image only. The compiled custom V2, experimental backup, original XVX image and personal firmware backup remain private and untouched. No build command here compiles firmware or flashes USB. The included keymap files are not the complete QMK build tree. If independently distributing a compiled QMK image later, provide its complete corresponding source and required notices; do not treat these two snapshots as a complete source distribution for a binary.
