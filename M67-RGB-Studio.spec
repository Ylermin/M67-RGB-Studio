# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all, copy_metadata
audio_data, audio_bins, audio_hidden = collect_all('pyaudiowpatch')
a = Analysis(['main.py'], pathex=[], binaries=audio_bins,
             datas=[('frontend', 'frontend'), ('resources', 'resources'), ('LICENSE', '.'),
                    ('THIRD_PARTY_NOTICES.md', '.'), ('licenses', 'licenses')] + audio_data + copy_metadata('pystray') + copy_metadata('Pillow'),
             hiddenimports=audio_hidden + ['webview.platforms.edgechromium', 'hid', 'numpy', 'psutil', 'pystray._win32', 'PIL.IcoImagePlugin'],
             excludes=['tkinter', 'PyQt5', 'PyQt6', 'PySide6', 'pytest', 'playwright'], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='M67-RGB-Studio',
          debug=False, strip=False, upx=False, console=False, icon='resources/app.ico')
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='M67-RGB-Studio')
