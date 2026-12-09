"""Explicitly enabled WASAPI loopback. Only a scalar envelope survives each callback."""
import threading


class Audio:
    def __init__(self):
        self.level = 0
        self.bands = [0., 0., 0.]
        self.status = 'Audio capture off'
        self.enabled = False
        self.stop_event = threading.Event()
        self.thread = None

    def start(self):
        if self.thread and self.thread.is_alive():
            return
        self.stop_event.clear()
        self.enabled = True
        self.thread = threading.Thread(target=self._run, name='M67-WASAPI', daemon=True)
        self.thread.start()

    def _run(self):
        engine = stream = None
        try:
            import numpy as np
            import pyaudiowpatch as pyaudio
            engine = pyaudio.PyAudio()
            info = engine.get_default_wasapi_loopback()

            def callback(data, count, timing, flags):
                samples = np.frombuffer(data, dtype=np.float32)
                rms = float(np.sqrt(np.mean(samples * samples))) if len(samples) else 0
                self.level = .65 * self.level + .35 * min(1, rms * 3)
                mono = samples.reshape(-1, info['maxInputChannels']).mean(axis=1)
                spectrum = abs(np.fft.rfft(mono * np.hanning(len(mono)))) / max(1, len(mono))
                hz = np.fft.rfftfreq(len(mono), 1 / info['defaultSampleRate'])
                values = [min(1, float(np.linalg.norm(spectrum[(hz>=a)&(hz<b)]))*5) for a,b in [(40,250),(250,2000),(2000,12000)]]
                self.bands = [.7*old+.3*new for old,new in zip(self.bands,values)]
                return (None, pyaudio.paContinue)

            stream = engine.open(format=pyaudio.paFloat32, channels=info['maxInputChannels'],
                                 rate=int(info['defaultSampleRate']), input=True,
                                 input_device_index=info['index'], frames_per_buffer=1024, stream_callback=callback)
            self.status = f"WASAPI · {info['name']}"
            while not self.stop_event.wait(.1):
                if not stream.is_active():
                    raise RuntimeError('Audio device stopped; toggle music to reconnect')
        except Exception as exc:
            self.status = f'Audio unavailable: {exc}'
        finally:
            if stream:
                stream.close()
            if engine:
                engine.terminate()
            self.level = 0
            self.bands = [0., 0., 0.]
            self.enabled = False

    def stop(self):
        self.stop_event.set()
        if self.thread:
            self.thread.join(2)
        self.enabled = False
        self.level = 0
        self.bands = [0., 0., 0.]
        self.status = 'Audio capture off'
