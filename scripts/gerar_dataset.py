#!/usr/bin/env python3
"""Gera dataset WAV 22050Hz mono a partir de dataset/frases.txt.

Usa o sintetizador disponivel no ambiente de desenvolvimento
(/opt/hatch/bin/tts, voz feminina jovem pt-BR aprovada). Fora desse
ambiente, adapte `sintetizar()` para o seu TTS. O audio gerado NAO e
versionado (ver .gitignore): gere localmente.
"""
import csv, pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parent.parent
VOICE = "avocado_v2:MAI_01_pt_br_4245240a"  # amostra 4 aprovada
def sintetizar(args):
    i, frase = args
    mp3 = ROOT/"dataset"/"wavs"/f"{i:04d}.mp3"; wav = mp3.with_suffix(".wav")
    if wav.exists(): return (i, frase, True)
    r = subprocess.run(["/opt/hatch/bin/tts","speak","--voice",VOICE,
        "--language","pt_BR","--output",str(mp3),"--text-stdin"],
        input=frase.encode(), capture_output=True)
    if r.returncode: return (i, frase, False)
    subprocess.run(["ffmpeg","-y","-v","error","-i",str(mp3),
        "-ar","22050","-ac","1",str(wav)], check=True)
    mp3.unlink(); return (i, frase, True)
def main(limite=None):
    frases=[l.strip() for l in (ROOT/"dataset"/"frases.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    if limite: frases=frases[:limite]
    (ROOT/"dataset"/"wavs").mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=6) as ex:
        res=[]
        for n,r in enumerate(ex.map(sintetizar, enumerate(frases,1)),1):
            res.append(r)
            if n%50==0: print(f"{n}/{len(frases)}", flush=True)
    ok=[r for r in res if r[2]]
    with open(ROOT/"dataset"/"metadata.csv","w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,delimiter="|")
        for i,frase,_ in ok: w.writerow([f"{i:04d}",frase,frase])
    print(f"{len(ok)}/{len(frases)} frases geradas")
if __name__=="__main__":
    main(int(sys.argv[1]) if len(sys.argv)>1 else None)
