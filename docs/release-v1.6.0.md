## M67 RGB Studio v1.6.0 — Native Engine Update

### What's new
- Experimental V4 DNA firmware with native RGB processing, atomic frame transfers and DNA Helix.
- Automatic firmware version detection and optional update notifications.
- Guided V2 → V4 upgrades and V2 recovery in the same standalone application.
- Read-only GitHub release checks; no automatic firmware flashing.
- DFU bootloader instructions in the README.

### Download and install
Download `M67-RGB-Studio.exe` and launch it on Windows x64. Close VIA and other RGB tools. Connect a compatible keyboard. The firmware assistant offers the newer verified bundled image when available. Choose **Later** to keep your current firmware.

### Supported hardware and recovery
Experimental firmware is intended only for the wired XVX M67 JadeStone, PCB KC65 REV1.0, WB32FQ95. Keep the original backup and known-good V2 firmware. Confirm the PCB revision and recovery procedure before flashing. Install QMK Toolbox with WB32 support, close it, unplug the keyboard, hold Esc while reconnecting, then release Esc and verify exactly one WB32 DFU device (342D:DFA0). Never disconnect during flashing.

### Validation and source availability
The creator reports the updated application works; automated Windows tests passed on the preceding build. V4 is experimental, not validated across hardware revisions, and actual physical RGB refresh rate is unmeasured.

Both firmware binaries and reconstructed QMK source archives are included. The V4 source archive uses the exact distributed V4 patch scripts with the QMK revision recorded for V2. The owner's exact V4 base checkout has not been independently confirmed and a bit-for-bit rebuild has not been demonstrated.

The previous v1.5.0 release remains available.

Created by Ylermin / twyr2. Unofficial open-source project, not affiliated with XVX.
