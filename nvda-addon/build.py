#!/usr/bin/env python3
"""Empacota addon/ em luna-<versao>.nvda-addon (zip)."""
import pathlib, zipfile
raiz = pathlib.Path(__file__).parent
saida = raiz/"luna-0.1.0.nvda-addon"
with zipfile.ZipFile(saida,"w",zipfile.ZIP_DEFLATED) as z:
    for f in sorted((raiz/"addon").rglob("*")):
        if f.is_file(): z.write(f, f.relative_to(raiz/"addon"))
print(saida)
