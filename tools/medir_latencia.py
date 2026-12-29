#!/usr/bin/env python3
"""Mede tempo ate o primeiro audio e RTF de um modelo Piper.
Uso: medir_latencia.py modelo.onnx "frase curta" """
import subprocess, sys, time, pathlib
modelo, frase = sys.argv[1], sys.argv[2] if len(sys.argv)>2 else "Arquivo salvo."
for rotulo, texto in [("curta", frase), ("longa", frase*6)]:
    t0=time.perf_counter()
    p=subprocess.Popen(["piper","--model",modelo,"--output-raw"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    p.stdin.write(texto.encode()); p.stdin.close()
    primeiro=p.stdout.read(4096); t1=time.perf_counter()
    resto=p.stdout.read(); p.wait(); t2=time.perf_counter()
    audio=(len(primeiro)+len(resto))/2/22050
    print(f"{rotulo}: primeiro audio {(t1-t0)*1000:.0f} ms | total {(t2-t0)*1000:.0f} ms | audio {audio:.2f}s | RTF {(t2-t0)/audio:.3f}")
