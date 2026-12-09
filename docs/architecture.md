# Architecture and data boundaries

- `main.py`: CLI, WebView2 window, lifecycle and offline startup check.
- `backend/protocol.py`: report framing, ACK validation, RGB validation and output scaling.
- `backend/device.py`: exclusive HID handle owner; 16-slot control queue; latest-frame mailbox; round-robin changed-LED writes; identity gate, reconnect, diagnostics and measured throughput.
- `backend/mapping.py`: joins official matrix coordinates to physical layout; the source array order is the LED index.
- `backend/controller.py`: state orchestration and adaptive effect loop; no HID calls on the UI thread.
- `backend/animations.py`: pure procedural renderer and keyframe interpolation, independently testable.
- `backend/profiles.py`: schema validation, bounded frames, path-safe UUID filenames, atomic replacement.
- `backend/audio.py`: WASAPI capture thread/callback; scalar RMS envelope only.
- `backend/integrations.py`: opt-in foreground executable matching and transient virtual-key activity.
- `backend/bridge.py`: validated commands and native file dialogs exposed to the local web frontend.
- `frontend/`: plain HTML/CSS/JavaScript with SVG keys, no remote web assets, framework or build-time npm requirement.

The frontend polls serialized state at 10 Hz; the effect engine targets up to 30 Hz offline and backs off according to HID latency while syncing. These are software production intervals, not a physical frame guarantee. The transport is bounded by the firmware's per-command acknowledgements. A uniform frame can use the existing fill command.

The renderer's latest frame replaces any older pending frame. Within HID, a rotating cursor services at most eight differing LED writes per iteration so continuously changing early indices do not starve late indices. The mode-enable command is sent only once all LED positions have known data. Native/read controls suspend custom streaming before entering the queue. Disconnects invalidate the sent cache; reconnect resends the latest target when synchronization remains opted in.

No browser-facing arbitrary shell command, network access, remote document loading or unrestricted file-read API is exposed. Import/export paths come from native file dialogs. The WebView uses local resources and a restrictive content policy, with inline/eval allowances needed by the PyWebView bridge. The application's own code performs no outbound telemetry. WebView2 runtime behavior is controlled by Microsoft's runtime.

Audio/key permissions and synchronization are session-only and off at launch. Profiles store colors and effect parameters, not input history, captured PCM, consent state or device handles. No global keyboard hook is installed; GetAsyncKeyState is sampled only for reactive playback.
