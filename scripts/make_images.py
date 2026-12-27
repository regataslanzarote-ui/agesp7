#!/usr/bin/env python3
"""Genera versiones ligeras de las fotos (WebP 800 y 1600 px) en dist/assets/w/
y las imágenes de vista previa para redes (dist/assets/og-es.jpg, og-en.jpg).
Es idempotente: solo regenera lo que falta o lo que es más antiguo que el original."""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
A = ROOT / "dist" / "assets"
W = A / "w"
W.mkdir(parents=True, exist_ok=True)
LOGOS = {"cr4vientos-logo.png", "cabildo.jpg", "teguise-logo.png", "cact-logo.png", "rcna-logo.png", "asailor-logo.png", "dossier-patrocinio-portada.jpg", "inoxnaval-logo.png", "msails-logo.png", "hobbyarte-logo.png"}
PHOTO_EXT = {".jpg", ".jpeg", ".webp", ".png"}


def variants():
    n = 0
    for src in sorted(A.iterdir()):
        if not src.is_file() or src.suffix.lower() not in PHOTO_EXT or src.name in LOGOS or src.name.startswith("og-"):
            continue
        im = None
        for width in (800, 1600):
            dst = W / f"{src.stem}-{width}.webp"
            if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
                continue
            if im is None:
                im = Image.open(src).convert("RGB")
            if im.width < width * 0.9 and width == 1600:
                # foto pequeña: la de 1600 es la propia foto en WebP
                out = im.copy()
            else:
                out = im.copy()
                out.thumbnail((width, width * 2))
            out.save(dst, "WEBP", quality=78, method=5)
            n += 1
    print("variantes nuevas:", n)


def font(name, size):
    for p in [ROOT / "scripts" / "fonts" / name]:
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def og(lang):
    dst = A / f"og-{lang}.jpg"
    src = A / "sailing.jpg"
    if not src.exists():
        print("falta sailing.jpg; sin imagen de vista previa"); return
    Wd, Hd = 1200, 630
    im = Image.open(src).convert("RGB")
    s = max(Wd / im.width, Hd / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = round((im.width - Wd) * 0.62); y = round((im.height - Hd) * 0.5)
    im = im.crop((x, y, x + Wd, y + Hd))
    # degradado azul marino desde la izquierda
    grad = Image.new("L", (Wd, 1))
    for i in range(Wd):
        t = i / Wd
        a = 235 if t < .30 else max(0, int(235 * (1 - (t - .30) / .38)))
        grad.putpixel((i, 0), a)
    grad = grad.resize((Wd, Hd))
    navy = Image.new("RGB", (Wd, Hd), (16, 40, 74))
    im = Image.composite(navy, im, grad)
    d = ImageDraw.Draw(im)
    coral, white = (255, 111, 125), (255, 255, 255)
    f_brand = font("barlow-condensed-700.woff", 46)
    f_small = font("barlow-condensed-700.woff", 22)
    f_head = font("barlow-condensed-800.woff", 92)
    f_sub = font("barlow-condensed-700.woff", 32)
    # logo: vela
    ox, oy = 64, 56
    d.line([(ox + 22, oy), (ox + 22, oy + 40)], fill=coral, width=3)
    d.polygon([(ox + 25, oy + 4), (ox + 44, oy + 38), (ox + 25, oy + 38)], fill=coral)
    d.polygon([(ox + 19, oy + 10), (ox + 3, oy + 38), (ox + 19, oy + 38)], fill=coral)
    d.polygon([(ox, oy + 43), (ox + 46, oy + 43), (ox + 40, oy + 50), (ox + 6, oy + 50)], fill=coral)
    d.text((ox + 62, oy - 2), "AG", font=f_brand, fill=white)
    wag = d.textlength("AG ", font=f_brand)
    d.text((ox + 62 + wag, oy - 2), "ESP7", font=f_brand, fill=coral)
    d.text((ox + 62, oy + 46), "470 SAILING TEAM · LANZAROTE", font=f_small, fill=(219, 227, 239))
    lines = ["Una isla.", "Un equipo.", "Todo por navegar."] if lang == "es" else ["One island.", "One team.", "So much ahead."]
    yy = 200
    for i, ln in enumerate(lines):
        d.text((64, yy), ln, font=f_head, fill=coral if i == 2 else white)
        yy += 94
    d.text((64, yy + 18), "Andrea Stinga · Gabriel Gallego", font=f_sub, fill=white)
    # franja inferior
    d.rectangle([0, Hd - 8, Wd, Hd], fill=(213, 45, 64))
    d.text((Wd - 64 - d.textlength("agesp7.es", font=f_sub), Hd - 62), "agesp7.es", font=f_sub, fill=white)
    im.save(dst, "JPEG", quality=85, optimize=True)
    print("OK", dst.name)


if __name__ == "__main__":
    variants()
    og("es"); og("en")
