# Firmware provenance and scope

Target: XVX M67 Jadestone, PCB reported as KC65 REV1.0, WB32FQ95 MCU, WB32 DFU bootloader, WS2812 on C15, 5×15 matrix, 67 keys / 77 LEDs. Only one physical revision has been reported as tested by the owner. This is not a guarantee for every M67 product revision.

The existing local `rgb_v2/keymap.c` and `rules.mk` were copied without changes. The first file retains `Copyright 2024 jonylee@hfd` and `SPDX-License-Identifier: GPL-2.0-or-later`. The official `keyboard.json` was copied from the same local QMK checkout and checked against the public XVX branch. See `source-manifest.json` for hashes and comparison evidence.

The custom V2 implementation keeps `custom_rgb` and a 77×3 color buffer in RAM. Its VIA extension implements only operations 0x10, 0x11, 0x12 and 0x13 described in [protocol.md](protocol.md). `rgb_matrix_indicators_user` applies the stored buffer while enabled. Returning to native mode does not rewrite a keymap or EEPROM.

Sources and references:

- [Original XVX port](https://github.com/jonylee1986/qmk_firmware_master/tree/xvx_m67/keyboards/xvx/m67)
- [Original upstream pull request 24824](https://github.com/qmk/qmk_firmware/pull/24824)
- [Official keyboard mapping](https://raw.githubusercontent.com/jonylee1986/qmk_firmware_master/xvx_m67/keyboards/xvx/m67/keyboard.json)
- [QMK documentation](https://docs.qmk.fm/)

The source repository excludes binary firmware and personal backups. The V1.5 release workflow can accept only the recorded custom V2 image (37,420 bytes, SHA-256 `529561f87509911a7a8327b1f17970f6d599dd551a004be8d889b2d0ea1364fd`). It reconstructs the recorded QMK checkout at `37ae0396e055f85afff615c05c38d4902e17f878`, initializes its pinned submodules, adds the exact custom keymap and rules, and archives the tree with build instructions using `firmware/package-v2-source.sh`. The Windows build receives this verified image as a workflow artifact and embeds it under `resources/firmware/` in the EXE. The release must include the image and complete reconstructed source archive alongside the EXE. No factory BIN, private backup or V3/V4 binary is distributed. The original build used ARM GCC 15.2.0 (QMK toolchains a55a2b0). The reconstructed source packaging and bit-for-bit reproduction have not yet been independently verified. Do not claim a successful release or physical installation until validated.

The wizard never flashes automatically: users must confirm the physical PCB revision, verify recovery, install QMK Toolbox/WB32 driver, ensure exactly one WB32 DFU device, and explicitly consent. A hash failure or missing image disables installation.
