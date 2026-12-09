# V1.4.0 Ultra Smooth (expérimentale)

Lancer.bat compile et démarre la nouvelle application. Compatible V2/V3. L’intro est vectorielle. Pour la fluidité physique maximale, V4 ajoute huit effets autonomes ; voir docs/v4.md. Le firmware V4 n’est ni compilé ni flashé ici. L’assistant installe uniquement V2. Les effets audio nécessitent la capture audio locale ; les effets réactifs nécessitent l’activation correspondante et des frappes. Aucun 240 Hz physique n’est garanti.

## v1.2.0 — Introduction et crédits

Vidéo locale de 2,8 s, sans son, à 60 FPS. Échap ou Passer pour la fermer ; Crédits pour la rejouer. Les démarrages Windows configurés avec la nouvelle version ignorent la vidéo. Désactiver puis réactiver le démarrage automatique pour actualiser une ancienne entrée.

Créateur : Discord twyr2 / GitHub Ylermin.

## v1.1.1 — Zone de notification

Lancer.bat compile maintenant le véritable EXE si nécessaire. La croix masque la fenêtre lorsque l’icône M67 est disponible ; les animations continuent. Double-cliquez sur l’icône ou choisissez Ouvrir. Quitter ferme complètement le logiciel. Réglage désactivable dans Périphérique. 100 tests automatisés réussis sous Linux ; vérification Windows à faire.

# M67 RGB Studio Smooth — experimental update

## Start on Windows
Extract this archive into a new directory. Close the old application and VIA. Run `Lancer.bat` (Python 3.13 and WebView2 required). The first launch installs dependencies. The new app uses a separate profile directory `%LOCALAPPDATA%\M67RGBStudioSmooth`; import existing JSON profiles if desired. Select an animation, start it, then enable synchronization. V2 works without flashing, but physical full-frame speed remains limited by individual writes.

## Optional V3 firmware (not compiled or tested on hardware here)
Keep the known-good V2 binary and original vendor backup. This is experimental and could make the keyboard unusable if recovery fails. Do not flash automatically. In QMK MSYS, run `bash /c/path/to/M67-RGB-Studio-Smooth/firmware/v3/build.sh` (replace the path). The script creates a separate rgb_v3 keymap in ~/qmk_firmware_master and compiles it, without flashing. It refuses to overwrite an existing rgb_v3. Verify the generated binary before using QMK Toolbox. If the keyboard fails to operate, restoration via DFU depends on the bootloader remaining accessible. The application accepts V2 and V3 (capability byte 1).

## V3 protocol
32-byte payloads, Windows zero report ID. Existing V2 commands preserved except version=3 and RGB output is capped at 160. INFO response byte 6 = 1. BEGIN `07 00 20 SEQ`; CHUNK `07 00 21 SEQ START COUNT RGB...` (1–8 LEDs); COMMIT `07 00 22 SEQ`. All 77 indices must be staged before commit. 12 packets per full frame. Incomplete frames are rejected. Colors are RAM-only. The firmware applies the committed buffer in the RGB indicator callback. No automatic flash or EEPROM writes during streaming.

## Changes and limits
50 effects including 38 new effects, monotonic 60 Hz render target, interpolated requestAnimationFrame preview, audio FFT bands, V2 coherent-frame scheduling, V3 staging, HID ACK frame rate metric. The V2 physical LEDs still update individually. V3 theoretical rate at 454 commands/s: 37.8 frames/s, not a measured physical result. Host-side tests use simulated HID; Windows GUI, audio capture, firmware compilation and physical timing require local validation. The inherited documentation/screenshots refer to the prior version. No Windows executable is included; run build.ps1 locally to package.
