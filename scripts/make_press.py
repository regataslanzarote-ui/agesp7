#!/usr/bin/env python3
"""Kit de prensa de AG ESP7: logotipos (SVG y PNG), biografías en texto y ZIP descargable.
Se ejecuta después de build_site.py y make_pdfs.py. Todo sale en dist/prensa/."""
import json, pathlib, shutil, subprocess, zipfile, io
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
OUT = DIST / "prensa"
FONTS = ROOT / "scripts" / "fonts"
PRESS = json.loads((ROOT / "data" / "press.json").read_text(encoding="utf-8"))
NAVY, RED = "#10284a", "#d52d40"

SAIL = ('<path d="M20 3v26" stroke="#fff" stroke-width="2.2" stroke-linecap="round" fill="none"/>'
        '<path d="M21.5 5.5 33 26H21.5z" fill="#fff"/><path d="M18.5 9 8.5 26h10z" fill="#fff" opacity=".75"/>'
        '<path d="M5 30h30l-3.5 4.5h-23z" fill="#fff"/>'
        '<path d="M3 37.5c3 0 3-1.6 6-1.6s3 1.6 6 1.6 3-1.6 6-1.6 3 1.6 6 1.6 3-1.6 6-1.6 3 1.6 4 1.6" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" opacity=".7"/>')


def text_path(text, font_file, size, x, y, tracking=0.0):
    """Convierte texto en trazados (el logotipo no depende de fuentes instaladas)."""
    f = TTFont(FONTS / font_file)
    gs, cmap = f.getGlyphSet(), f.getBestCmap()
    upm = f["head"].unitsPerEm
    s = size / upm
    parts, cx = [], 0.0
    for ch in text:
        g = cmap.get(ord(ch))
        if g is None:
            continue
        pen = SVGPathPen(gs)
        gs[g].draw(pen)
        d = pen.getCommands()
        if d:
            parts.append(f'<path transform="translate({x + cx * s:.2f} {y:.2f}) scale({s:.5f} {-s:.5f})" d="{d}"/>')
        cx += gs[g].width + tracking * upm
    return "".join(parts), cx * s


def logo(variant):
    wcol = "#ffffff" if variant == "blanco" else NAVY
    tag = "#ffffff" if variant == "blanco" else "#5a6474"
    ag, wag = text_path("AG ", "BarlowCondensed-800.ttf", 120, 150, 112)
    esp, wesp = text_path("ESP7", "BarlowCondensed-800.ttf", 120, 150 + wag, 112)
    sub, wsub = text_path("470 SAILING TEAM · LANZAROTE", "BarlowCondensed-700.ttf", 30, 152, 156, tracking=0.12)
    w = int(max(150 + wag + wesp, 152 + wsub) + 16)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 180" width="{w * 2}" height="360">'
            f'<title>AG ESP7 · 470 Sailing Team · Lanzarote</title>'
            f'<circle cx="64" cy="90" r="64" fill="{RED}"/>'
            f'<g transform="translate(24 50) scale(2)">{SAIL}</g>'
            f'<g fill="{wcol}">{ag}</g><g fill="{RED}">{esp}</g><g fill="{tag}">{sub}</g></svg>')


def symbol():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="512" height="512">'
            f'<circle cx="64" cy="64" r="64" fill="{RED}"/><g transform="translate(24 24) scale(2)">{SAIL}</g></svg>')


def to_png(svg_path, png_path, width):
    try:
        import cairosvg
        cairosvg.svg2png(url=str(svg_path), write_to=str(png_path), output_width=width)
    except ImportError:
        subprocess.run(["rsvg-convert", "-w", str(width), "-o", str(png_path), str(svg_path)], check=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, svg in [("ag-esp7-logo", logo("color")), ("ag-esp7-logo-blanco", logo("blanco")), ("ag-esp7-simbolo", symbol())]:
        p = OUT / f"{name}.svg"
        p.write_text(svg, encoding="utf-8")
        to_png(p, OUT / f"{name}.png", 2000 if "simbolo" not in name else 1024)
        files[name] = p

    for lang, fname in [("es", "biografia-ag-esp7-es.txt"), ("en", "biography-ag-esp7-en.txt")]:
        head = "AG ESP7 · 470 SAILING TEAM · LANZAROTE\nhttps://agesp7.es · Instagram @ag_esp7\n\n"
        lbl = {"es": ("BIOGRAFÍA CORTA", "BIOGRAFÍA LARGA", "TRIPULACIÓN"), "en": ("SHORT BIO", "LONG BIO", "CREW")}[lang]
        txt = (head + f"{lbl[0]}\n{PRESS['bio_short'][lang]}\n\n{lbl[1]}\n{PRESS['bio_long'][lang]}\n\n"
               f"{lbl[2]}\n{PRESS['andrea'][lang]}\n{PRESS['gabriel'][lang]}\n")
        (OUT / fname).write_text(txt, encoding="utf-8")

    credits = ["CRÉDITOS / CREDITS", "",
               "Fotos de esta carpeta: Archivo AG ESP7. Indiquen «Foto: Archivo AG ESP7».",
               "Photos in this folder: AG ESP7 archive. Please credit “Photo: AG ESP7 archive”.", "",
               "Calidad web (proceden de redes sociales): válidas para webs y redes, no para impresión.",
               "Web quality (taken from social media): fine for websites and social media, not for print.", "",
               "Las fotos de 470 de la web son de otros autores (por ejemplo Clara Giraldo / RCNA) y no se incluyen aquí;",
               "para publicarlas hay que pedir permiso a su autor.",
               "The 470 photos on the website belong to other photographers (e.g. Clara Giraldo / RCNA) and are not included;",
               "ask their author for permission to publish them."]
    zpath = OUT / "kit-prensa-ag-esp7.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.glob("*")):
            if p.suffix in (".svg", ".png"):
                z.write(p, f"kit-prensa-ag-esp7/logotipo/{p.name}")
            elif p.suffix == ".txt":
                z.write(p, f"kit-prensa-ag-esp7/{p.name}")
        for src in PRESS["team_photos"]:
            p = DIST / src.lstrip("/")
            if p.is_file():
                z.write(p, f"kit-prensa-ag-esp7/fotos/{p.name}", compress_type=zipfile.ZIP_STORED)
        z.writestr("kit-prensa-ag-esp7/fotos/CREDITOS-CREDITS.txt", "\n".join(credits) + "\n")
        for pdf in ["dossier-patrocinio-ag-esp7.pdf", "tarjeta-presentacion-ag-esp7.pdf", "presentation-card-ag-esp7-en.pdf"]:
            p = DIST / "descargas" / pdf
            if p.is_file():
                z.write(p, f"kit-prensa-ag-esp7/pdf/{pdf}", compress_type=zipfile.ZIP_STORED)
    print("Kit de prensa:", zpath, round(zpath.stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    main()
