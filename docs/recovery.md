# Recovery and troubleshooting

## Lighting or communication

1. Close VIA, browser HID connections and any other M67 studio instance.
2. Use **Périphérique → Revenir aux effets QMK**. This sends only `07 00 11 00`, restoring native effects in RAM.
3. If USB is unavailable, disconnect/reconnect the keyboard. V2 initializes `custom_rgb` to false at firmware startup. Native effects depend on the keyboard's existing settings; set a nonzero native brightness/effect if needed.
4. Reopen the app. In Device, check that firmware is V2 and LED count 77. Diagnostics use read-only identity requests. If version differs, the application blocks writes.
5. If the app will not start, verify WebView2 Runtime and run the Python source from a terminal to see a startup traceback. Preserve your `%LOCALAPPDATA%\M67RGBStudioNext\profiles` folder.

Profiles can be exported individually before changes. A malformed imported JSON is rejected. Invalid existing profile files are skipped so a corrupted file does not prevent valid profiles from loading; retain the corrupt file for manual recovery.

## Bootloader / firmware recovery

The provided hardware notes identify a **WB32 DFU** bootloader with VID/PID **342D:DFA0**. A device in DFU mode is not the Raw HID keyboard and cannot be controlled by this app.

**There is no automatic flash/recovery button or executable in this project.** Use only the exact, previously proven WB32 recovery procedure and known-good image for your own PCB revision. The correct physical bootloader-entry method and flashing tool invocation were not supplied or revalidated for this build; no guessed key combination, driver replacement or generic STM32 command is provided.

Keep the known-working V2 image and original private backup outside public repositories. Do not substitute firmware for a similarly named M67 revision. If the known-good recovery process is not available, obtain it from the board vendor or the maintainer of your tested firmware before flashing. The desktop app does not alter any of these images.
