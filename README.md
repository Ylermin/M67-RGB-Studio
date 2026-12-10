<div align="center">

<img src="frontend/assets/mark.svg" alt="M67 RGB Studio logo" width="100">

# M67 RGB Studio

### Your keyboard. Your signature.

Free, open-source per-key RGB software and custom QMK firmware for the **XVX M67 JadeStone** mechanical keyboard.

[![Download Windows EXE](https://img.shields.io/badge/Download-Windows%20x64-86C94F?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/Ylermin/M67-RGB-Studio/releases/download/v1.5.0/M67-RGB-Studio.exe)
[![Version](https://img.shields.io/badge/Version-v1.5.0-blue?style=for-the-badge)](https://github.com/Ylermin/M67-RGB-Studio/releases/tag/v1.5.0)
[![License](https://img.shields.io/badge/License-GPL--2.0-green?style=for-the-badge)](LICENSE)

[![Windows tests](https://github.com/Ylermin/M67-RGB-Studio/actions/workflows/windows.yml/badge.svg)](https://github.com/Ylermin/M67-RGB-Studio/actions/workflows/windows.yml)
[![GitHub stars](https://img.shields.io/github/stars/Ylermin/M67-RGB-Studio)](https://github.com/Ylermin/M67-RGB-Studio/stargazers)
[![Downloads](https://img.shields.io/github/downloads/Ylermin/M67-RGB-Studio/total)](https://github.com/Ylermin/M67-RGB-Studio/releases)
[![Languages](https://img.shields.io/badge/Interface-21%20languages-8b78df)](#international-edition)

[Features](#features) · [Download](#download) · [Compatibility](#compatibility) · [Firmware](#firmware-installation) · [DFU mode](#how-to-enter-dfu-mode-bootloader) · [Contribute](#contributing)

![M67 RGB Studio editor — actual application screenshot from an earlier build in offline mode](docs/screenshots/editor.png)

</div>

## Why M67 RGB Studio?

The XVX M67 JadeStone has RGB lighting, but dedicated individual LED customization was not available through the vendor resources provided to this project's creator. M67 RGB Studio adds a desktop RGB editor using a custom QMK firmware extension. It runs locally, is free to use, and is open to community contributions.

## Features

| Feature | What you can do |
| --- | --- |
| Per-key RGB | Customize all 67 keys and 10 additional LEDs individually |
| 50 lighting effects | Explore procedural animations, gradients, music and reactive effects |
| Visual editor | Select, paint, sample colors, use HEX/RGB/HSV, undo and redo |
| Custom profiles | Save, duplicate, import and export JSON profiles; optionally associate profiles with apps |
| Timeline | Build custom looping animations using up to 60 color frames |
| Music and reactive lighting | Opt-in local WASAPI audio and transient key-state response |
| Windows integration | Optional startup, system tray and background effects |
| International Edition | Switch between 21 interface languages |
| Firmware assistant | Guided installation of the bundled, hash-checked V2 image on compatible hardware |
| Standalone executable | One Windows x64 EXE, no separate Python installation or dependency folder |

![Animation studio — earlier application screenshot](docs/screenshots/animations.png)

![Profiles — earlier application screenshot](docs/screenshots/profiles.png)

## Download

> **Experimental v1.6.0 — Native Engine Update:** see [GitHub Releases](https://github.com/Ylermin/M67-RGB-Studio/releases) for the V4 DNA build and optional firmware update assistant. The V2-based v1.5.0 remains the previous known-good release.

**Current release: [v1.5.0 International Edition](https://github.com/Ylermin/M67-RGB-Studio/releases/tag/v1.5.0).**

| File | Purpose |
| --- | --- |
| [M67-RGB-Studio.exe](https://github.com/Ylermin/M67-RGB-Studio/releases/download/v1.5.0/M67-RGB-Studio.exe) | Standalone Windows x64 application (~31 MB), built with the V2 firmware bundle |
| [xvx_m67_rgb_v2.bin](https://github.com/Ylermin/M67-RGB-Studio/releases/download/v1.5.0/xvx_m67_rgb_v2.bin) | Custom V2 firmware for the supported hardware revision |
| [QMK-M67-V2-Sources.tar.gz](https://github.com/Ylermin/M67-RGB-Studio/releases/download/v1.5.0/QMK-M67-V2-Sources.tar.gz) | Reconstructed corresponding QMK source archive and build instructions |

The EXE is the normal user download. No need to download the source archive or BIN separately to use the bundled installer. Microsoft [Edge WebView2 Evergreen Runtime](https://developer.microsoft.com/microsoft-edge/webview2/) is required. The firmware installer also requires QMK Toolbox with the WB32 utility/driver.

1. Download and run the EXE on Windows.
2. Close VIA or other RGB software and connect your compatible keyboard.
3. If custom V2 is already installed, begin editing and enable synchronization when ready.
4. If the stock firmware is detected, review the firmware wizard and all recovery requirements before considering installation.

Offline preview is available without a keyboard. Sync is disabled at startup.

## Compatibility

> [!IMPORTANT]
> This is an independent, unofficial project. Physical V2 operation has been reported on **one wired XVX M67 JadeStone, PCB KC65 REV1.0**. Other hardware revisions, wireless models and other XVX keyboards are not confirmed compatible. USB identifiers alone do not prove PCB compatibility.

| Hardware | Status |
| --- | --- |
| XVX M67 JadeStone wired, KC65 REV1.0, custom V2 | Physically tested by the creator |
| Stock firmware on matching hardware | Requires optional custom V2 installation; complete wizard/recovery path still needs physical validation |
| Other M67 revisions or models | Unverified; do not flash |
| Experimental V3 / V4 | V4 DNA candidate and sources on this branch; hardware coverage and physical refresh rate remain unverified |

Target: WB32FQ95 MCU, WS2812 RGB, 77 LEDs, USB FFFE:0082, Raw HID FF60/61. See [protocol](docs/protocol.md) and [firmware provenance](docs/firmware.md).

## International Edition

Choose your language in the sidebar. The app detects the system/browser language on first launch, saves your preference locally and switches without restarting.

| | | |
| --- | --- | --- |
| English | Français | 简体中文 |
| 繁體中文 | 日本語 | 한국어 |
| Español | Deutsch | Italiano |
| Português (Brasil) | Русский | العربية |
| Türkçe | Nederlands | Polski |
| Українська | हिन्दी | Bahasa Indonesia |
| Tiếng Việt | ไทย | Svenska |

Core menus, controls, page headings and firmware safety guidance are translated across all 21 locales. Some advanced text, animation names, runtime messages and technical logs remain in English or their original language. Native-speaker review and full localization are welcome. Arabic firmware guidance supports right-to-left text; the physical keyboard layout stays unchanged.

## Firmware installation

> [!WARNING]
> Flashing firmware can render a keyboard unusable. Do not proceed unless the physical PCB revision is confirmed, you have a verified recovery procedure and an appropriate original firmware backup. Never flash an unknown revision.

The guided assistant requires explicit revision and recovery confirmation, a verified V2 image, the official [QMK Toolbox](https://github.com/qmk/qmk_toolbox/releases) WB32 utility and exactly one WB32 DFU device. It never flashes automatically.

### How to enter DFU mode (bootloader)

For the supported **wired XVX M67 JadeStone (KC65 REV1.0)**:

1. Install [QMK Toolbox](https://github.com/qmk/qmk_toolbox/releases) and its WB32 driver/utility. Close VIA, other RGB software and QMK Toolbox before using the RGB Studio installer.
2. Disconnect the keyboard's USB cable and disconnect any other DFU devices.
3. Press and hold **Esc** on the M67.
4. While holding Esc, reconnect the USB cable to your PC.
5. Release Esc. The keyboard should now be in bootloader mode; normal typing and RGB may stop temporarily.
6. In the RGB Studio firmware assistant, click **Check DFU mode**. Exactly one WB32 DFU device must be detected (USB VID:PID `342D:DFA0`).
7. After confirming your PCB revision, backup and recovery procedure, follow the assistant to install the firmware. Do not disconnect the keyboard during flashing.

If DFU is not detected, do not flash. Check the USB data cable, WB32 driver and bootloader entry procedure for your specific revision. If no flash is running, unplugging and reconnecting normally (without holding Esc) should exit bootloader mode.

The expected V2 image is 37,420 bytes, with SHA-256:

```text
529561f87509911a7a8327b1f17970f6d599dd551a004be8d889b2d0ea1364fd
```

Read [recovery instructions](docs/recovery.md) and [firmware provenance](docs/firmware.md) first. The released source archive reconstructs the recorded QMK revision and custom keymap; a bit-for-bit independent rebuild and full physical wizard/recovery validation have not been established. V4 is experimental and is included in the v1.6.0 build only, alongside V2 recovery. The v1.5.0 installer contains V2 only. No physical 240 Hz or 250 Hz refresh rate is claimed.

## Privacy and performance

- Profiles and preferences are stored locally under `%LOCALAPPDATA%\M67RGBStudioSmooth`.
- Audio capture and reactive key sampling are opt-in. No audio recording, typed-text logging or transmission is intended by these features.
- The renderer targets 120 Hz on the host; actual physical LED updates depend on the firmware and measured HID throughput.
- No automatic firmware flash or permanent EEPROM lighting write is performed by the RGB editor.

## Build from source

```powershell
git clone https://github.com/Ylermin/M67-RGB-Studio.git
cd M67-RGB-Studio
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe tests\ui_check.py
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm M67-RGB-Studio-Onefile.spec
```

The standalone build output is `dist/M67-RGB-Studio.exe`. The V4 experimental branch includes the pinned V4 candidate; a local build without a verified image disables installation of that version. The public release workflow verifies the image and packages the corresponding QMK sources before publication.

For source-mode preview, run `.\.venv\Scripts\python.exe main.py --offline`. See the [detailed user guide](docs/user-guide.md), [architecture](docs/architecture.md), [validation](docs/validation.md), [V4 experiment](docs/v4.md) and [changelog](CHANGELOG.md).

## Contributing

Have a compatible M67, found a bug or want to improve a translation?

- [Report an issue](https://github.com/Ylermin/M67-RGB-Studio/issues/new/choose) with your app version, PCB revision and reproducible steps. Do not upload personal backups or private information.
- Improve language catalogs in [frontend/js](frontend/js/).
- Submit a pull request with tests where applicable. Hardware support claims should include physical validation.
- If the project helped you, a GitHub star or a link shared with another M67 owner is appreciated.

## Credits and license

Created by **Ylermin (GitHub) / twyr2 (Discord)** with AI-assisted development and physical keyboard testing.

Thanks to [XVX](https://www.xvxchannel.com/) for the original resources, [jonylee1986](https://github.com/jonylee1986/qmk_firmware_master/tree/xvx_m67/keyboards/xvx/m67) for the M67 QMK port, the [QMK project](https://qmk.fm/) and original contributors.

Distributed under the applicable GPL terms; see [LICENSE](LICENSE), [third-party notices](THIRD_PARTY_NOTICES.md) and [firmware provenance](docs/firmware.md). Not affiliated with or endorsed by XVX, QMK, Microsoft or VIA.
