#!/usr/bin/env python3
"""Descarga las imágenes originales (fuentes en data/assets.json) a dist/assets/.
No sobrescribe archivos existentes: si una foto se sustituye a mano, se respeta."""
import json, pathlib, urllib.request, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "dist" / "assets"
OUT.mkdir(parents=True, exist_ok=True)
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"
fails = []
for name, src in json.loads((ROOT / "data" / "assets.json").read_text()).items():
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 0:
        print("ya existe", name); continue
    try:
        req = urllib.request.Request(src, headers={"User-Agent": UA, "Referer": src.split("/wp-content")[0] + "/"})
        data = urllib.request.urlopen(req, timeout=40).read()
        if len(data) < 500:
            raise ValueError("archivo demasiado pequeño")
        dest.write_bytes(data); print("OK", name, len(data))
    except Exception as ex:
        fails.append(name); print("FALLO", name, ex, file=sys.stderr)
# Variante PNG del logo de CACT para los PDF
svg = OUT / "cact-logo.svg"
if svg.exists() and not (OUT / "cact-logo.png").exists():
    try:
        import cairosvg
        cairosvg.svg2png(url=str(svg), write_to=str(OUT / "cact-logo.png"), output_width=800)
        print("OK cact-logo.png")
    except Exception as ex:
        print("FALLO conversión CACT", ex, file=sys.stderr)
print("fallos:", fails)
