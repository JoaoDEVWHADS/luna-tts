# Driver de sintese NVDA: Piper leve, trechos curtos, motor pre-aquecido.
# Sem o modelo .onnx ao lado, o driver avisa e nao finge falar.
import os, subprocess, threading, queue
from collections import OrderedDict
import synthDriverHandler
from synthDriverHandler import SynthDriver, VoiceInfo, synthDoneSpeaking, synthIndexReached
import nvwave

AQUI = os.path.dirname(__file__)
MODELO = os.path.join(AQUI, "luna.onnx")
PIPER = os.path.join(AQUI, "piper.exe")
INGLES = {"Muse":"miúz","GitHub":"guithub","Windows":"uíndous",
 "Android":"ándroid","NVDA":"ene vê dê á","download":"dáunloud",
 "online":"onláin","offline":"ofláin","login":"lóguin","email":"imeil"}

def preparar(texto):
    import re
    for en, pron in INGLES.items():
        texto = re.sub(r"\b"+re.escape(en)+r"\b", pron, texto, flags=re.I)
    return texto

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
        self._cache = OrderedDict(); self._fila = queue.Queue()
        self._player = nvwave.WavePlayer(channels=1, samplesPerSec=16000, bitsPerSample=16)
        self._thread = threading.Thread(target=self._loop, daemon=True); self._thread.start()
        # Pre-aquece: primeira frase curta nao paga custo de partida.
        if os.path.exists(MODELO): self._fila.put((" ", None))
    @classmethod
    def check(cls): return os.path.exists(MODELO) and os.path.exists(PIPER)
    def _sintetizar(self, texto):
        if texto in self._cache: return self._cache[texto]
        velocidade = 1.4 - (self.rate/100.0)  # length-scale do Piper
        p = subprocess.run([PIPER,"--model",MODELO,"--output-raw",
            "--length-scale",str(round(velocidade,2))],
            input=preparar(texto).encode(), capture_output=True)
        audio = p.stdout
        if len(texto) < 80:
            self._cache[texto] = audio
            if len(self._cache) > 200: self._cache.popitem(last=False)
        return audio
    def _loop(self):
        while True:
            texto, indice = self._fila.get()
            if texto is None: break
            if texto.strip():
                self._player.feed(self._sintetizar(texto))
                self._player.idle()
            if indice is not None: synthIndexReached.notify(synth=self, index=indice)
            synthDoneSpeaking.notify(synth=self)
    def speak(self, speechSequence):
        for item in speechSequence:
            if isinstance(item, str):
                # Trechos curtos: primeiro audio sai ja, sem esperar a frase toda.
                for trecho in item.replace(". ", ".|").split("|"):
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
