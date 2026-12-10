import copy
import threading
import time
from .animations import render, AUDIO, REACTIVE
from .audio import Audio
from .device import Device
from .integrations import Reactive, foreground_executable
from .mapping import load_mapping
from .profiles import Profiles, validate


class Controller:
    def __init__(self, resources, data_dir, offline=False):
        self.resources = resources
        self.data_dir = data_dir
        self.mapping = load_mapping(resources / 'keyboard.json')
        self.profiles = Profiles(data_dir / 'profiles')
        profiles = self.profiles.all()
        if not profiles:
            base = [[170, 245, 120] if k['index'] in (29, 33, 34, 35) else [65, 53, 105] for k in self.mapping]
            profiles = [self.profiles.save(dict(version=2, name='Jadestone', colors=base))]
        self.profile = profiles[0]
        self.device = Device(offline=offline)
        self.audio = Audio()
        self.reactive = Reactive(self.mapping)
        self.lock = threading.RLock()
        self.stop_event = threading.Event()
        self.started = time.monotonic()
        self.playing = False
        self.audio_allowed = False
        self.reactive_allowed = False
        self.auto_profiles = False
        self.preview = self.profile['colors']
        self.profile_revision = 0
        self.visual_test = None
        self.error = ''
        self.thread = threading.Thread(target=self._run, name='M67-effects', daemon=True)
        self.device.start()
        self.thread.start()

    def state(self):
        with self.lock:
            return dict(device=self.device.snapshot(), colors=copy.deepcopy(self.preview), playing=self.playing,
                        audio=self.audio.status, audio_level=self.audio.level, audio_allowed=self.audio_allowed,
                        reactive_allowed=self.reactive_allowed, auto_profiles=self.auto_profiles,
                        profile_revision=self.profile_revision, profile=copy.deepcopy(self.profile),
                        visual_test=self.visual_test, error=self.error)

    def update(self, data, persist=True):
        clean = validate(data)
        with self.lock:
            if clean.get('id') != self.profile['id']:
                raise ValueError('Active profile changed; reload before saving')
            clean['id'] = self.profile['id']
            self.profile = self.profiles.save(clean, clean['id']) if persist else clean
        return self.profile

    def load(self, identifier):
        profile = next((p for p in self.profiles.all() if p['id'] == identifier), None)
        if profile is None:
            raise ValueError('Profile not found')
        with self.lock:
            self.profile = profile
            self.profile_revision += 1
            self.started = time.monotonic()
            self.visual_test = None
            self.reactive.clear()
        return profile

    def _run(self):
        last_app = ''
        checked = 0
        while not self.stop_event.is_set():
            began = time.monotonic()
            try:
                with self.lock:
                    p = copy.deepcopy(self.profile)
                    t = began - self.started
                    effect = p['effect'] if self.playing else 'static'
                    use_audio = effect in AUDIO and self.audio_allowed
                    if use_audio and not self.audio.enabled and self.audio.status == 'Audio capture off':
                        self.audio.start()
                    elif not use_audio and self.audio.enabled:
                        self.audio.stop()
                    hits = self.reactive.poll(t) if effect in REACTIVE and self.reactive_allowed else {}
                    if effect not in REACTIVE or not self.reactive_allowed:
                        self.reactive.clear()
                    colors = render(effect, t, self.mapping, p['colors'], p['speed'], p['direction'],
                                    p['intensity'], p['frames'], (self.audio.level if effect == "music" else self.audio.bands) if use_audio else 0, hits)
                    if self.visual_test is not None:
                        i = int((began - self.test_started) / .8)
                        if i >= 77:
                            self.visual_test = None
                        else:
                            self.visual_test = i
                            colors = [[255, 255, 255] if j == i else [0, 0, 0] for j in range(77)]
                    self.preview = colors
                    native_ids = {'rainbow':1,'horizontal':2,'vertical':3,'breathing':4,'ocean':5,'aurora':6,'plasma':7,'scanner':8,'dna':9}
                    native_id = native_ids.get(effect) if self.visual_test is None else None
                    # Native variants use one fixed palette color for breathing/scanner.
                    params = (native_id, round(p['speed']*45), round(p['ceiling']*p['brightness']*p['intensity']), int(p['direction']<0), *p['colors'][0]) if native_id else None
                    self.device.submit_native(params)
                    self.device.submit_frame(colors, p['ceiling'], p['brightness'])
                if self.auto_profiles and began - checked > 1:
                    checked = began
                    app = foreground_executable()
                    if app != last_app:
                        last_app = app
                        match = next((p for p in self.profiles.all() if p['application'] == app and app), None)
                        if match and match['id'] != self.profile['id']:
                            with self.lock:
                                self.profiles.save(self.profile, self.profile['id'])
                                self.load(match['id'])
            except Exception as exc:
                self.error = str(exc)
                self.playing = False
            latency = self.device.snapshot()['latency_ms'] / 1000
            interval = 1 / 120
            self.stop_event.wait(max(.001, interval - (time.monotonic() - began)))

    def close(self):
        self.stop_event.set()
        self.thread.join(3)
        self.audio.stop()
        self.reactive.clear()
        self.device.close()
