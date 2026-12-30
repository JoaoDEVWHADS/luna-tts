#!/usr/bin/env python3
"""Treino Luna HMM parametrico em CPU (equivalente livre, sem HTK).

Alinhamento inicial proporcional + 3 iteracoes EM/Viterbi: cada fonema e
um estado com media mel gaussiana; quadros sao reatribuidos ao caminho
de menor distancia respeitando a ordem dos fonemas (DP).
"""
import json, math, os, sys, time, wave
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from motor import g2p, stft, FB, SR, HOP

RAIZ = os.path.join(os.path.dirname(__file__), "..")
DUR_PRIOR = {"pau":18,"pau_c":8,"_":2}
VOGAIS = set("aeiouɛɔɐ̃õẽĩũ")

def ler_wav(caminho):
    with wave.open(caminho) as w:
        n, sr = w.getnframes(), w.getframerate()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64)/32768
    assert sr == SR, sr
    return x

def mel_frames(x):
    # apara silencio das bordas
    energia = np.convolve(x**2, np.ones(512), "same")
    idx = np.where(energia > 0.02*np.max(energia))[0]
    if len(idx): x = x[max(0,idx[0]-256):idx[-1]+512]
    S = stft(x); mag = np.abs(S)
    return np.log(np.maximum(FB @ mag, 1e-6)).T  # T x NMEL

def f0_mediana(amostras):
    vals = []
    for x in amostras[:60]:
        for i in range(0, len(x)-2048, 4096):
            seg = x[i:i+2048]*np.hanning(2048)
            ac = np.correlate(seg, seg, "full")[2047:]
            lo, hi = int(SR/350), int(SR/120)
            if hi < len(ac) and ac[0] > 0:
                lag = lo + int(np.argmax(ac[lo:hi]))
                if ac[lag]/ac[0] > 0.45: vals.append(SR/lag)
    return float(np.median(vals)) if vals else 200.0

def alinhar(mel, seq, medias):
    """DP: cada fonema >=1 quadro, custo = distancia ao estado."""
    T, N = len(mel), len(seq)
    if T < N: return None
    custo = np.zeros((N, T))
    for i, p in enumerate(seq):
        mu = medias.get(p)
        custo[i] = np.sum((mel-mu)**2, axis=1) if mu is not None else 10.0
    # prefixos para custo de segmento rapido via DP simples O(N*T) com transicao
    INF = 1e18; dp = np.full((N, T), INF); volta = np.zeros((N, T), int)
    dp[0] = np.cumsum(custo[0])
    for i in range(1, N):
        # dp[i,t] = custo[i,t] + min(dp[i-1,t-1], dp[i,t-1])
        for t in range(i, T):
            a = dp[i-1, t-1]; b = dp[i, t-1] if t > i else INF
            if a <= b: dp[i,t] = custo[i,t]+a; volta[i,t] = 0
            else: dp[i,t] = custo[i,t]+b; volta[i,t] = 1
    limites = []; t = T-1
    for i in range(N-1, -1, -1):
        fim = t
        while i > 0 and t > 0 and volta[i,t] == 1: t -= 1
        limites.append((t, fim+1)); t -= 1
    return limites[::-1]

def main():
    t0 = time.time()
    frases = [l.strip() for l in open(os.path.join(RAIZ,"dataset/frases.txt"), encoding="utf-8") if l.strip()]
    dados, amostras = [], []
    for i, frase in enumerate(frases, 1):
        wav = os.path.join(RAIZ, f"dataset/wavs/{i:04d}.wav")
        if not os.path.exists(wav): continue
        x = ler_wav(wav); amostras.append(x)
        dados.append((g2p(frase), mel_frames(x)))
    dur_total = sum(len(x) for x in amostras)/SR
    print(f"frases com audio: {len(dados)}  duracao: {dur_total/60:.1f} min")
    # medias iniciais: alinhamento proporcional
    soma, conta, durs = {}, {}, {}
    def acumular(seq, mel, limites):
        for p, (a,b) in zip(seq, limites):
            if b <= a: continue
            soma[p] = soma.get(p, 0) + mel[a:b].sum(axis=0)
            conta[p] = conta.get(p, 0) + (b-a)
            durs.setdefault(p, []).append(b-a)
    for seq, mel in dados:
        pesos = np.array([DUR_PRIOR.get(p, 6 if p in VOGAIS else 4) for p in seq], float)
        cortes = np.maximum.accumulate(np.round(np.cumsum(pesos)/pesos.sum()*len(mel)).astype(int))
        limites, ini = [], 0
        for c in cortes: limites.append((ini, max(ini+1, min(c, len(mel))))); ini = limites[-1][1]
        acumular(seq, mel, limites)
    medias = {p: soma[p]/conta[p] for p in soma}
    for it in range(3):  # EM/Viterbi
        soma, conta, durs = {}, {}, {}
        for seq, mel in dados:
            limites = alinhar(mel, seq, medias)
            if limites: acumular(seq, mel, limites)
        medias = {p: soma[p]/conta[p] for p in soma if conta[p] >= 3}
        print(f"iteracao {it+1}: {len(medias)} fonemas, {time.time()-t0:.0f}s")
    modelo = {"nome":"Luna","tipo":"HMM parametrico livre (equivalente HTS, sem HTK)",
      "sr":SR,"hop":HOP,"f0_mediana":f0_mediana(amostras),
      "treino":{"frases":len(dados),"minutos":round(dur_total/60,1),
                "segundos":round(time.time()-t0,1),"iteracoes_em":3},
      "fonemas":{p:{"mel":[round(float(v),4) for v in medias[p]],
                    "dur":round(float(np.median(durs[p])),2),
                    "vozeado":p not in "ptksʃfxpau pau_c _".split()}
                 for p in sorted(medias)}}
    os.makedirs(os.path.join(RAIZ,"modelo"), exist_ok=True)
    saida = os.path.join(RAIZ,"modelo/luna-hmm.json")
    with open(saida,"w",encoding="utf-8") as f: json.dump(modelo,f,ensure_ascii=False)
    print(f"modelo: {saida} ({os.path.getsize(saida)//1024} KB) f0={modelo['f0_mediana']:.0f}Hz "
          f"treino={time.time()-t0:.1f}s")

if __name__ == "__main__": main()
