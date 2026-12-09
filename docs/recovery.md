# Recovery and troubleshooting

## Lighting or communication

1. Close VIA, browser HID connections and any other M67 studio instance.
2. Use **Périphérique → Revenir aux effets QMK**. This sends only `07 00 11 00`, restoring native effects in RAM.
3. If USB is unavailable, disconnect/reconnect the keyboard. V2 initializes `custom_rgb` to false at firmware startup. Native effects depend on the keyboard's existing settings; set a nonzero native brightness/effect if needed.
4. Reopen the app. In Device, check that firmware is V2 and LED count 77. Diagnostics use read-only identity requests. If version differs, the application blocks writes.
5. If the app will not start, verify WebView2 Runtime and run the Python source from a terminal to see a startup traceback. Preserve your `%LOCALAPPDATA%\M67RGBStudioSmooth\profiles` folder.

Profiles can be exported individually before changes. A malformed imported JSON is rejected. Invalid existing profile files are skipped so a corrupted file does not prevent valid profiles from loading; retain the corrupt file for manual recovery.

## Bootloader / firmware recovery

The provided hardware notes identify a **WB32 DFU** bootloader with VID/PID **342D:DFA0**. A device in DFU mode is not the Raw HID keyboard and cannot be controlled by this app.

The optional installer appears only when the custom protocol is rejected. Confirm the exact PCB revision and a proven recovery procedure, close VIA and Toolbox, disconnect all other DFU devices, then enter DFU using the method verified on your board. Select the separately supplied V2 image. The installer checks SHA-256 and size, requires exactly one WB32 DFU device, and invokes the installed QMK Toolbox WB32 CLI without protection removal or automatic retries. USB DFU identity alone cannot prove PCB compatibility. The user must verify the CLI output and reconnect the keyboard; a verified HID V2 response is required before RGB writes. Do not retry blindly on failure. No firmware image or factory backup is redistributed here. This installer has not been tested on physical hardware.
