#!/usr/bin/env python3
"""Gera rótulos full-context das 897 frases do dataset da Luna.

Saída: labels/full/NNNN.lab (um rótulo por linha) e
labels/cobertura.json com contagens de fonemas/contextos.
"""
import argparse
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frontend import analisar_rotulo, rotulos_texto

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--metadata",
        default=os.environ.get(
            "LUNA_METADATA",
            os.path.expanduser(
                "~/workspace/user/luna-dataset-privado/dataset/metadata.csv")),
        help="metadata.csv do dataset privado local (fora do repo)")
    args = ap.parse_args()
    meta = args.metadata
    destino = os.path.join(RAIZ, "labels", "full")
    os.makedirs(destino, exist_ok=True)
    fonemas = collections.Counter()
    contextos = set()
    total_rotulos = 0
    frases = 0
    with open(meta, encoding="utf-8") as f:
        for linha in f:
            linha = linha.rstrip("\n")
            if not linha:
                continue
            ident, texto = linha.split("|")[:2]
            rotulos = rotulos_texto(texto)
            if not rotulos or rotulos[0].fonema != "sil" or rotulos[-1].fonema != "sil":
                raise ValueError(f"{ident}: rótulos sem sil nas bordas")
            for r in rotulos:
                analisar_rotulo(r.contexto)  # valida o formato
                fonemas[r.fonema] += 1
                contextos.add(r.contexto)
            total_rotulos += len(rotulos)
            frases += 1
            with open(os.path.join(destino, f"{ident}.lab"), "w",
                      encoding="utf-8") as saida:
                saida.write("\n".join(r.contexto for r in rotulos) + "\n")
    cobertura = {
        "frases": frases,
        "rotulos": total_rotulos,
        "contextos_unicos": len(contextos),
        "fonemas": dict(sorted(fonemas.items(), key=lambda kv: -kv[1])),
    }
    with open(os.path.join(RAIZ, "labels", "cobertura.json"), "w",
              encoding="utf-8") as f:
        json.dump(cobertura, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"{frases} frases, {total_rotulos} rótulos, "
          f"{len(contextos)} contextos únicos, {len(fonemas)} fonemas")
    raros = {p: c for p, c in fonemas.items() if c < 20}
    print("fonemas raros (<20):", raros)


if __name__ == "__main__":
    main()
