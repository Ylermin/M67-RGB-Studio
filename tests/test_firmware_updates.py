from backend import firmware_updates as f


def release(*names, draft=False):
    return dict(draft=draft, assets=[dict(name=n, state='uploaded') for n in names])


def test_only_published_matching_assets():
    assert f.latest_version([
        release('M67-RGB-Studio.exe', 'xvx_m67_rgb_v2.bin'),
        release('M67-RGB-Studio.exe', 'xvx_m67_rgb_v4_dna.bin'),
        release('M67-RGB-Studio.exe', 'xvx_m67_rgb_v8.bin', draft=True),
        release('xvx_m67_rgb_v9.bin'),
        release('M67-RGB-Studio.exe', 'xvx_m67_rgb_v10.bin.exe'),
        None,
    ]) == 4


def test_invalid_metadata():
    assert f.latest_version(None) == 0
    assert f.latest_version({'message': 'rate limit'}) == 0
    assert f.latest_version([{'draft': False, 'assets': None}]) == 0


def test_network_failure(monkeypatch):
    def fail(*args, **kwargs):
        raise OSError('offline')
    monkeypatch.setattr(f, 'urlopen', fail)
    assert f.check_release() == 0
