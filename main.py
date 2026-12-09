"""M67 RGB Studio Next — unofficial. Never flashes firmware."""
import argparse
import os
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--offline', action='store_true', help='Do not open HID devices')
    parser.add_argument('--data-dir', type=Path, help='Use a separate profile directory')
    parser.add_argument('--smoke-test', action='store_true', help='Open WebView2 offline, verify bridge, then exit')
    args = parser.parse_args()
    import webview
    from backend.controller import Controller
    from backend.bridge import Bridge
    root = Path(getattr(sys, '_MEIPASS', Path(__file__).parent))
    data = args.data_dir or Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'M67RGBStudioSmooth'
    c = Controller(root / 'resources', data, args.offline or args.smoke_test)
    api = Bridge(c)
    window = webview.create_window('M67 RGB Studio Smooth', str(root / 'frontend' / 'index.html'), js_api=api,
                                   width=1440, height=920, min_size=(1024, 720), background_color='#101113')
    api._window = window
    close_state = {'saving': False, 'ready': False}
    def save_on_close():
        # FormClosing runs on WinForms' UI thread: cancel, then evaluate on a worker.
        # Waiting for JavaScript here would deadlock the WebView message loop.
        if close_state['ready']:
            return True
        if not close_state['saving']:
            close_state['saving'] = True
            def finish_close():
                try:
                    latest = window.evaluate_js('window.studioProfileForClose ? window.studioProfileForClose() : null')
                    if latest:
                        c.update(latest)
                except Exception:
                    pass  # The most recent valid atomic save remains intact.
                finally:
                    close_state['ready'] = True
                    window.destroy()
            __import__('threading').Thread(target=finish_close, name='M67-save-close', daemon=True).start()
        return False
    window.events.closing += save_on_close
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
        webview.start(gui='edgechromium', icon=str(root / 'resources' / 'app.ico'))
    finally:
        c.close()


if __name__ == '__main__':
    main()
