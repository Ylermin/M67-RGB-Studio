# V4 DNA installer — experimental

The V4 DNA extension and preparation script in firmware/v4/ match the source files used in the owner's local compilation. The supplied binary is 38,932 bytes, SHA-256 `d63f5aafb0895d5a4403e6ab98b807273dd70c271979d74d0fb3614fdabbf85b`. This hash identifies the candidate; it does not prove physical compatibility or a reproducible build.

Place that exact binary at resources/firmware/xvx_m67_rgb_v4_dna.bin. It is intentionally not fetched from an arbitrary URL. The Windows CI workflow verifies it and obtains the pinned V2 recovery image from release v1.5.0. The experimental standalone executable is provided as a workflow artifact, not a public release.

The device panel opens the firmware wizard. Select V2 (recovery) or V4 DNA (experimental). Confirm PCB KC65 REV1.0, recovery, and explicit flashing consent. Enter the proven WB32 DFU mode, close VIA/Toolbox, and require exactly one DFU device. No automatic flash.

After flashing, verify identity V4 / 77 LEDs / capability byte 3 / DNA marker D9, key operation, sleep/resume, brightness and recovery. DNA Helix uses native opcode 0x30 effect 9 only when the marker is present; older firmware uses the software preview/streaming fallback. Physical frame rate remains unmeasured.

Before any public release, validate the actual keyboard and record the precise QMK commit, submodule revisions, local modifications, and toolchain used for this binary. Provide corresponding complete QMK sources and license notices along with the binary and executable. The existing stable release workflow is intentionally unchanged pending those checks.

## Update discovery

On connection, a verified lower firmware version triggers an optional update banner whenever a newer hash-verified bundled image is available. The wizard preselects the newer version. Later hides the offer until reconnection; the device panel remains available. A startup request to the public GitHub releases API checks firmware asset version numbers for releases containing the Windows application. When a newer version is not bundled, users are directed to the Releases page to obtain an updated application; arbitrary downloaded firmware is never flashed. Network failure does not block the studio. The current experimental branch is not itself a public release.
