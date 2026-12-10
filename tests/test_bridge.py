from pathlib import Path
import time
from backend.controller import Controller
from backend.bridge import Bridge


def test_offline_crud_and_privacy_defaults(tmp_path):
    c = Controller(Path(__file__).resolve().parents[1] / 'resources', tmp_path, offline=True)
    api = Bridge(c)
    try:
        boot = api.bootstrap()
        assert not boot['state']['audio_allowed'] and not boot['state']['reactive_allowed']
        assert not boot['state']['device']['sync']
        original = c.profile['id']
        assert api.action('duplicate')['ok']
        assert c.profile['id'] != original and len(c.profiles.all()) == 2
        assert api.action('load', original)['ok']
        assert api.action('delete', original)['ok']
        assert not api.action('delete', c.profile['id'])['ok']
        assert not api.action('visual_test', True)['ok']
        assert not api.action('native', dict(effect=300))['ok']
        p = dict(c.profile, effect='music')
        assert api.action('update', p)['ok']
        assert not api.action('play', True)['ok']
        assert not api.action('update', dict(p, id=original))['ok']
    finally:
        c.close()
    assert not c.thread.is_alive() and not c.device.thread.is_alive()


def test_preview_is_live_but_disk_save_is_separate(tmp_path):
    c = Controller(Path(__file__).resolve().parents[1] / 'resources', tmp_path, offline=True)
    api = Bridge(c)
    try:
        p = dict(c.profile, name='Live edit')
        assert api.action('preview', p)['ok']
        assert c.profile['name'] == 'Live edit'
        assert c.profiles.all()[0]['name'] == 'Jadestone'
        assert api.action('update', p)['ok']
        assert c.profiles.all()[0]['name'] == 'Live edit'
    finally:
        c.close()


def test_app_matching_preserves_privacy_and_sync_choices(tmp_path, monkeypatch):
    monkeypatch.setattr('backend.controller.foreground_executable', lambda: 'game.exe')
    c = Controller(Path(__file__).resolve().parents[1] / 'resources', tmp_path, offline=True)
    try:
        p = c.profiles.save(dict(c.profile, name='Game', application='game.exe'))
        c.auto_profiles = True
        deadline = time.monotonic() + 2
        while c.profile['id'] != p['id'] and time.monotonic() < deadline:
            time.sleep(.02)
        assert c.profile['id'] == p['id']
        assert not c.device.sync and not c.audio_allowed and not c.reactive_allowed
    finally:
        c.close()


def test_locale_persists_and_rejects_invalid_values(tmp_path):
    c = Controller(Path(__file__).resolve().parents[1] / 'resources', tmp_path, offline=True)
    try:
        api = Bridge(c)
        assert api.bootstrap()['locale'] is None
        assert api.set_locale('zh-CN')['ok']
        assert Bridge(c).bootstrap()['locale'] == 'zh-CN'
        for invalid in ('../../test', '', None, [], 123):
            assert not api.set_locale(invalid)['ok']
        assert api.locale_status() == 'zh-CN'
        (tmp_path / 'locale.json').write_text('{"locale":[]}', encoding='utf-8')
        assert api.locale_status() is None
    finally:
        c.close()
