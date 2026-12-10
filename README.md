# M67 RGB Studio — International Edition v1.5.0

A local Windows lighting studio for the XVX M67 Jadestone, powered by the existing custom **RGB V2** QMK firmware. Python 3.13, PyWebView/WebView2, SVG and HIDAPI. 21 selectable interface languages; English project documentation. Core menus, controls, headings and firmware safety guidance are translated; some advanced help, effect names and diagnostics fall back to English or their original text.

**Unofficial project.** Not affiliated with XVX, QMK, Microsoft or VIA. The owner reports successful physical operation on **one M67 / KC65 REV1.0 revision only**. Other revisions and stock firmware are not supported. Firmware installation is optional and requires explicit confirmation, a locally bundled hash-checked V2 image and an installed WB32 utility. See docs/recovery.md.

![Actual application editor in offline mode](docs/screenshots/editor.png)

## Start on Windows

1. Download the standalone `M67-RGB-Studio.exe` from Releases once the firmware-enabled build has been published. No separate `_internal` directory or Python installation is needed. Older ZIP releases still require extraction.
2. Run the executable.
3. Microsoft **Edge WebView2 Evergreen Runtime** must be installed. It is an operating-system prerequisite, not embedded in the portable archive. Get it from [Microsoft](https://developer.microsoft.com/microsoft-edge/webview2/).
4. Close VIA and other keyboard RGB applications. Connect one compatible M67. If stock firmware is detected, the guided V2 installer is available only if the verified image is bundled and all recovery/DFU requirements are met.
5. Edit in local preview, then click **Synchroniser** to begin physical updates. Sync is off at every launch. Suspend stops future updates and leaves the current colors; **Revenir aux effets QMK** restores native lighting.

The app automatically detects and reconnects the Raw HID interface. It checks supported firmware version (2, experimental 3 or experimental 4) and LED count 77 before allowing writes. A wrong firmware, missing device or communication failure is surfaced in **Périphérique**. Offline editing does not pretend a keyboard is connected.

### From source

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Alternatively run `Lancer.bat`, which uses the packaged application if present or builds it with `build.ps1` before launching it. The initial build requires Python 3.13 and internet access to install dependencies. For deliberately disconnected editing:

```powershell
.\.venv\Scripts\python.exe main.py --offline
```

Profiles are stored in `%LOCALAPPDATA%\M67RGBStudioSmooth\profiles`, independently of the original v0.1 application. Use `--data-dir PATH` for an isolated collection. Only run one studio instance against the keyboard at a time.

## International Edition (v1.5.0)

Choose a language in the sidebar. The app detects the Windows/browser language on first launch, falls back to English where available, and saves your choice in the local app data directory. No online translation service is used. Supported locales: English, French, Simplified Chinese, Traditional Chinese, Japanese, Korean, Spanish, German, Italian, Brazilian Portuguese, Russian, Arabic, Turkish, Dutch, Polish, Ukrainian, Hindi, Indonesian, Vietnamese, Thai and Swedish. The main controls and safety wizard are translated in all 21 locales; advanced text and technical logs are not fully localized, and translations have not been independently reviewed by native speakers. Arabic text in the firmware wizard uses RTL direction; the keyboard remains in its physical layout.

The first firmware-enabled release uses the manual Windows release workflow with the exact tested V2 image, verified against its SHA-256. It must build the pinned QMK source archive and pass tests before publishing the EXE, the BIN and the corresponding source archive. See [firmware provenance](docs/firmware.md). No automatic flash, no factory backup distribution, no V4 binary.

## Windows startup

Open **Périphérique** and enable the Windows startup checkbox. The app registers only its own current-user startup entry; uncheck it to remove the entry. Lighting sync remains off on launch. Move the executable only after disabling startup, then enable it again.

## Notification area

Closing the window with X hides it in the Windows notification area by default when the tray icon is available. The lighting engine stays running, with existing synchronization and audio permissions unchanged. Double-click the M67 icon or choose **Ouvrir M67 RGB Studio** to restore the window; choose **Quitter** to exit. You can disable this behavior in **Périphérique**. If the tray cannot start, X closes normally. The packaged executable and tray use `resources/app.ico`; a native window icon and application identity are also requested in source mode.

## Release status

50 effects, V2 compatibility and experimental V3 transport. A Windows prerelease is generated by the tag-triggered GitHub Actions workflow after tests and packaging succeed. No V3 hardware validation or newly built Windows executable is included in this source archive. Screenshots below show the earlier interface.

## Editor

- The 67 key shapes and widths come from `layouts.LAYOUT.layout`. LED indices come exclusively from `rgb_matrix.layout`, joined by matrix coordinates. Reversed rows are preserved. W/A/S/D are 29/33/34/35.
- Click a key, Ctrl-click for multiple selection, or drag an empty area of the SVG to box-select keys. Ctrl+A selects all 77 LEDs; Escape clears selection.
- Select, brush and eyedropper tools; HEX, RGB and HSV controls; fill selection or all LEDs; up to 60 color undo steps. Ctrl+Z / Ctrl+Y, or Ctrl+Shift+Z.
- Ten extra LEDs appear in their own indexed strip; hover to inspect their QMK coordinates. They are separate from physical key shapes.
- Favorite colors: `+` adds the current color; right-click a swatch removes it.
- Colors update the connected keyboard while sync is enabled. Edits autosave after 450 ms; normal window close also attempts a final save. A failed write is displayed, never silently reported as saved.
- The default channel ceiling is 100; it is configurable from 1 to 160. Color values are scaled proportionally to preserve hue. Brightness is an additional multiplier. This ceiling is not a measured electrical/power guarantee.
- **Lire les 77 couleurs** reads raw firmware buffer values and suspends sync. These values are not inverse-scaled; sending them back applies the configured output scale again, as the UI explicitly reports.

## Animation studio

Rainbow, horizontal/vertical waves, breathing, animated gradient, comet, RGB rain, deterministic random colors, timeline, transient key response and music envelope. Speed, direction and intensity controls are available; direction affects traveling procedural effects. Static, music and reactive effects do not have a traveling direction. Timeline runs forward and loops.

The timeline stores up to 60 complete color frames at unique times between 0 and 60 seconds. Capture at 0 s, change colors, then capture at 2 s (for example). Load a captured frame to edit it; capture again at the same time to replace it. Playback linearly interpolates RGB values and wraps at the last frame time. Match first/last colors for a seamless loop.

![Actual animation view in offline mode](docs/screenshots/animations.png)

**Reactive:** explicitly enable transient key activity in Animations. Windows virtual-key state is sampled only while the reactive effect is playing. Only LED indices with short-lived fade timestamps exist in memory, cleared when disabled/stopped. No text conversion, file log or transmission. This is system-wide key state, not per-keyboard Raw Input: another keyboard can trigger it, very short taps can be missed, non-US layouts/remaps can differ, and Fn is firmware-only.

**Music:** explicitly enable local WASAPI loopback, choose Musique and start. The default Windows output device is sampled locally. Each callback computes a scalar RMS envelope; PCM is discarded without file recording or network transmission. This is amplitude-reactive lighting, not a frequency spectrum analyzer. Capture stops when music playback or consent stops, or the app closes. Device errors are shown; toggle the permission to retry after changing audio devices.

## Profiles

Create, duplicate, delete (keeping at least one), rename, import/export JSON through native dialogs, and preview miniature keyboards. v0.1 `{"version":2,"colors":[...]}` profiles are accepted with default settings. Imports are bounded to 2 MB, validated and assigned new IDs. Writes use atomic file replacement.

An optional executable basename such as `game.exe` associates a profile with the foreground application. Enable **Changer selon l’application active** to check once per second; switching to a matched application loads its profile. Unmatched apps leave the current profile active. No process history is stored. Association changes the profile, not privacy permission or sync consent. Preview/playback state remains under user control.

![Actual profiles view](docs/screenshots/profiles.png)

## Device and performance

USB `FFFE:0082`, Raw HID interface `MI_01`, usage page `FF60`, usage `61`. One dedicated thread owns HIDAPI. Control queue is bounded to 16 operations. RGB changes coalesce into one latest 77-color target; unchanged LEDs are skipped. Uniform fills use the existing `07 00 13` command; arbitrary frames use only individual `07 00 12` writes. V2 retains individual writes; experimental V3 adds staged frame transfers and commit. V3 still requires compilation and physical validation.

Small round-robin batches avoid starvation and keep native-mode controls responsive. Each command waits for its real ACK. The renderer adapts production frequency to measured latency. Interface preview and physical LED refresh are distinct. **No 60 FPS hardware claim is made.** Latency and command throughput are measured, and the diagnostic performs ten read-only identification requests. An ACK is not proof of a physical color change.

The visual test visits all 77 indices at approximately 0.8 seconds per LED and requires a connected verified device. Observe the keyboard yourself. Stop returns to preview and suspends sync. Native QMK controls expose effect ID, brightness, speed and HSV; native settings can be read back. No permanent-save or EEPROM command is emitted.

On normal exit, a session that wrote custom lighting attempts to return to native QMK. A read-only session leaves existing custom mode alone. An abrupt crash cannot guarantee cleanup; reopen the app and choose native effects, or disconnect/reconnect the keyboard.

## Tests and build

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe tests\ui_check.py
.\build.ps1
```

`tests/ui_check.py` requires installed Microsoft Edge. It runs the real frontend with the real **offline** Python controller through a Playwright bridge. No fake connected-device state is used. Add `--screenshots` to regenerate documentation captures.

`main.py --smoke-test --data-dir PATH` opens actual WebView2 in offline mode, verifies bridge readiness and the 67/10 element counts, writes `smoke-test.json` to PATH, then exits. This runs on an interactive Windows desktop.

`python tests/windows_smoke.py [path-to-exe]` also enforces a 40-second process-exit timeout and checks the saved profile. Without an executable argument it tests the Python source. This catches shutdown/message-loop regressions that a startup marker alone cannot detect.

Build output: `dist/M67-RGB-Studio/`. PyInstaller one-folder distribution includes Python and application dependencies; WebView2 is still required. `build.ps1 -Python PATH -SkipInstall` can reuse an existing build environment. `.github/workflows/windows.yml` tests and builds Windows artifacts; GitHub workflow execution itself is not claimed until run on GitHub.

See [validation](docs/validation.md) for what was actually executed and its limits, [architecture](docs/architecture.md), [protocol](docs/protocol.md), [firmware provenance](docs/firmware.md), and [recovery](docs/recovery.md).

## License and credits

Application: **GPL-2.0-or-later**, see [LICENSE](LICENSE). The copied QMK keymap retains its original copyright and SPDX notice. Credit to **jonylee1986 / jonylee@hfd** for the [XVX M67 QMK port](https://github.com/jonylee1986/qmk_firmware_master/tree/xvx_m67/keyboards/xvx/m67), the [QMK project](https://qmk.fm), and the developer of the supplied v0.1/V2 baseline. No personal authorship name is inferred for that baseline.

See [third-party notices](THIRD_PARTY_NOTICES.md) and `licenses/` for bundled notices. The source repository excludes binary firmware and personal backups. Firmware-enabled releases must include the verified custom V2 binary and the reconstructed complete QMK source archive alongside the standalone EXE. Do not distribute factory backups.

## Smooth experimental edition
See [LIRE-MOI-SMOOTH.md](LIRE-MOI-SMOOTH.md) for updated launch, V3 protocol and validation limits. Earlier screenshots and validation logs describe the original Next edition.

## Introduction and credits

The optional, silent 2.8-second local MP4 intro uses original motion graphics and can be skipped with Escape or the on-screen button. Windows startup and smoke tests skip it. The Credits page identifies project creator **twyr2 (Discord) / Ylermin (GitHub)** and acknowledges QMK, XVX, original contributors and AI-assisted development. No external video or audio is downloaded.

## Guided installation (v1.3.0, local test)
The guided installer uses `resources/firmware/xvx_m67_rgb_v2.bin` when present, verifies its SHA-256, requires explicit hardware and recovery confirmation, then uses the locally installed QMK Toolbox WB32 utility. The firmware is never flashed at startup. The V1.5 release workflow verifies the exact tested image and packages the recorded corresponding QMK source before embedding it in the executable. Source packaging and physical installation remain subject to validation. USB DFU identity alone cannot establish PCB compatibility. Windows installation and physical recovery remain unvalidated.

## V1.4.0 — experimental autonomous firmware effects
The V4 source adds eight on-device effects (rainbow, horizontal, vertical, breathing, ocean, aurora, plasma, scanner). They are approximations of the host effects, not pixel-identical. The app transmits parameters once on change, not RGB frames. Breathing and scanner use the first profile color. Other effects continue to stream using V2 or V3 transport. V4 requests a 4 ms QMK LED flush interval (250 Hz nominal scheduling target); actual physical frequency is unmeasured and depends on QMK, the MCU and WS2812 driver. No 240 Hz claim. The V4 binary is NOT included or installed by the V2 assistant. See [V4 build and test](docs/v4.md). The introduction now uses SVG/CSS, no video decoder. Host generation targets 120 Hz, not a physical refresh guarantee.
