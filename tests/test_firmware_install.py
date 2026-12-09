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
