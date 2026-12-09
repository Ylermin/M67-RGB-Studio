from backend.tray import Tray
import pytest


def make_tray(tmp_path):
    return Tray(tmp_path / 'window-settings.json', tmp_path / 'icon.ico', lambda: None, lambda: None)


def test_tray_requires_visible_icon(tmp_path):
    tray = make_tray(tmp_path)
    assert not tray.should_hide()
    tray.ready.set()
    assert tray.should_hide()
    tray.ready.clear()
    assert not tray.should_hide()


def test_tray_preferences_persist(tmp_path):
    tray = make_tray(tmp_path)
    tray.ready.set()
    tray.set_enabled(False)
    assert not tray.should_hide()
    assert not make_tray(tmp_path).enabled
    tray.set_enabled(True)
    assert make_tray(tmp_path).enabled
    with pytest.raises(ValueError):
        tray.set_enabled('true')


def test_invalid_settings_and_unavailable_tray(tmp_path):
    path = tmp_path / 'window-settings.json'
    path.write_text('broken')
    tray = make_tray(tmp_path)
    assert tray.enabled
    assert not tray.should_hide()
    with pytest.raises(RuntimeError):
        tray.set_enabled(False)
