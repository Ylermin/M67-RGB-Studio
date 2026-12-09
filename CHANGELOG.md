## 1.4.0 experimental
- SVG/CSS intro, eight autonomous V4 effects, host 120 Hz target, reduced diagnostics DOM rebuilding, audio band reset and prerequisite hints. V4 build/physical validation pending.

# v1.3.0 — Firmware assistant and intro fallback

- WebM/MP4 intro with animated CSS fallback.
- Read-only firmware detection and explicit, guarded local V2 installation.
- No automatic flashing at startup.

# v1.2.0 — Introduction and credits

- Original 2.8-second 60 FPS local MP4 intro; skip and replay controls.
- Credits panel: twyr2 / Ylermin, QMK, XVX and development tools.
- Skip intro on Windows startup and smoke tests. Re-enable startup to refresh an old registry entry.

# v1.1.1 — Windows notification area

- Close to tray by default, configurable and saved locally.
- Restore and quit via branded tray icon, first-hide notification, safe normal-exit fallback.
- Explicit Windows application identity and native window icons.
- Launcher builds the branded executable when missing.
- 100 automated tests passed on Linux; native Windows verification pending.

# v1.1.0 — Startup and release preparation

- Optional Windows startup setting, reversible from the device panel.
- Consistent application branding and Windows executable name.
- Tag-triggered Windows prerelease build.
- Intro animation deferred.

# Changelog

## 1.0.0-next — 2026-12-09

- Rebuilt the v0.1 Tkinter interface as a local PyWebView/WebView2 desktop application.
- Generated 67-key SVG layout and 10 auxiliary LED controls from official matrix mapping.
- Added selection rectangle, Ctrl selection, brush, picker, RGB/HSV/HEX, favorites, undo/redo and autosave.
- Added asynchronous verified V2 HID, bounded controls, frame coalescing, differential sends, round-robin fairness, native controls, diagnostics and reconnect.
- Added twelve effect choices, timeline interpolation, opt-in WASAPI amplitude response and transient key-state response.
- Added validated profile import/export, duplication, thumbnails and opt-in foreground application matching.
- Added automated protocol/transport/profile/effect/bridge and real-offline UI checks, Windows build script, CI workflow and recovery documentation.
- Preserved original application and firmware; no automatic flashing, binary firmware redistribution or EEPROM writes.

## 1.3.0 (local test)
- Guided V2 installation with a bundled local image, explicit confirmation, DFU preflight and no manual BIN picker.
- Public binary redistribution remains pending complete corresponding QMK sources and physical validation.
