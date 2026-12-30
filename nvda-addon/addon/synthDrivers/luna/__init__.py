# Driver NVDA da Luna: HMM parametrico proprio (sem HTK), offline,
# trechos curtos e cache para latencia minima no leitor de tela.
import os, threading, queue, re
from collections import OrderedDict
import synthDriverHandler
from synthDriverHandler import SynthDriver, VoiceInfo, synthDoneSpeaking, synthIndexReached
import nvwave
from .motor import Luna

AQUI = os.path.dirname(__file__)
MODELO = os.path.join(AQUI, "luna-hmm.json")

class SynthDriver(SynthDriver):
    name = "luna"; description = "Luna"
    supportedSettings = (SynthDriver.RateSetting(), SynthDriver.PitchSetting(),
                         SynthDriver.VolumeSetting())
    supportedCommands = {synthDriverHandler.IndexCommand,
                         synthDriverHandler.CharacterModeCommand,
                         synthDriverHandler.LangChangeCommand}
    supportedNotifications = {synthIndexReached, synthDoneSpeaking}
    def __init__(self):
        self.rate = 50; self.pitch = 50; self.volume = 100
        self._luna = Luna(MODELO)
        self._cache = OrderedDict(); self._fila = queue.Queue()
        self._player = nvwave.WavePlayer(channels=1, samplesPerSec=22050, bitsPerSample=16)
        self._thread = threading.Thread(target=self._loop, daemon=True); self._thread.start()
        self._fila.put((" ", None))  # pre-aquecimento
    @classmethod
    def check(cls): return os.path.exists(MODELO)
    def _sintetizar(self, texto):
        chave = (texto, self.rate, self.pitch)
        if chave in self._cache: return self._cache[chave]
        velocidade = 0.6 + self.rate/100.0
        tom = 0.8 + self.pitch/250.0
        audio = self._luna.sintetizar(texto, velocidade, tom).tobytes()
        if self.volume < 100:
            import array
            a = array.array("h"); a.frombytes(audio)
            f = self.volume/100.0
            audio = array.array("h", [int(v*f) for v in a]).tobytes()
        if len(texto) < 80:
            self._cache[chave] = audio
            if len(self._cache) > 200: self._cache.popitem(last=False)
        return audio
    def _loop(self):
        while True:
            texto, indice = self._fila.get()
            if texto is None: break
            if texto.strip():
                self._player.feed(self._sintetizar(texto)); self._player.idle()
            if indice is not None: synthIndexReached.notify(synth=self, index=indice)
            synthDoneSpeaking.notify(synth=self)
    def speak(self, speechSequence):
        for item in speechSequence:
            if isinstance(item, str):
                for trecho in re.split(r"(?<=[.!?;:])\s+", item):
                    if trecho.strip(): self._fila.put((trecho, None))
            elif isinstance(item, synthDriverHandler.IndexCommand):
                self._fila.put(("", item.index))
    def cancel(self):
        while not self._fila.empty():
            try: self._fila.get_nowait()
            except queue.Empty: break
        self._player.stop()
    def pause(self, switch): self._player.pause(switch)
    def terminate(self): self._fila.put((None, None)); self._player.close()
    def _getAvailableVoices(self):
        return {"padrao": VoiceInfo("padrao", "Luna", "pt_BR")}
    def _get_voice(self): return "padrao"
    def _set_voice(self, v): pass
