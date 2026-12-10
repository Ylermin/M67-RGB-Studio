import threading
import time
import pytest
from backend.device import Device
from backend.protocol import ProtocolError


class FakeHID:
    def __init__(self, version=2, dna=False):
        self.dna = dna
        self.version = version
        self.present = True
        self.writes = []
        self.owners = set()
        self.colors = [[0, 0, 0] for _ in range(77)]
        self.custom = False
        self.opens = 0
        self.pending = None
        self.seq = None
        self.seen = set()

    def enumerate(self, *args):
        return [dict(usage_page=0xFF60, usage=0x61, interface_number=1, path=b'fake')] if self.present else []

    def device(self):
        parent = self
        class Handle:
            def open_path(self, path):
                parent.opens += 1
            def write(self, payload):
                if not parent.present:
                    raise OSError('Disconnected')
                self.request = list(payload[1:])
                parent.writes.append(self.request)
                parent.owners.add(threading.get_ident())
                return len(payload)
            def read(self, length, timeout):
                r = self.request.copy()
                if r[:3] == [8, 0, 16]:
                    r[3:6] = [parent.version, 77, int(parent.custom)]
                    if parent.version == 3: r[6] = 1
                    if parent.version == 4:
                        r[6] = 3
                        if parent.dna: r[7] = 0xD9
                elif r[:3] == [7, 0, 32]:
                    parent.seq = r[3]; parent.pending = [None]*77; parent.seen.clear()
                elif r[:3] == [7, 0, 33]:
                    assert r[3] == parent.seq
                    for j in range(r[5]):
                        i = r[4]+j; parent.pending[i] = r[6+j*3:9+j*3]; parent.seen.add(i)
                elif r[:3] == [7, 0, 34]:
                    assert r[3] == parent.seq and len(parent.seen) == 77
                    parent.colors = parent.pending.copy()
                elif r[:3] == [7, 0, 18]:
                    parent.colors[r[3]] = r[4:7]
                elif r[:3] == [7, 0, 19]:
                    parent.colors = [r[3:6] for _ in range(77)]
                elif r[:3] == [8, 0, 18]:
                    r[4:7] = parent.colors[r[3]]
                elif r[:3] == [7, 0, 17]:
                    parent.custom = bool(r[3])
                return r
            def close(self):
                pass
        return Handle()


def wait_for(predicate, timeout=4):
    until = time.monotonic() + timeout
    while time.monotonic() < until:
        if predicate():
            return
        time.sleep(.01)
    assert predicate(), 'Timed out waiting for worker'


def test_verify_before_writes_and_single_owner():
    hid = FakeHID()
    d = Device(hid)
    d.submit_frame([[255, 0, 0] for _ in range(77)], 100)
    d.set_sync(True)
    d.start()
    try:
        wait_for(lambda: hid.custom)
        assert hid.writes[0][:3] == [8, 0, 16]
        assert hid.colors == [[100, 0, 0] for _ in range(77)]
        assert len(hid.owners) == 1 and threading.get_ident() not in hid.owners
        writes = len([p for p in hid.writes if p[0] == 7])
        d.submit_frame([[255, 0, 0] for _ in range(77)], 100)
        time.sleep(.1)
        assert len([p for p in hid.writes if p[0] == 7]) == writes
    finally:
        d.close()


def test_firmware_mismatch_never_writes():
    hid = FakeHID(version=1)
    d = Device(hid)
    d.set_sync(True)
    d.submit_frame([[255, 255, 255] for _ in range(77)])
    d.start()
    try:
        wait_for(lambda: d.status['errors'] > 0)
        assert not any(p[0] == 7 for p in hid.writes)
        assert not d.verified
    finally:
        d.close()


def test_queue_bounded_and_frames_coalesced():
    d = Device(FakeHID())
    for _ in range(16):
        d.enqueue('diagnostic')
    with pytest.raises(RuntimeError):
        d.enqueue('diagnostic')
    for i in range(1000):
        d.submit_frame([[i % 256, 0, 0] for _ in range(77)])
    assert len(d.target) == 77
    assert d.target[0][0] == round((999 % 256) * 100 / 255)


def test_native_cancels_pending_stream():
    hid = FakeHID()
    d = Device(hid)
    d.submit_frame([[255, 0, 0] for _ in range(77)])
    d.set_sync(True)
    d.start()
    try:
        wait_for(lambda: hid.custom)
        d.enqueue('native')
        wait_for(lambda: not hid.custom)
        marker = len(hid.writes)
        d.submit_frame([[0, 255, 0] for _ in range(77)])
        time.sleep(.1)
        assert not any(p[0] == 7 for p in hid.writes[marker:])
    finally:
        d.close()


def test_reconnect_revalidates_and_resends_latest():
    hid = FakeHID()
    d = Device(hid)
    d.start()
    try:
        wait_for(lambda: d.verified)
        hid.present = False
        d.enqueue('diagnostic')
        wait_for(lambda: not d.verified)
        d.submit_frame([[0, 255, 0] for _ in range(77)], 80)
        d.set_sync(True)
        hid.present = True
        wait_for(lambda: hid.custom)
        assert hid.opens >= 2
        assert hid.colors == [[0, 80, 0] for _ in range(77)]
    finally:
        d.close()


def test_read_back_and_diagnostic():
    hid = FakeHID()
    hid.colors[29] = [80, 0, 0]
    d = Device(hid)
    d.start()
    try:
        wait_for(lambda: d.verified)
        d.enqueue('read')
        wait_for(lambda: d.status['read_revision'] == 1)
        assert d.status['last_read'][29] == [80, 0, 0]
        d.enqueue('diagnostic')
        wait_for(lambda: d.status['diagnostic'] is not None)
        assert d.status['diagnostic']['physical_verified'] is False
    finally:
        d.close()


def test_read_only_session_preserves_existing_custom_mode():
    hid = FakeHID()
    hid.custom = True
    d = Device(hid)
    d.start()
    wait_for(lambda: d.verified)
    d.close()
    assert hid.custom
    assert not any(p[0] == 7 for p in hid.writes)


def test_global_fill_uses_existing_fill_opcode():
    hid = FakeHID()
    d = Device(hid)
    d.submit_frame([[0, 255, 0] for _ in range(77)], 80)
    d.set_sync(True)
    d.start()
    try:
        wait_for(lambda: hid.custom)
        assert any(p[:6] == [7, 0, 19, 0, 80, 0] for p in hid.writes)
        assert not any(p[:3] == [7, 0, 18] for p in hid.writes)
    finally:
        d.close()


def test_v3_full_frame_transaction():
    hid = FakeHID(version=3)
    d = Device(hid)
    colors = [[i, 255-i, i*2] for i in range(77)]
    d.submit_frame(colors, 100)
    d.set_sync(True)
    d.start()
    try:
        wait_for(lambda: hid.custom)
        assert hid.colors == [[round(v*100/255) for v in c] for c in colors]
        writes = [p for p in hid.writes if p[0] == 7]
        assert [p[2] for p in writes] == [32]+[33]*10+[34,17]
        assert all(p[5] <= 8 for p in writes if p[2] == 33)
    finally:
        d.close()


def test_v4_offloads_and_freezes_without_streaming():
    hid = FakeHID(4)
    d = Device(hid)
    d.start()
    try:
        wait_for(lambda: d.snapshot()['connected'])
        d.submit_native((1,45,80,0,120,200,80))
        d.submit_frame([[255,0,0] for _ in range(77)])
        d.set_sync(True)
        wait_for(lambda: d.snapshot()['native_effect'])
        assert any(r[:3] == [7,0,48] for r in hid.writes)
        assert not any(r[:3] == [7,0,33] for r in hid.writes)
        d.set_sync(False)
        wait_for(lambda: not d.snapshot()['native_effect'])
        assert any(r[:3] == [7,0,49] for r in hid.writes)
        d.submit_native(None)
        d.set_sync(True)
        wait_for(lambda: any(r[:3] == [7,0,34] for r in hid.writes))
    finally:
        d.close()


@pytest.mark.parametrize('dna', [True, False])
def test_dna_native_only_with_capability(dna):
    hid = FakeHID(4, dna=dna)
    d = Device(hid)
    d.submit_native((9,45,80,0,120,200,80))
    d.submit_frame([[255,0,0] for _ in range(77)])
    d.set_sync(True)
    d.start()
    try:
        wait_for(lambda: any(p[:3] == [7,0,48] for p in hid.writes) if dna else any(p[:3] == [7,0,34] for p in hid.writes))
        assert any(p[:4] == [7,0,48,9] for p in hid.writes) == dna
    finally:
        d.close()
