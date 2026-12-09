# M67 RGB V2 protocol

Verified against the owner's local `keyboards/xvx/m67/keymaps/rgb_v2/keymap.c`; the firmware source is copied byte-for-byte into `firmware/keymap.c`. It is not modified or flashed by this application.

HIDAPI writes **33 bytes**: report ID `00` followed by a zero-padded **32-byte payload**. Read **32 bytes**, without a report ID. Transport selects VID `FFFE`, PID `0082`, usage page `FF60`, usage `61`, interface 1 (or API value -1 when not reported). Protocol requests use VIA custom get `08` and set `07`. VIA protocol version: 12. USB's declared 1 ms polling interval is not a guaranteed command round-trip time.

| Payload prefix | Meaning | Response |
| --- | --- | --- |
| `08 00 10` | Identify | byte 3 = 2, byte 4 = 77, byte 5 = custom active |
| `07 00 11 01` | Enable custom buffer output | Echo prefix |
| `07 00 11 00` | Return to native QMK | Echo prefix |
| `07 00 12 ii rr gg bb` | Set LED 0–76 | Echo prefix |
| `08 00 12 ii` | Read custom buffer LED | bytes 4/5/6 = RGB, byte 3 = index |
| `07 00 13 rr gg bb` | Fill 77 LEDs | Echo prefix |

The firmware checks length >= 8; all requests therefore use a full zero-padded report even for short command prefixes. Unsupported requests set byte 0 to `FF`. The host checks a complete 32-byte response and the first three echoed bytes; individual LED reads also verify the index. Timeout is 500 ms per transaction. A failed request closes the HID handle and retries connection after two seconds, validating firmware again. Old explicit control requests are discarded on errors; the latest desired RGB frame remains available if sync was enabled.

RGB is RAM state. No EEPROM save opcode is sent. The custom indicators callback writes its stored buffer with `rgb_matrix_set_color()` and returns false. The app scales output itself to the configured ceiling (default 100, hard maximum 160 from keyboard.json): `round(input * ceiling / 255 * brightness)`. This is a conservative software limit, not a calibrated power guarantee.

## Native RGB Matrix

Channel `03`, get `08 03 pp`, set `07 03 pp value...`.

| Parameter | Meaning | Bytes |
| --- | --- | --- |
| 01 | Brightness | 1 |
| 02 | Native effect (0 disables) | 1 |
| 03 | Speed | 1 |
| 04 | Hue and saturation | 2 |

Read values begin at response byte 3. Native brightness is a normalized VIA byte (0–255), rescaled by QMK to `RGB_MATRIX_MAXIMUM_BRIGHTNESS`; it is not the custom buffer channel ceiling. Native set handlers use QMK `noeeprom` calls. Source references: [via.c](https://github.com/jonylee1986/qmk_firmware_master/blob/xvx_m67/quantum/via.c), [via.h](https://github.com/jonylee1986/qmk_firmware_master/blob/xvx_m67/quantum/via.h).

No bulk arbitrary-frame write, key-event feed, audio command or firmware flashing command exists in this protocol. Animations are host-generated. Correct acknowledgements/readback only validate communication and stored state; a person must verify the physical light.
