import copy
import json
import os
from pathlib import Path
import re
import threading
import uuid
from .protocol import colors_valid

from .animations import EXTRA

EFFECTS = ['static', 'rainbow', 'horizontal', 'vertical', 'breathing', 'gradient', 'comet', 'rain', 'random', 'timeline', 'reactive', 'music'] + list(EXTRA)


def validate(data):
    if not isinstance(data, dict) or data.get('version') != 2:
        raise ValueError('Expected a version 2 profile')
    colors_valid(data.get('colors'))
    data = copy.deepcopy(data)
    data['name'] = str(data.get('name', 'Imported profile'))[:80] or 'Untitled'
    data['effect'] = data.get('effect', 'static')
    if data['effect'] not in EFFECTS:
        raise ValueError('Unknown animation')
    for key, default, low, high in [('speed', 1, .1, 5), ('brightness', .8, 0, 1), ('intensity', 1, 0, 1), ('ceiling', 100, 1, 160)]:
        v = data.get(key, default)
        if type(v) not in (int, float) or not low <= v <= high:
            raise ValueError(f'Invalid {key}')
        data[key] = v
    data['direction'] = -1 if data.get('direction', 1) == -1 else 1
    data['application'] = str(data.get('application', ''))[:260].strip().lower()
    if data['application'] and (not data['application'].endswith('.exe') or any(c in data['application'] for c in '/\\')):
        raise ValueError('Use an executable name, for example game.exe')
    frames = data.get('frames', [])
    if not isinstance(frames, list) or len(frames) > 60:
        raise ValueError('Timeline supports up to 60 frames')
    for frame in frames:
        if not isinstance(frame, dict) or type(frame.get('time')) not in (float, int) or not 0 <= frame['time'] <= 60:
            raise ValueError('Timeline times must be between 0 and 60 seconds')
        colors_valid(frame.get('colors'))
    frames.sort(key=lambda f: f['time'])
    if len({f['time'] for f in frames}) != len(frames):
        raise ValueError('Timeline frames need unique times')
    data['frames'] = frames
    favorites = data.get('favorites', ['#b2ff77', '#8e75ff', '#ff578a', '#45cfff'])
    if not isinstance(favorites, list) or len(favorites) > 24 or any(not isinstance(c, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', c) for c in favorites):
        raise ValueError('Invalid favorite colors')
    data['favorites'] = favorites
    return data


class Profiles:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()

    def _path(self, identifier):
        if not isinstance(identifier, str) or not re.fullmatch(r'[0-9a-f]{32}', identifier):
            raise ValueError('Invalid profile identifier')
        return self.directory / f'{identifier}.json'

    def save(self, data, identifier=None):
        data = validate(data)
        identifier = identifier or uuid.uuid4().hex
        path = self._path(identifier)
        data['id'] = identifier
        with self.lock:
            temp = path.with_suffix('.tmp')
            temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
            os.replace(temp, path)
        return data

    def all(self):
        result = []
        with self.lock:
            for path in self.directory.glob('*.json'):
                try:
                    data = validate(json.loads(path.read_text(encoding='utf-8')))
                    self._path(path.stem)
                    data['id'] = path.stem
                    result.append(data)
                except (ValueError, OSError, TypeError, KeyError):
                    continue
        return sorted(result, key=lambda p: p['name'].lower())

    def delete(self, identifier):
        with self.lock:
            self._path(identifier).unlink(missing_ok=True)
