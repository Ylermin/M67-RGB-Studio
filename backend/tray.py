"""Optional visible Windows notification-area controller and local preference."""
import json
import logging
import os
import sys
import threading
from pathlib import Path

log = logging.getLogger(__name__)


class Tray:
    def __init__(self, path, icon_path, show, quit_app):
        self.path = Path(path)
        self.icon_path = icon_path
        self.show = show
        self.quit_app = quit_app
        self.ready = threading.Event()
        self.icon = None
        self.thread = None
        self.notified = False
        self.enabled = True
        try:
            value = json.loads(self.path.read_text(encoding='utf-8')).get('close_to_tray')
            if type(value) is bool:
                self.enabled = value
        except (OSError, ValueError, AttributeError):
            pass

    def status(self):
        return {'supported': sys.platform == 'win32' and self.ready.is_set(), 'enabled': self.enabled}

    def set_enabled(self, value):
        if type(value) is not bool:
            raise ValueError('Expected boolean')
        if not self.ready.is_set():
            raise RuntimeError('Notification area unavailable')
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix('.tmp')
        temp.write_text(json.dumps({'close_to_tray': value}), encoding='utf-8')
        os.replace(temp, self.path)
        self.enabled = value
        return self.status()

    def start(self):
        if sys.platform != 'win32' or self.thread is not None:
            return
        def run():
            try:
                import pystray
                from PIL import Image
                with Image.open(self.icon_path) as source:
                    image = source.convert('RGBA')
                self.icon = pystray.Icon('M67RGBStudio', image, 'M67 RGB Studio', pystray.Menu(
                    pystray.MenuItem('Ouvrir M67 RGB Studio', lambda *_: self.show(), default=True),
                    pystray.MenuItem('Quitter', lambda *_: self.quit_app())))
                def setup(icon):
                    icon.visible = True
                    self.ready.set()
                self.icon.run(setup=setup)
            except Exception:
                log.exception('Notification area unavailable')
            finally:
                self.ready.clear()
        self.thread = threading.Thread(target=run, daemon=True, name='M67-tray')
        self.thread.start()

    def should_hide(self):
        return self.enabled and self.ready.is_set()

    def notify_hidden(self):
        if not self.notified and self.ready.is_set():
            self.notified = True
            try:
                self.icon.notify('Vos effets RGB restent actifs. Ouvrez ou quittez le studio depuis son icône.', 'M67 RGB Studio')
            except Exception:
                log.debug('Tray notification unavailable', exc_info=True)

    def stop(self):
        self.ready.clear()
        if self.icon is not None:
            try:
                self.icon.stop()
            except Exception:
                log.debug('Tray stop failed', exc_info=True)
