from backend import startup

def test_startup_command(monkeypatch):
    monkeypatch.setattr(startup.sys, 'frozen', True, raising=False)
    monkeypatch.setattr(startup.sys, 'executable', r'C:\Program Files\M67\M67-RGB-Studio.exe')
    assert startup.command() == '"C:\\Program Files\\M67\\M67-RGB-Studio.exe" --startup'

def test_unsupported(monkeypatch):
    monkeypatch.setattr(startup.sys, 'platform', 'linux')
    assert startup.status() == {'supported': False, 'enabled': False}
