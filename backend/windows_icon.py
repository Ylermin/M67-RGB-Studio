"""Native window identity for the Python source and packaged Windows app."""
import sys
import logging

log = logging.getLogger(__name__)


def set_app_id():
    if sys.platform == 'win32':
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('Ylermin.M67RGBStudio')
        except Exception:
            log.debug('AppUserModelID unavailable', exc_info=True)


def set_window_icon(title, path):
    if sys.platform != 'win32':
        return
    try:
        import ctypes as c
        from ctypes import wintypes as w
        import os
        u = c.windll.user32
        u.FindWindowW.argtypes = [w.LPCWSTR, w.LPCWSTR]
        u.FindWindowW.restype = w.HWND
        u.GetWindowThreadProcessId.argtypes = [w.HWND, c.POINTER(w.DWORD)]
        u.GetWindowThreadProcessId.restype = w.DWORD
        u.LoadImageW.argtypes = [w.HINSTANCE, w.LPCWSTR, w.UINT, c.c_int, c.c_int, w.UINT]
        u.LoadImageW.restype = w.HANDLE
        u.SendMessageW.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM]
        u.SendMessageW.restype = c.c_ssize_t
        hwnd = u.FindWindowW(None, title)
        pid = w.DWORD()
        if not hwnd or not u.GetWindowThreadProcessId(hwnd, c.byref(pid)) or pid.value != os.getpid():
            return
        # Keep icon handles valid for the lifetime of this window.
        for kind, size in ((0, 16), (1, 32)):
            icon = u.LoadImageW(None, str(path), 1, size, size, 0x10)
            if icon:
                u.SendMessageW(hwnd, 0x80, kind, icon)
    except Exception:
        log.debug('Native icon unavailable', exc_info=True)
