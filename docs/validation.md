# Validation record — 2026-12-09

## Automated software tests

**56 passed** under Python 3.13 on Windows. The suite covers exact report framing, invalid/short/rejected ACKs, firmware gating, bounded queue pressure, frame coalescing, repeated-frame suppression, native-mode cancellation, single-thread HID ownership, reconnect/re-identification, raw LED readback, diagnostic completion, read-only session preservation, existing global-fill opcode, official mapping, profile validation/path confinement/atomic saves, corruption tolerance, all effect output bounds, timeline interpolation, reactive fade, direction, offline bridge CRUD, separate live/disk updates, foreground profile matching and privacy defaults.

Fake HID objects are used for transport fault tests. They are test doubles, not proof of hardware behavior. The application never exposes a fake connected mode.

## Real frontend integration

`tests/ui_check.py` runs actual HTML/CSS/JavaScript in installed Microsoft Edge with the real offline Python controller. It verifies 67 SVG keys plus 10 auxiliary controls, rectangle/Ctrl selection, selection fill, undo/redo, pipette, brush, extra LEDs, timeline capture, effect playback, duplicate/rename/application metadata, autosave, explicit disconnected diagnostic error, and no horizontal overflow at 1024 px. No JavaScript errors were observed. Documentation images are captured from this running interface, not generated mockups.

Native PyWebView/WebView2 smoke tests were run for both Python source and the PyInstaller executable. Both returned:

```json
{"ready": true, "keys": 67, "extra": 10}
```

The compiled window was also visually inspected through Windows capture in offline mode. The original v0.1 application remained untouched.

Native inspection caught a synchronous final-save callback that could deadlock the WinForms closing event. It was changed to cancel the initial close, save on a worker while the WebView message loop remains responsive, then close normally. The final source and package are checked with `tests/windows_smoke.py`, which requires clean process termination, not merely a ready marker.

## Real device communication — read-only

HID enumeration found the M67 at VID/PID FFFE:0082, interface 1, usage FF60:61. Twenty identification commands against the actual connected keyboard returned firmware **2**, **77 LEDs**, and custom mode active. Measured identification latency: mean **2.20 ms**, min **1.97 ms**, max **4.03 ms**, approximately **454 identification commands/s** in this short run. See `hardware-readonly.json`.

These are real USB **reads**, not animated-frame measurements. Full-frame write throughput and end-to-end optical latency were not measured. No new firmware was flashed. No full 77-LED visual verification is claimed for this application build; the per-index visual test is available for the owner. The owner's earlier physical V2 results remain distinct from this validation run.

## Local audio

The actual WASAPI loopback capture worker was started for one second on this Windows machine. It opened successfully, then stopped and reset its scalar envelope to zero. No PCM file was produced. Music-to-LED optical synchronization was not physically assessed. Key-reactive rendering is covered by automated fade tests; system-wide typing behavior across games, keyboard layouts and other keyboard devices remains a manual acceptance check.

## Distribution

PyInstaller 6.22.3 completed a Windows x64 one-folder build. Its packaged WebView2 bridge was exercised as above. Python, application dependencies and licenses are bundled; Microsoft WebView2 Runtime is an external prerequisite. No firmware `.bin` is included. The package is unsigned and has no installer or automatic updater. GitHub Actions configuration is included but has not been run on GitHub in this task.

Known limitations are documented in the README: one reported physical PCB revision, virtual-key rather than per-device reactive input, amplitude-only music visualization, app profile matching at one-second intervals, raw readback brightness rescaling, and an approximate sequential visual-test interval. No buttons are placeholders for unimplemented functionality.
