"""One HID owner, bounded control queue and one coalesced latest frame."""
import queue
import threading
import time
from .protocol import packet, response, ProtocolError, CommandRejected, limited


class FirmwareRequired(ProtocolError):
    pass


class Device:
    def __init__(self, hid_module=None, offline=False):
        if hid_module is None and not offline:
            import hid as hid_module
        self.hid = hid_module
        self.offline = offline
        self.commands = queue.Queue(maxsize=16)
        self.lock = threading.RLock()
        self.wake = threading.Event()
        self.stop_event = threading.Event()
        self.handle = None
        self.verified = False
        self.sync = False
        self.mode = None
        self.owns_mode = False
        self.target = None
        self.sent = [None] * 77
        self.cursor = 0
        self.sequence = 0
        self.frame_count = 0
        self.v3 = False
        self.v4 = False
        self.v4_dna = False
        self.native_target = None
        self.native_sent = None
        self.v2_frame = None
        self.generation = 0
        self.status = dict(connected=False, firmware=None, firmware_status='offline' if offline else 'searching', message='Offline preview' if offline else 'Searching for M67…',
                           latency_ms=0, commands_per_second=0, pending=0, sent=0, errors=0,
                           frame_fps=0, custom=False, last_read=None, read_revision=0, diagnostic=None, native=None, native_revision=0)
        self.thread = threading.Thread(target=self._run, name='M67-HID', daemon=True)

    def start(self):
        self.thread.start()

    def snapshot(self):
        with self.lock:
            return dict(self.status, sync=self.sync, queued=self.commands.qsize(), native_effect=self.native_sent is not None)

    def submit_frame(self, colors, ceiling=100, brightness=1):
        frame = limited(colors, ceiling, brightness)
        with self.lock:
            self.target = frame
        self.wake.set()

    def submit_native(self, params):
        with self.lock:
            self.native_target = params
        self.wake.set()

    def set_sync(self, enabled):
        with self.lock:
            self.sync = bool(enabled)
            self.generation += 1
            self.v2_frame = None
        self.wake.set()

    def enqueue(self, name, value=None):
        if name not in ('read', 'native', 'read_native', 'diagnostic'):
            raise ValueError('Unknown device operation')
        if name in ('read', 'native'):
            self.set_sync(False)
        try:
            self.commands.put_nowait((name, value))
        except queue.Full:
            raise RuntimeError('Device queue is busy; retry shortly') from None
        self.wake.set()

    def _send(self, *data):
        if data[0] == 7 and not self.verified:
            raise ProtocolError('Writes require verified V2/V3/V4 firmware')
        started = time.perf_counter()
        payload = packet(*data)
        if self.handle.write(payload) != len(payload):
            raise ProtocolError('Incomplete HID write')
        reply = response(self.handle.read(32, 500), data)
        elapsed = (time.perf_counter() - started) * 1000
        with self.lock:
            self.status['latency_ms'] = .8 * self.status['latency_ms'] + .2 * elapsed
            self.status['sent'] += 1
        return reply

    def _connect(self):
        candidates = [d for d in self.hid.enumerate(0xFFFE, 0x0082)
                      if d.get('usage_page') == 0xFF60 and d.get('usage') == 0x61
                      and d.get('interface_number', -1) in (-1, 1)]
        with self.lock:
            self.status['firmware_status'] = 'detected' if candidates else 'disconnected'
        if len(candidates) != 1:
            raise ProtocolError('Connect exactly one M67; close VIA' if candidates else 'M67 disconnected — offline preview')
        self.handle = self.hid.device()
        self.handle.open_path(candidates[0]['path'])
        try:
            info = self._send(8, 0, 16)
        except CommandRejected as exc:
            raise FirmwareRequired('Firmware RGB Studio V2/V3/V4 non détecté. Ouvrez l’assistant si votre M67 est compatible.') from exc
        if info[4] != 77 or not (info[3] == 2 or (info[3] == 3 and info[6] == 1) or (info[3] == 4 and info[6] == 3)):
            raise FirmwareRequired('Firmware RGB Studio V2/V3/V4 non détecté. Ouvrez l’assistant si votre M67 est compatible.')
        self.v3 = info[3] in (3, 4)
        self.v4 = info[3] == 4
        self.v4_dna = self.v4 and info[7] == 0xD9
        self.native_sent = None
        self.v2_frame = None
        self.verified = True
        self.mode = bool(info[5])
        self.sent = [None] * 77
        with self.lock:
            self.status.update(connected=True, firmware=info[3], firmware_status='verified', custom=self.mode, message=f'M67 · RGB V{info[3]} verified')

    def _disconnect(self, error):
        if self.handle:
            try:
                self.handle.close()
            except Exception:
                pass
        self.handle = None
        self.verified = False
        self.native_sent = None
        self.mode = None
        self.owns_mode = False
        self.sent = [None] * 77
        with self.lock:
            previous = self.status['firmware_status']
            status = 'required' if isinstance(error, FirmwareRequired) else ('disconnected' if previous == 'disconnected' else 'unverified')
            if status == 'required':
                self.sync = False
                self.generation += 1
            self.status.update(connected=False, firmware=None, firmware_status=status, message=str(error), pending=0, custom=False)
            self.status['errors'] += 1

    def _control(self, name, value):
        if name == 'read':
            if self.v4 and self.native_sent is not None:
                self._send(7, 0, 49)
                self.native_sent = None
            colors = []
            for i in range(77):
                if self.stop_event.is_set():
                    return
                colors.append(self._send(8, 0, 18, i)[4:7])
            self.sent = list(map(tuple, colors))
            with self.lock:
                self.status['last_read'] = colors
                self.status['read_revision'] += 1
                self.status['message'] = '77 firmware RGB values read (raw channel values)'
        elif name == 'native':
            self._send(7, 0, 17, 0)
            self.mode = False
            self.native_sent = None
            self.owns_mode = False
            if value:
                for param, values in value:
                    self._send(7, 3, param, *values)
            self.status.update(custom=False, message='Native QMK effects active')
        elif name == 'read_native':
            native = {key: self._send(8, 3, param)[3] for key, param in
                      [('brightness', 1), ('effect', 2), ('speed', 3)]}
            hsv = self._send(8, 3, 4)
            native.update(hue=hsv[3], saturation=hsv[4])
            self.status['native'] = native
            self.status['native_revision'] += 1
        elif name == 'diagnostic':
            t = time.perf_counter()
            for _ in range(10):
                self._send(8, 0, 16)
            elapsed = time.perf_counter() - t
            self.status['diagnostic'] = dict(reads=10, elapsed_ms=round(elapsed * 1000, 2),
                                             commands_per_second=round(10 / elapsed, 1),
                                             physical_verified=False)

    def _run(self):
        retry = heartbeat = sample = time.monotonic()
        count = 0
        last_frames = 0
        while not self.stop_event.is_set():
            now = time.monotonic()
            if self.offline:
                self.stop_event.wait(.2)
                continue
            if not self.verified:
                if now < retry:
                    self.wake.wait(.2)
                    self.wake.clear()
                    continue
                try:
                    self._connect()
                except Exception as exc:
                    self._disconnect(exc)
                    retry = now + 2
                    continue
            try:
                try:
                    name, value = self.commands.get_nowait()
                except queue.Empty:
                    name = None
                if name:
                    self._control(name, value)
                with self.lock:
                    target = self.target
                    active = self.sync
                    generation = self.generation
                    native_target = self.native_target
                    if native_target and native_target[0] == 9 and not self.v4_dna:
                        native_target = None
                if self.v4 and not active and self.native_sent is not None:
                    self._send(7, 0, 49)
                    self.native_sent = None
                    self.sent = [None] * 77
                if self.v4 and active and native_target is not None:
                    if self.native_sent != native_target:
                        self._send(7, 0, 48, *native_target)
                        self.native_sent = native_target
                        self.mode = True
                        self.owns_mode = True
                        self.status["custom"] = True
                        self.sent = [None] * 77
                    self.status["pending"] = 0
                elif active and target is not None and self.v3:
                    if self.native_sent is not None:
                        self._send(7, 0, 48, 0, 0, 0, 0, 0, 0, 0)
                        self.native_sent = None
                    if self.sent != target:
                        self.sequence = (self.sequence + 1) % 256
                        seq = self.sequence
                        self._send(7, 0, 32, seq)
                        for start in range(0,77,8):
                            chunk = target[start:start+8]
                            self._send(7, 0, 33, seq, start, len(chunk), *(v for c in chunk for v in c))
                        with self.lock:
                            valid = self.sync and generation == self.generation
                        if valid:
                            self._send(7, 0, 34, seq)
                            self.sent = list(target)
                            self.frame_count += 1
                            self.owns_mode = True
                    if (not self.mode and self.sent == target and self.sync and generation == self.generation):
                        self._send(7,0,17,1)
                        self.mode = True
                        self.status['custom'] = True
                    self.status['pending'] = 0
                elif active and target is not None:
                    # Finish one coherent V2 frame before taking the latest one.
                    if self.v2_frame is None:
                        self.v2_frame = target
                    target = self.v2_frame
                    changed = [i for n in range(77) if self.sent[i := (self.cursor + n) % 77] != target[i]]
                    self.status['pending'] = len(changed)
                    if len(changed) > 1 and len(set(target)) == 1:
                        with self.lock:
                            fill = self.sync and generation == self.generation
                        if fill:
                            self._send(7, 0, 19, *target[0])
                            self.sent = list(target)
                            self.owns_mode = True
                            changed = []
                    # Small batches keep native-mode controls responsive; cursor prevents starvation.
                    for i in changed[:8]:
                        with self.lock:
                            if not self.sync or generation != self.generation:
                                break
                        self._send(7, 0, 18, i, *target[i])
                        self.owns_mode = True
                        self.sent[i] = target[i]
                        self.cursor = (i + 1) % 77
                    if self.sent == target:
                        self.v2_frame = None
                        self.frame_count += bool(changed)
                    if self.mode is not True and all(c is not None for c in self.sent):
                        with self.lock:
                            activate = self.sync and generation == self.generation
                        if activate:
                            self._send(7, 0, 17, 1)
                            self.mode = True
                            self.status['custom'] = True
                if now - heartbeat >= 2:
                    info = self._send(8, 0, 16)
                    if info[3:5] != [4 if self.v4 else 3 if self.v3 else 2, 77]:
                        raise ProtocolError('Firmware identity changed')
                    heartbeat = now
                if now - sample >= 1:
                    total = self.status['sent']
                    self.status['commands_per_second'] = round((total - count) / (now - sample), 1)
                    self.status['frame_fps'] = round((self.frame_count-last_frames)/(now-sample),1)
                    last_frames = self.frame_count
                    count, sample = total, now
                # Backpressure is driven by real synchronous ACK latency, with a 1 ms floor.
                delay = .001 if active and (self.v3 or self.status['pending']) else .025
                self.wake.wait(delay)
                self.wake.clear()
            except Exception as exc:
                self._disconnect(exc)
                # Never replay old explicit controls after reconnect.
                while not self.commands.empty():
                    try:
                        self.commands.get_nowait()
                    except queue.Empty:
                        break
                retry = time.monotonic() + 2
        if self.handle:
            try:
                if self.verified and self.mode and self.owns_mode:
                    self._send(7, 0, 17, 0)
            except Exception:
                pass
            self.handle.close()

    def close(self):
        self.stop_event.set()
        self.wake.set()
        if self.thread.is_alive():
            self.thread.join(3)
