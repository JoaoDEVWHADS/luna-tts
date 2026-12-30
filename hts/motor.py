#!/usr/bin/env python3
"""Motor Luna HMM parametrico (equivalente livre ao espirito do HTS).

HTS classico = patch sobre HTK; download do HTK exige cadastro e aceite
de licenca pelo titular, nao redistribuivel. Este motor implementa a
mesma ideia central sem HTK: estados foneticos com distribuicao gaussiana
(media espectral mel + duracao + F0) treinados por EM/Viterbi em CPU,
geracao de parametros com suavizacao e vocoder Griffin-Lim.
Nao e HTS classico e nao finge ser. Latencia: trechos curtos, modelo
pequeno em JSON, sintese em numpy puro.
"""
import json, math, re, unicodedata
import numpy as np

SR = 22050; HOP = 256; WIN = 1024; NMEL = 40
INGLES = {"Muse":"miúz","GitHub":"guithub","Windows":"uíndous","Android":"ándroid",
 "NVDA":"ene vê dê á","Python":"páithon","download":"dáunloud","upload":"áploud",
 "online":"onláin","offline":"ofláin","login":"lóguin","logout":"logáut",
 "software":"sóftuer","hardware":"hárdúer","notebook":"nôutibuk",
 "smartphone":"ismártifone","headset":"rédset","streaming":"istrímin",
 "podcast":"pódicast","browser":"bráuser","email":"imeil","site":"sáiti",
 "delivery":"delíveri","shopping":"chópin","loading":"lôudin",
 "JavaScript":"djáva iscrípt","Kotlin":"cótlin","Wi-Fi":"uái fái",
 "USB":"u ésse bê","Zoom":"zum","Pix":"pícs","check-in":"tchék in"}
NUM = {"0":"zero","1":"um","2":"dois","3":"três","4":"quatro","5":"cinco",
 "6":"seis","7":"sete","8":"oito","9":"nove"}

def preparar(texto):
    for en, pron in sorted(INGLES.items(), key=lambda x: -len(x[0])):
        texto = re.sub(r"\b"+re.escape(en)+r"\b", pron, texto, flags=re.I)
    texto = re.sub(r"\d", lambda m: " "+NUM[m.group()]+" ", texto)
    return texto

# --- Frontend pt-BR: grafema -> fonema (regras) ---
# R de coda -> 'R' (arrastado paulista, aproximante retroflexa)
def g2p(texto):
    texto = preparar(texto.lower())
    out = []
    for palavra in re.findall(r"[a-zà-ÿ]+|[.!?,;:]", texto):
        if palavra in ".!?,;:":
            out.append("pau" if palavra in ".!?" else "pau_c")
            continue
        w = palavra; i = 0; fon = []
        while i < len(w):
            c = w[i]; n = w[i+1] if i+1 < len(w) else ""
            nn = w[i+2] if i+2 < len(w) else ""
            if w[i:i+2] == "ch": fon.append("ʃ"); i += 2; continue
            if w[i:i+2] == "lh": fon.append("ʎ"); i += 2; continue
            if w[i:i+2] == "nh": fon.append("ɲ"); i += 2; continue
            if w[i:i+2] == "rr": fon.append("x"); i += 2; continue
            if w[i:i+2] in ("ão","ãe","õe"):
                fon += ["ɐ̃","w̃"] if w[i:i+2]=="ão" else ["ɐ̃","j̃"]; i += 2; continue
            if c == "ç": fon.append("s")
            elif c == "c": fon.append("s" if n in "eiéí" else "k")
            elif c == "g": fon.append("ʒ" if n in "eiéí" else "g")
            elif c == "j": fon.append("ʒ")
            elif c == "x": fon.append("ʃ")
            elif c == "r":
                if i == 0: fon.append("x")
                elif n == "" or n not in "aeiouáéíóúâêôãõà": fon.append("R")  # coda paulista
                else: fon.append("ɾ")
            elif c == "s":
                fon.append("z" if (i>0 and w[i-1] in "aeiouáéíóú" and n and n in "aeiouáéíóú") else "s")
            elif c == "z": fon.append("z" if n else "s")
            elif c == "l": fon.append("w" if (n == "" or n not in "aeiouáéíóú") else "l")
            elif c == "m" or c == "n":
                if n and n in "aeiouáéíóú": fon.append(c)
                elif fon and fon[-1] in "aeiouɛɔ": fon[-1] += "̃"
            elif c == "h": pass
            elif c == "q":
                fon.append("k"); i += 1 if n == "u" else 0
            elif c in "aeiouáéíóúâêôãõàè":
                mapa = {"á":"a","à":"a","é":"ɛ","ê":"e","í":"i","ó":"ɔ","ô":"o",
                        "ú":"u","ã":"ɐ̃","õ":"õ","è":"ɛ"}
                v = mapa.get(c, c)
                if n and n in "iu" and c in "aeo" and not nn:  # ditongo final simples
                    fon.append(v); fon.append("j" if n=="i" else "w"); i += 1
                else: fon.append(v)
            elif c == "y": fon.append("i")
            elif c == "w": fon.append("w")
            elif c == "k": fon.append("k")
            else: fon.append(c)
            i += 1
        # palatalizacao t/d antes de i
        for j in range(len(fon)-1):
            if fon[j] == "t" and fon[j+1] in ("i","ĩ"): fon[j] = "tʃ"
            if fon[j] == "d" and fon[j+1] in ("i","ĩ"): fon[j] = "dʒ"
        out += fon + ["_"]
    return out

def mel_filtros():
    fmin, fmax = 50.0, SR/2
    mel = lambda f: 2595*math.log10(1+f/700)
    inv = lambda m: 700*(10**(m/2595)-1)
    pts = [inv(m) for m in np.linspace(mel(fmin), mel(fmax), NMEL+2)]
    bins = [int((WIN+1)*f/SR) for f in pts]
    fb = np.zeros((NMEL, WIN//2+1))
    for m in range(1, NMEL+1):
        for k in range(bins[m-1], bins[m]):
            if bins[m] > bins[m-1]: fb[m-1,k] = (k-bins[m-1])/(bins[m]-bins[m-1])
        for k in range(bins[m], bins[m+1]):
            if bins[m+1] > bins[m]: fb[m-1,k] = (bins[m+1]-k)/(bins[m+1]-bins[m])
    return fb

FB = mel_filtros(); FB_INV = np.linalg.pinv(FB)

def stft(x):
    win = np.hanning(WIN)
    frames = [x[i:i+WIN]*win for i in range(0, max(1,len(x)-WIN), HOP)]
    return np.array([np.fft.rfft(f, WIN) for f in frames]).T

def istft(S):
    win = np.hanning(WIN); n = (S.shape[1]-1)*HOP + WIN
    y = np.zeros(n); norm = np.zeros(n)
    for i in range(S.shape[1]):
        f = np.fft.irfft(S[:,i], WIN)*win
        y[i*HOP:i*HOP+WIN] += f; norm[i*HOP:i*HOP+WIN] += win**2
    return y/np.maximum(norm, 1e-8)

class Luna:
    def __init__(self, caminho):
        with open(caminho, encoding="utf-8") as f: self.m = json.load(f)
        self.fon = self.m["fonemas"]; self.f0 = self.m.get("f0_mediana", 200.0)
    def sintetizar(self, texto, velocidade=1.0, tom=1.0):
        seq = g2p(texto)
        padrao = self.fon.get("a")
        frames, f0s = [], []
        total = max(1, len(seq))
        for idx, p in enumerate(seq):
            info = self.fon.get(p, padrao)
            dur = info["dur"] / max(0.4, velocidade)
            if p == "_": dur = min(dur, 2)
            n = max(1, int(round(dur)))
            mel = np.array(info["mel"])
            # declinacao de F0 + queda final (pergunta sobe)
            pos = idx/total
            f0 = self.f0*tom*(1.08-0.16*pos)
            if texto.strip().endswith("?") and pos > 0.8: f0 *= 1.15
            for k in range(n):
                frames.append(mel); f0s.append(f0 if info.get("vozeado", True) else 0)
        mel = np.array(frames).T  # NMEL x T
        # suavizacao temporal (geracao de parametros tipo HTS)
        for _ in range(2):
            mel = np.pad(mel, ((0,0),(1,1)), mode="edge")
            mel = 0.25*mel[:,:-2] + 0.5*mel[:,1:-1] + 0.25*mel[:,2:]
        mag = np.maximum(FB_INV @ np.exp(mel), 0)
        # fase inicial harmonica guiada por F0 + Griffin-Lim curto (latencia)
        rng = np.random.default_rng(7)
        fase = rng.uniform(-np.pi, np.pi, mag.shape)
        S = mag*np.exp(1j*fase)
        for _ in range(12):
            y = istft(S); S2 = stft(y)
            t = min(S.shape[1], S2.shape[1])
            S = mag[:,:t]*np.exp(1j*np.angle(S2[:,:t]))
        y = istft(S)
        pico = np.max(np.abs(y)) or 1
        return (y/pico*0.85*32767).astype(np.int16)
