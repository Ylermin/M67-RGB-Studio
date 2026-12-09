"""Explicit, local-only installation of the physically tested V2 image."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading

SHA256 = '529561f87509911a7a8327b1f17970f6d599dd551a004be8d889b2d0ea1364fd'
SIZE = 37420

def checked_image(path):
    with Path(path).open('rb') as f:
        data = f.read(SIZE + 1)
    if len(data) != SIZE or hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError('Image V2 non reconnue (taille ou SHA-256 incorrect).')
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

    def install(self, image, confirmed):
        if confirmed is not True:
            raise ValueError('Confirmation explicite requise.')
        if sys.platform != 'win32':
            raise RuntimeError('Installation disponible uniquement sous Windows.')
        if not self.lock.acquire(blocking=False):
            raise RuntimeError('Une installation est déjà en cours.')
        self.running = True
        try:
            data = checked_image(image)
            tool = tool_path()
            if not tool.is_file():
                raise RuntimeError('Installez QMK Toolbox avec son utilitaire WB32, puis fermez Toolbox.')
            if dfu_count() != 1:
                raise RuntimeError('Un seul périphérique WB32 DFU (342D:DFA0) doit être connecté.')
            with tempfile.TemporaryDirectory(prefix='m67-v2-') as tmp:
                target = Path(tmp) / 'xvx_m67_rgb_v2.bin'
                target.write_bytes(data)
                if dfu_count() != 1:
                    raise RuntimeError('Périphérique DFU changé : installation annulée.')
                # No -t (read protection removal), no auto retry, no automatic reset.
                result = subprocess.run([str(tool), '-s', '0x08000000', '-D', str(target)], capture_output=True, text=True, errors='replace', cwd=str(tool.parent), creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
                log = (result.stdout + '\n' + result.stderr)[-6000:]
                return {'ok': result.returncode == 0, 'log': log, 'message': 'Outil terminé. Vérifiez son journal, rebranchez le clavier et attendez la détection V2. Aucun succès physique présumé.' if result.returncode == 0 else 'Échec de l’outil. Ne relancez pas automatiquement ; consultez la procédure de récupération.'}
        finally:
            self.running = False
            self.lock.release()
