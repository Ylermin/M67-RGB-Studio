import copy
import json
from pathlib import Path
import pytest
from backend.mapping import load_mapping
from backend.profiles import Profiles, validate

ROOT = Path(__file__).resolve().parents[1]


def sample():
    return dict(version=2, name='Test', colors=[[20, 40, 60] for _ in range(77)])


def test_official_mapping():
    mapping = load_mapping(ROOT / 'resources' / 'keyboard.json')
    assert len(mapping) == 77
    assert len([k for k in mapping if k['extra']]) == 10
    assert [mapping[i]['label'] for i in [29, 33, 34, 35]] == ['W', 'A', 'S', 'D']
    assert mapping[29]['x'] == 2.5
    assert mapping[69]['w'] == 6.25
    assert mapping[17]['x'] > mapping[31]['x']
    assert len({tuple(k['matrix']) for k in mapping if k['matrix']}) == 67


def test_legacy_profile_and_atomic_save(tmp_path):
    store = Profiles(tmp_path)
    p = store.save(sample())
    assert store.all() == [p]
    p['name'] = 'Changed'
    store.save(p, p['id'])
    assert len(store.all()) == 1 and store.all()[0]['name'] == 'Changed'
    assert not list(tmp_path.glob('*.tmp'))
    store.delete(p['id'])
    assert store.all() == []


@pytest.mark.parametrize('identifier', ['../escape', 'C:\\bad', '', 'A' * 32, None])
def test_paths_cannot_escape(tmp_path, identifier):
    with pytest.raises(ValueError):
        Profiles(tmp_path).delete(identifier)


@pytest.mark.parametrize('key,value', [('colors', [[0, 0, 0]]), ('version', 1), ('effect', 'fake'), ('speed', float('nan')), ('brightness', 2), ('ceiling', 161), ('favorites', ['bad']), ('application', '../game.exe'), ('frames', [{'time': 0, 'colors': []}])])
def test_malformed_profiles(key, value):
    p = sample()
    p[key] = value
    with pytest.raises(ValueError):
        validate(p)


def test_corrupt_file_does_not_hide_valid_profile(tmp_path):
    store = Profiles(tmp_path)
    p = store.save(sample())
    (tmp_path / 'broken.json').write_text('{')
    assert store.all() == [p]


def test_timeline_validation():
    p = sample()
    p['frames'] = [dict(time=2, colors=p['colors']), dict(time=0, colors=p['colors'])]
    assert [f['time'] for f in validate(p)['frames']] == [0, 2]
    p['frames'][0]['time'] = 0
    with pytest.raises(ValueError):
        validate(p)
