"""M67 RGB Studio Next — unofficial. Explicitly confirmed firmware installation only."""
import argparse
import os
from pathlib import Path
import sys
import threading


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--startup', action='store_true', help='Skip startup animation')
    parser.add_argument('--offline', action='store_true', help='Do not open HID devices')
    parser.add_argument('--data-dir', type=Path, help='Use a separate profile directory')
    parser.add_argument('--smoke-test', action='store_true', help='Open WebView2 offline, verify bridge, then exit')
    args = parser.parse_args()
    from backend.windows_icon import set_app_id, set_window_icon
    from backend.tray import Tray
    set_app_id()
    import webview
    from backend.controller import Controller
    from backend.bridge import Bridge
    root = Path(getattr(sys, '_MEIPASS', Path(__file__).parent))
    data = args.data_dir or Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'M67RGBStudioSmooth'
    c = Controller(root / 'resources', data, args.offline or args.smoke_test)
    api = Bridge(c)
    title = 'M67 RGB Studio Smooth'
    api._skip_intro = args.startup or args.smoke_test
    window = webview.create_window(title, str(root / 'frontend' / 'index.html'), js_api=api,
                                   width=1440, height=920, min_size=(1024, 720), background_color='#101113')
    api._window = window
    close_state = {'saving': False, 'ready': False, 'quit': False}
    lock = threading.RLock()

    def show_window():
        window.show()
        window.restore()

    def quit_app():
        with lock:
            close_state['quit'] = True
        window.destroy()

    tray = Tray(data / 'window-settings.json', root / 'resources' / 'app.ico', show_window, quit_app)
    api._tray = tray

    def save_on_close():
        if api._installer.running:
            return False
        # Never wait for JS or call blocking UI methods inside FormClosing.
        with lock:
            if close_state['ready']:
                return True
            if close_state['saving']:
                return False
            close_state['saving'] = True
        def finish_close():
            try:
                latest = window.evaluate_js('window.studioProfileForClose ? window.studioProfileForClose() : null')
                if latest:
                    c.update(latest)
            except Exception:
                pass
            with lock:
                hide = not close_state['quit'] and not args.smoke_test and tray.should_hide()
            if hide:
                try:
                    window.hide()
                    tray.notify_hidden()
                    with lock:
                        close_state['saving'] = False
                        quit_pending = close_state['quit']
                    if quit_pending:
                        window.destroy()
                    return
                except Exception:
                    pass  # If hiding fails, close normally rather than strand the app.
            with lock:
                close_state['ready'] = True
            window.destroy()
        threading.Thread(target=finish_close, name='M67-save-close', daemon=True).start()
        return False

    window.events.closing += save_on_close
    def on_started():
        set_window_icon(title, root / 'resources' / 'app.ico')
        if not args.smoke_test:
            tray.start()
    if args.smoke_test:
        def verify():
            import json
            import time
            deadline = time.monotonic() + 25
            result = None
            while time.monotonic() < deadline:
                try:
                    result = window.evaluate_js('({ready:window.studioReady===true,keys:document.querySelectorAll(".key").length,extra:document.querySelectorAll(".extra-led").length})')
                    if result and result.get('ready'):
                        break
                except Exception:
                    pass
                time.sleep(.2)
            (data / 'smoke-test.json').write_text(json.dumps(result), encoding='utf-8')
            window.destroy()
        window.events.loaded += lambda: __import__('threading').Thread(target=verify, daemon=True).start()
    try:
        webview.start(on_started, gui='edgechromium', icon=str(root / 'resources' / 'app.ico'))
    finally:
        tray.stop()
        c.close()


if __name__ == '__main__':
    main()
