# M67 RGB Studio — detailed user and developer guide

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

![Actual animation view in offline mode](screenshots/animations.png)

**Reactive:** explicitly enable transient key activity in Animations. Windows virtual-key state is sampled only while the reactive effect is playing. Only LED indices with short-lived fade timestamps exist in memory, cleared when disabled/stopped. No text conversion, file log or transmission. This is system-wide key state, not per-keyboard Raw Input: another keyboard can trigger it, very short taps can be missed, non-US layouts/remaps can differ, and Fn is firmware-only.

**Music:** explicitly enable local WASAPI loopback, choose Musique and start. The default Windows output device is sampled locally. Each callback computes a scalar RMS envelope; PCM is discarded without file recording or network transmission. The engine also supports band-driven effects; the exact audio behavior depends on the selected effect. Capture stops when music playback or consent stops, or the app closes. Device errors are shown; toggle the permission to retry after changing audio devices.

## Profiles

Create, duplicate, delete (keeping at least one), rename, import/export JSON through native dialogs, and preview miniature keyboards. v0.1 `{"version":2,"colors":[...]}` profiles are accepted with default settings. Imports are bounded to 2 MB, validated and assigned new IDs. Writes use atomic file replacement.

An optional executable basename such as `game.exe` associates a profile with the foreground application. Enable **Changer selon l’application active** to check once per second; switching to a matched application loads its profile. Unmatched apps leave the current profile active. No process history is stored. Association changes the profile, not privacy permission or sync consent. Preview/playback state remains under user control.

![Actual profiles view](screenshots/profiles.png)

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

Build output: `dist/M67-RGB-Studio/`. PyInstaller one-folder distribution includes Python and application dependencies; WebView2 is still required. `build.ps1 -Python PATH -SkipInstall` can reuse an existing build environment. `.github/workflows/windows.yml` tests and builds Windows artifacts; The release workflow builds the standalone executable separately.

See [validation](validation.md) for what was actually executed and its limits, [architecture](architecture.md), [protocol](protocol.md), [firmware provenance](firmware.md), and [recovery](recovery.md).

