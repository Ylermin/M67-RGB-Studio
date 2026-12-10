import pytest
from backend import firmware_install as f

def test_invalid_firmware(tmp_path):
    p=tmp_path/'wrong.bin';p.write_bytes(b'wrong')
    with pytest.raises(ValueError): f.checked_image(p)

def test_consent_required():
    with pytest.raises(ValueError): f.Installer().install('unused', False)

def test_exact_image_validation(tmp_path, monkeypatch):
    import hashlib
    data=b'example';p=tmp_path/'test.bin';p.write_bytes(data)
    monkeypatch.setattr(f,'SIZE',len(data));monkeypatch.setattr(f,'SHA256',hashlib.sha256(data).hexdigest())
    assert f.checked_image(p)==data


def test_v4_exact_image_validation(tmp_path, monkeypatch):
    import hashlib
    data=b'v4 example'; p=tmp_path/'v4.bin'; p.write_bytes(data)
    monkeypatch.setattr(f,'V4_SIZE',len(data))
    monkeypatch.setattr(f,'V4_SHA256',hashlib.sha256(data).hexdigest())
    assert f.checked_image(p,4)==data
    with pytest.raises(ValueError): f.checked_image(p,2)
    with pytest.raises(ValueError): f.checked_image(p,3)
    p.write_bytes(b'v4 corrupt')
    with pytest.raises(ValueError): f.checked_image(p,4)
