import copy
import json
import time
from pathlib import Path
from .profiles import validate
from .animations import AUDIO, REACTIVE


class Bridge:
    def __init__(self, controller):
        self._controller = controller
        self._window = None

    def bootstrap(self):
        c = self._controller
        return dict(mapping=c.mapping, profiles=c.profiles.all(), state=c.state())

    def state(self):
        return self._controller.state()

    def action(self, name, data=None):
        c = self._controller
        try:
            if name in ('read', 'native', 'read_native', 'diagnostic') and not c.device.snapshot()['connected']:
                raise ValueError('Connect a V2 keyboard before sending this command')
            if name in ('update', 'preview'):
                return dict(ok=True, profile=c.update(data, persist=name == 'update'))
            if name == 'sync':
                c.device.set_sync(bool(data))
            elif name == 'play':
                if data and c.profile['effect'] in AUDIO and not c.audio_allowed:
                    raise ValueError('Enable local audio capture first')
                if data and c.profile['effect'] in REACTIVE and not c.reactive_allowed:
                    raise ValueError('Enable transient key activity first')
                c.playing = bool(data)
                if data:
                    c.started = time.monotonic()
                    c.reactive.clear()
            elif name == 'read':
                c.playing = False
                c.visual_test = None
                c.device.enqueue('read')
            elif name == 'native':
                c.playing = False
                c.visual_test = None
                values = None
                if data:
                    for key in ('brightness', 'effect', 'speed', 'hue', 'saturation'):
                        if type(data.get(key)) is not int or not 0 <= data[key] <= 255:
                            raise ValueError('Native values must be bytes')
                    if data['effect'] > 17:
                        raise ValueError('Effect must be 0–17 for the supplied firmware')
                    values = [(1, [data['brightness']]), (2, [data['effect']]), (3, [data['speed']]),
                              (4, [data['hue'], data['saturation']])]
                c.device.enqueue('native', values)
            elif name == 'diagnostic':
                c.device.enqueue('diagnostic')
            elif name == 'read_native':
                c.device.enqueue('read_native')
            elif name == 'visual_test':
                if data and not c.device.snapshot()['connected']:
                    raise ValueError('Connect a V2 keyboard before running the physical LED test')
                c.playing = False
                c.test_started = time.monotonic()
                c.visual_test = 0 if data else None
                c.device.set_sync(bool(data))
            elif name == 'audio':
                c.audio_allowed = bool(data)
                if not data:
                    c.audio.stop()
                elif c.audio.status.startswith('Audio unavailable'):
                    c.audio.status = 'Audio capture off'
            elif name == 'reactive':
                c.reactive_allowed = bool(data)
                if not data:
                    c.reactive.clear()
            elif name == 'auto_profiles':
                c.auto_profiles = bool(data)
            elif name == 'load':
                c.load(data)
            elif name in ('create', 'duplicate'):
                profile = copy.deepcopy(c.profile)
                profile['name'] = 'New profile' if name == 'create' else profile['name'] + ' copy'
                if name == 'create':
                    profile.update(colors=[[0, 0, 0] for _ in range(77)], effect='static', frames=[], application='')
                profile = c.profiles.save(profile)
                c.load(profile['id'])
            elif name == 'delete':
                profiles = c.profiles.all()
                if len(profiles) < 2:
                    raise ValueError('Keep at least one profile')
                c.profiles.delete(data)
                if c.profile['id'] == data:
                    c.load(next(p['id'] for p in profiles if p['id'] != data))
            elif name in ('import', 'export'):
                import webview
                if self._window is None:
                    raise RuntimeError('Native file dialogs require the desktop application')
                if name == 'import':
                    paths = self._window.create_file_dialog(webview.FileDialog.OPEN, file_types=('JSON profiles (*.json)',))
                    if paths:
                        path = Path(paths[0])
                        if path.stat().st_size > 2_000_000:
                            raise ValueError('Profile exceeds 2 MB')
                        profile = c.profiles.save(validate(json.loads(path.read_text(encoding='utf-8-sig'))))
                        c.load(profile['id'])
                else:
                    path = self._window.create_file_dialog(webview.FileDialog.SAVE, save_filename='M67-profile.json', file_types=('JSON profiles (*.json)',))
                    if path:
                        path = path[0] if isinstance(path, (tuple, list)) else path
                        Path(path).write_text(json.dumps(c.profile, indent=2, ensure_ascii=False), encoding='utf-8')
            else:
                raise ValueError('Unknown action')
            return dict(ok=True, profiles=c.profiles.all(), state=c.state())
        except Exception as exc:
            return dict(ok=False, error=str(exc))
