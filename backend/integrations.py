"""Opt-in Windows activity. No text conversion, key logs or process history."""
import ctypes
import os


def foreground_executable():
    if os.name != 'nt':
        return ''
    from ctypes import wintypes
    import psutil
    user32 = ctypes.windll.user32
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(user32.GetForegroundWindow(), ctypes.byref(pid))
    try:
        return psutil.Process(pid.value).name().lower()
    except (psutil.Error, OSError):
        return ''


class Reactive:
    def __init__(self, mapping):
        self.previous = set()
        self.hits = {}
        names = {'Esc': 27, 'Backspace': 8, 'Tab': 9, 'Caps': 20, 'Enter': 13, 'Space': 32,
                 'Del': 46, 'PgUp': 33, 'PgDn': 34, 'End': 35, '←': 37, '↑': 38, '→': 39, '↓': 40,
                 '-': 189, '=': 187, '[': 219, ']': 221, '\\': 220, ';': 186, "'": 222, ',': 188, '.': 190, '/': 191}
        self.keys = {}
        for k in mapping:
            label = k['label']
            vk = ord(label) if len(label) == 1 and label.isascii() and label.isalnum() else names.get(label)
            if label == 'Shift':
                vk = 160 if k['matrix'][1] == 0 else 161
            if label == 'Ctrl':
                vk = 162
            if label == 'Win':
                vk = 91
            if label == 'Alt':
                vk = 164 if k['matrix'][1] == 2 else 165
            if vk:
                self.keys[k['index']] = vk

    def poll(self, t):
        if os.name == 'nt':
            down = {i for i, vk in self.keys.items() if ctypes.windll.user32.GetAsyncKeyState(vk) & 0x8000}
            for i in down - self.previous:
                self.hits[i] = t
            self.previous = down
        self.hits = {i: when for i, when in self.hits.items() if t - when < 10}
        return self.hits

    def clear(self):
        self.previous.clear()
        self.hits.clear()
