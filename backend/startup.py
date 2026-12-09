"""User-controlled Windows startup entry; never requires administrator access."""
import sys
import subprocess
from pathlib import Path

NAME = "M67 RGB Studio"
KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"

def command():
    if getattr(sys, 'frozen', False):
        return subprocess.list2cmdline([sys.executable, '--startup'])
    exe = Path(sys.executable)
    gui = exe.with_name('pythonw.exe')
    return subprocess.list2cmdline([str(gui if gui.is_file() else exe), str(Path(__file__).resolve().parents[1] / 'main.py'), '--startup'])

def status():
    if sys.platform != 'win32':
        return {'supported': False, 'enabled': False}
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY) as key:
            value, _ = winreg.QueryValueEx(key, NAME)
        return {'supported': True, 'enabled': value == command(), 'stale': value != command()}
    except FileNotFoundError:
        return {'supported': True, 'enabled': False}

def set_enabled(enabled):
    if sys.platform != 'win32':
        raise RuntimeError('Windows only')
    if type(enabled) is not bool:
        raise ValueError('Expected boolean')
    import winreg
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, KEY, 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            winreg.SetValueEx(key, NAME, 0, winreg.REG_SZ, command())
        else:
            try:
                winreg.DeleteValue(key, NAME)
            except FileNotFoundError:
                pass
    return status()
