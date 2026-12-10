"""Explicit local installation: tested V2 and experimental V4 DNA."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading

SHA256 = '529561f87509911a7a8327b1f17970f6d599dd551a004be8d889b2d0ea1364fd'
SIZE = 37420
V4_SIZE = 38932
V4_SHA256 = 'd63f5aafb0895d5a4403e6ab98b807273dd70c271979d74d0fb3614fdabbf85b'

def image_name(version):
    if type(version) is not int or version not in (2, 4):
        raise ValueError('Unsupported firmware version')
    return 'xvx_m67_rgb_v2.bin' if version == 2 else 'xvx_m67_rgb_v4_dna.bin'

def checked_image(path, version=2):
    image_name(version)
    size, digest = (SIZE, SHA256) if version == 2 else (V4_SIZE, V4_SHA256)
    with Path(path).open('rb') as f:
        data = f.read(size + 1)
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'Image V{version} non reconnue (taille ou SHA-256 incorrect).')
    return data

def tool_path():
    return Path(os.environ.get('LOCALAPPDATA', '')) / 'QMK' / 'Toolbox' / 'wb32-dfu-updater_cli.exe'

def dfu_count():
    ps = Path(os.environ.get('SystemRoot', r'C:\Windows')) / 'System32/WindowsPowerShell/v1.0/powershell.exe'
    command = "@(Get-PnpDevice -PresentOnly -ErrorAction Stop | Where-Object { $_.InstanceId -match '^USB\\\\VID_342D&PID_DFA0\\\\' }).Count"
    result = subprocess.run([str(ps), '-NoProfile', '-NonInteractive', '-Command', command], capture_output=True, text=True, timeout=15, check=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    return int(result.stdout.strip())

class Installer:
    def __init__(self):
        self.lock = threading.Lock()
        self.running = False

    def install(self, image, confirmed, version=2):
        if confirmed is not True:
            raise ValueError('Confirmation explicite requise.')
        if sys.platform != 'win32':
            raise RuntimeError('Installation disponible uniquement sous Windows.')
        if not self.lock.acquire(blocking=False):
            raise RuntimeError('Une installation est déjà en cours.')
        self.running = True
        try:
            data = checked_image(image, version)
            tool = tool_path()
            if not tool.is_file():
                raise RuntimeError('Installez QMK Toolbox avec son utilitaire WB32, puis fermez Toolbox.')
            if dfu_count() != 1:
                raise RuntimeError('Un seul périphérique WB32 DFU (342D:DFA0) doit être connecté.')
            with tempfile.TemporaryDirectory(prefix=f'm67-v{version}-') as tmp:
                target = Path(tmp) / image_name(version)
                target.write_bytes(data)
                if dfu_count() != 1:
                    raise RuntimeError('Périphérique DFU changé : installation annulée.')
                # No -t (read protection removal), no auto retry, no automatic reset.
                result = subprocess.run([str(tool), '-s', '0x08000000', '-D', str(target)], capture_output=True, text=True, errors='replace', cwd=str(tool.parent), creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
                log = (result.stdout + '\n' + result.stderr)[-6000:]
                return {'ok': result.returncode == 0, 'log': log, 'message': 'Outil terminé. Vérifiez son journal, rebranchez le clavier et attendez la détection du firmware sélectionné. Aucun succès physique présumé.' if result.returncode == 0 else 'Échec de l’outil. Ne relancez pas automatiquement ; consultez la procédure de récupération.'}
        finally:
            self.running = False
            self.lock.release()
