#!/usr/bin/env python3
"""PDF de AG ESP7 con la identidad visual de 12/2026:
- dist/descargas/tarjeta-presentacion-ag-esp7.pdf (ES, 1 página)
- dist/descargas/presentation-card-ag-esp7-en.pdf (EN, 1 página)
- dist/descargas/dossier-patrocinio-ag-esp7.pdf (ES, 6 páginas)
Texto seleccionable y enlaces. Datos de resultados desde data/results.json."""
import json, pathlib
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white, Color
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF

ROOT = pathlib.Path(__file__).resolve().parent.parent
A = ROOT / "dist" / "assets"
FONTS = ROOT / "scripts" / "fonts"
OUT = ROOT / "dist" / "descargas"; OUT.mkdir(parents=True, exist_ok=True)
R = json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))

for name in ["BarlowCondensed-600", "BarlowCondensed-700", "BarlowCondensed-800", "DMSans-Regular", "DMSans-Medium", "DMSans-Bold"]:
    pdfmetrics.registerFont(TTFont(name, str(FONTS / f"{name}.ttf")))
H1, H2, H3 = "BarlowCondensed-800", "BarlowCondensed-700", "BarlowCondensed-600"
BODY, BODY_M, BODY_B = "DMSans-Regular", "DMSans-Medium", "DMSans-Bold"

NAVY, NAVY2, RED, CORAL = HexColor("#10284a"), HexColor("#183a6b"), HexColor("#d52d40"), HexColor("#ff6f7d")
GREY, LINE, INK, MUTED = HexColor("#f1f3f6"), HexColor("#dde2ea"), HexColor("#18212f"), HexColor("#5a6474")
PALE = HexColor("#dbe3ef")
W, H = A4
M = 40  # margen

SP = [("ASailor", "asailor-logo.png", "https://www.facebook.com/asailor.word"),
      ("Cabildo de Lanzarote", "cabildo.jpg", "https://www.cabildodelanzarote.com/"),
      ("Ayuntamiento de Teguise", "teguise-logo.png", "https://teguise.es/"),
      ("CACT Lanzarote", "cact-logo.png", "https://cactlanzarote.com/"),
      ("Real Club Náutico de Arrecife", "rcna-logo.png", "https://rcna.es/"),
      ("Inox Naval Lanzarote", "inoxnaval-logo.png", "https://www.instagram.com/inoxnavallanzarote/"),
      ("M Sails Lanzarote", "msails-logo.png", "https://www.instagram.com/msails_lanzarote/"),
      ("Hobby Arte Lanzarote", "hobbyarte-logo.png", "https://www.instagram.com/hobbyartelz/"),
      ("Club de Regatas 4Vientos", "cr4vientos-logo.png", "https://www.cr4vientos.com/")]

# ---------- cifras (igual que en la web) ----------
_cls = set()
for _r in R:
    c_ = _r["class"].lower()
    for k, v in [("optimist", "Optimist"), ("420", "420"), ("snipe", "Snipe"), ("470", "470"), ("match", "Match Race"), ("latina", "Vela latina"), ("crucer", "Cruceros"), ("f18", "F18")]:
        if k in c_: _cls.add(v)
STATS = [(str(len(R)), {"es": "resultados documentados", "en": "documented results"}),
         (str(len(_cls)), {"es": "clases navegadas", "en": "classes sailed"}),
         (str(sum(1 for r in R if r["who"] == "juntos" and "mundial" in r["title"]["es"].lower())), {"es": "mundiales juntos", "en": "world championships"}),
         (str(min(r["year"] for r in R if r["year"])), {"es": "primer resultado", "en": "first result"})]


# ---------- utilidades ----------
def text(c, s, x, y, size=11, color=INK, font=BODY, width=None, lead=None, align="left"):
    c.setFillColor(color); c.setFont(font, size)
    lines = simpleSplit(s, font, size, width) if width else [s]
    for ln in lines:
        if align == "right": c.drawRightString(x, y, ln)
        elif align == "center": c.drawCentredString(x, y, ln)
        else: c.drawString(x, y, ln)
        y -= lead or size * 1.38
    return y


def spaced(c, s, x, y, size, color, font=BODY_B, sp=1.6, align="left"):
    wd = pdfmetrics.stringWidth(s, font, size) + sp * (len(s) - 1)
    if align == "right": x -= wd
    c.saveState()
    t = c.beginText(); t.setFont(font, size); t.setCharSpace(sp); t.setFillColor(color)
    t.setTextOrigin(x, y); t.textOut(s); c.drawText(t)
    c.restoreState()
    return wd


def img(c, name, x, y, w, h, cover=True, fx=0.5, fy=0.5):
    p = A / name
    if not p.exists():
        c.setFillColor(NAVY); c.rect(x, y, w, h, 0, 1); return
    ir = ImageReader(str(p)); iw, ih = ir.getSize()
    if cover:
        s = max(w / iw, h / ih); dw, dh = iw * s, ih * s
        c.saveState(); pth = c.beginPath(); pth.rect(x, y, w, h); c.clipPath(pth, 0, 0)
        c.drawImage(ir, x + (w - dw) * fx, y + (h - dh) * fy, dw, dh); c.restoreState()
    else:
        s = min(w / iw, h / ih); dw, dh = iw * s, ih * s
        mask = [235, 255, 235, 255, 235, 255] if name.endswith(".jpg") else "auto"
        c.drawImage(ir, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh, mask=mask)


def round_img(c, name, x, y, w, h, r=10, fx=.5, fy=.5):
    c.saveState(); pth = c.beginPath(); pth.roundRect(x, y, w, h, r); c.clipPath(pth, 0, 0)
    img(c, name, x, y, w, h, True, fx, fy); c.restoreState()


def grad_left(c, x, y, w, h, a0=.94, stop=.72):
    steps = 90
    for i in range(steps):
        t = i / steps
        a = a0 if t < .3 else max(0, a0 * (1 - (t - .3) / (stop - .3)))
        if a <= 0: break
        c.setFillColor(Color(16 / 255, 40 / 255, 74 / 255, alpha=a)); c.rect(x + w * t, y, w / steps + .6, h, 0, 1)


def grad_bottom(c, x, y, w, h, a0=.9):
    steps = 60
    for i in range(steps):
        t = i / steps
        c.setFillColor(Color(16 / 255, 40 / 255, 74 / 255, alpha=a0 * (1 - t))); c.rect(x, y + h * t, w, h / steps + .6, 0, 1)



def photo_overlay(c, name, x, y, w, h, fx=.5, fy=.5, left=(.94, .30, .72), bottom=None, top_bar=26):
    """Foto a sangre con degradados ya fundidos (sin franjas)."""
    from PIL import Image
    import tempfile
    src = A / name
    if not src.exists():
        c.setFillColor(NAVY); c.rect(x, y, w, h, 0, 1); return
    S = 2.4
    pw, ph = int(w * S), int(h * S)
    im = Image.open(src).convert("RGB")
    sc = max(pw / im.width, ph / im.height)
    im = im.resize((max(pw, round(im.width * sc)), max(ph, round(im.height * sc))), Image.LANCZOS)
    ox = round((im.width - pw) * fx); oy = round((im.height - ph) * (1 - fy))
    im = im.crop((ox, oy, ox + pw, oy + ph))
    navy = Image.new("RGB", (pw, ph), (16, 40, 74))
    a0, s0, s1 = left
    col = Image.new("L", (pw, 1))
    for i in range(pw):
        t = i / pw
        a = a0 if t < s0 else max(0.0, a0 * (1 - (t - s0) / (s1 - s0)))
        col.putpixel((i, 0), int(255 * a))
    mask = col.resize((pw, ph))
    if bottom:
        bh, ba = int(bottom[0] * S), bottom[1]
        row = Image.new("L", (1, ph))
        for j in range(ph):
            d = ph - j
            row.putpixel((0, j), int(255 * ba * max(0, 1 - d / bh)) if d < bh else 0)
        from PIL import ImageChops
        mask = ImageChops.lighter(mask, row.resize((pw, ph)))
    if top_bar:
        from PIL import ImageDraw
        ImageDraw.Draw(mask).rectangle([0, 0, pw, int(top_bar * S)], fill=int(255 * .85))
    im = Image.composite(navy, im, mask)
    tmp = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False).name
    im.save(tmp, "JPEG", quality=88)
    c.drawImage(tmp, x, y, w, h)

def sail(c, x, y, s=1.0, color=CORAL):
    """Logo de vela; (x, y) = esquina inferior izquierda; alto ≈ 36*s."""
    c.saveState(); c.setFillColor(color); c.setStrokeColor(color)
    def P(pts):
        p = c.beginPath(); p.moveTo(x + pts[0][0] * s, y + (40 - pts[0][1]) * s)
        for px, py in pts[1:]: p.lineTo(x + px * s, y + (40 - py) * s)
        p.close(); return p
    c.setLineWidth(2.2 * s); c.line(x + 20 * s, y + 37 * s, x + 20 * s, y + 11 * s)
    c.drawPath(P([(21.5, 5.5), (33, 26), (21.5, 26)]), stroke=0, fill=1)
    c.setFillAlpha(.75); c.drawPath(P([(18.5, 9), (8.5, 26), (18.5, 26)]), stroke=0, fill=1); c.setFillAlpha(1)
    c.drawPath(P([(5, 30), (35, 30), (31.5, 34.5), (8.5, 34.5)]), stroke=0, fill=1)
    c.restoreState()


def brand(c, x, y, s=1.0, sub=True, color=white):
    sail(c, x, y - 4 * s, s)
    text(c, "AG", x + 46 * s, y + 10 * s, 26 * s, color, H3)
    wd = pdfmetrics.stringWidth("AG ", H3, 26 * s)
    text(c, "ESP7", x + 46 * s + wd, y + 10 * s, 26 * s, CORAL, H2)
    if sub: spaced(c, "470 SAILING TEAM · LANZAROTE", x + 46 * s, y - 3 * s, 7 * s, color, BODY_B, 1.4 * s)


def eyebrow(c, s, x, y, color=RED):
    c.setStrokeColor(color); c.setLineWidth(1.6); c.line(x, y + 3, x + 18, y + 3)
    spaced(c, s.upper(), x + 26, y, 8, color, BODY_B, 1.6)


def qrcode(c, url, x, y, s=86, bg=True):
    if bg:
        c.setFillColor(white); c.roundRect(x - 6, y - 6, s + 12, s + 12, 8, 0, 1)
    q = qr.QrCodeWidget(url); b = q.getBounds()
    d = Drawing(s, s, transform=[s / (b[2] - b[0]), 0, 0, s / (b[3] - b[1]), 0, 0]); d.add(q)
    renderPDF.draw(d, c, x, y); c.linkURL(url, (x, y, x + s, y + s))


def logos_grid(c, x, y, w, rows=2, cell_h=54, link=True, bg=None):
    cols = (len(SP) + rows - 1) // rows; cw = w / cols
    for i, (name, f, u) in enumerate(SP):
        cx = x + (i % cols) * cw; cy = y - (i // cols) * (cell_h + 10)
        if bg:
            c.setFillColor(bg); c.roundRect(cx + 4, cy, cw - 8, cell_h, 8, 0, 1)
        img(c, f, cx + 12, cy + 7, cw - 24, cell_h - 14, cover=False)
        if link: c.linkURL(u, (cx + 4, cy, cx + cw - 4, cy + cell_h))


def footer(c, n, total=7):
    c.setFillColor(NAVY); c.rect(0, 0, W, 30, 0, 1)
    sail(c, M, 6, .45)
    text(c, "AG", M + 22, 11, 11, white, H3)
    text(c, "ESP7", M + 22 + pdfmetrics.stringWidth("AG ", H3, 11), 11, 11, CORAL, H2)
    spaced(c, "AGESP7.ES  ·  @AG_ESP7", W / 2, 11, 7.5, white, BODY_B, 1.4, align="right")
    c.linkURL("https://agesp7.es", (W / 2 - 110, 6, W / 2, 22))
    text(c, f"{n} / {total}", W - M, 11, 9, white, BODY_M, align="right")


def page_head(c, kicker, title):
    c.setFillColor(NAVY); c.rect(0, H - 96, W, 96, 0, 1)
    spaced(c, "LANZAROTE · ISLAS CANARIAS", M, H - 20, 7, PALE, BODY_M, 1.6)
    spaced(c, "@AG_ESP7", W - M, H - 20, 7, PALE, BODY_B, 1.4, align="right")
    c.setStrokeColor(Color(1, 1, 1, alpha=.15)); c.setLineWidth(.6); c.line(0, H - 30, W, H - 30)
    brand(c, W - M - 152, H - 70, .8)
    c.setStrokeColor(CORAL); c.setLineWidth(1.6); c.line(M, H - 52, M + 18, H - 52)
    spaced(c, kicker.upper(), M + 26, H - 55, 8, CORAL, BODY_B, 1.6)
    text(c, title, M, H - 83, 26, white, H1)


def result_card(c, x, y, w, h, lang="es"):
    c.setFillColor(RED); c.roundRect(x, y, w, h, 12, 0, 1)
    spaced(c, "CAMPEONATO DE ESPAÑA · 2026" if lang == "es" else "SPANISH CHAMPIONSHIP · 2026", x + 16, y + h - 22, 7.5, white, BODY_B, 1.5)
    text(c, "2", x + 16, y + h - 76, 56, white, H2)
    text(c, "º", x + 16 + pdfmetrics.stringWidth("2", H2, 56), y + h - 50, 22, white, H2)
    tx = x + 74
    text(c, "Sub-24 · 470 Mixto" if lang == "es" else "U24 · Mixed 470", tx, y + h - 55, 19, white, H3)
    text(c, "4.º absoluto · Vilagarcía de Arousa" if lang == "es" else "4th overall · Vilagarcía de Arousa", tx, y + h - 70, 8.6, white, BODY)
    c.setStrokeColor(Color(1, 1, 1, alpha=.4)); c.setLineWidth(.8); c.line(x + 16, y + 30, x + w - 16, y + 30)
    text(c, ("El trabajo tiene su recompensa" if lang == "es" else "Hard work pays off"), x + 16, y + 13, 9, white, BODY_B)
    c.linkURL("https://agesp7.es/" + ("" if lang == "es" else "en/") + "palmares/", (x, y, x + w, y + h))


def stats_grid(c, x, y, w, h, lang="es"):
    c.setFillColor(NAVY); c.roundRect(x, y, w, h, 12, 0, 1)
    cw, ch = w / 2, h / 2
    for i, (n, lbl) in enumerate(STATS):
        cx = x + (i % 2) * cw + 20; cy = y + h - (i // 2 + 1) * ch
        c.setFillColor(CORAL); c.rect(cx - 6, cy + 10, 2.4, ch - 20, 0, 1)
        text(c, n, cx + 4, cy + ch - 34, 26, white, H1)
        text(c, lbl[lang], cx + 4, cy + 13, 8.3, PALE, BODY, width=cw - 30)


def stats_band(c, x, y, w, h, lang="es"):
    c.setFillColor(NAVY); c.roundRect(x, y, w, h, 12, 0, 1)
    cw = w / 4
    for i, (n, lbl) in enumerate(STATS):
        cx = x + i * cw + 18
        c.setFillColor(CORAL); c.rect(cx - 6, y + 16, 2.4, h - 32, 0, 1)
        text(c, n, cx + 4, y + h - 46, 30, white, H1)
        text(c, lbl[lang], cx + 4, y + h - 62, 8.3, PALE, BODY, width=cw - 26, lead=10.5)


# ---------- tarjeta ----------
def card(lang):
    es = lang == "es"
    f = OUT / ("tarjeta-presentacion-ag-esp7.pdf" if es else "presentation-card-ag-esp7-en.pdf")
    c = canvas.Canvas(str(f), pagesize=A4)
    c.setTitle("AG ESP7 · " + ("Tarjeta de presentación" if es else "Presentation card")); c.setAuthor("AG ESP7")
    c.setSubject("470 Sailing Team · Lanzarote")
    top = 358
    photo_overlay(c, "sailing.jpg", 0, H - top, W, top, fx=.7, fy=.5, left=(.94, .30, .72), bottom=(70, .55))
    spaced(c, "LANZAROTE · " + ("ISLAS CANARIAS" if es else "CANARY ISLANDS"), M, H - 17, 7, white, BODY_M, 1.6)
    spaced(c, "@AG_ESP7", W - M, H - 17, 7, white, BODY_B, 1.4, align="right")
    brand(c, M, H - 74, 1.0)
    lines = ["Una isla.", "Un equipo.", "Todo por navegar."] if es else ["One island.", "One team.", "So much ahead."]
    yy = H - 170
    for i, ln in enumerate(lines):
        text(c, ln, M, yy, 46, CORAL if i == 2 else white, H1); yy -= 46
    text(c, "Andrea Stinga · Gabriel Gallego", M, yy - 6, 13, white, BODY_M)
    text(c, ("Foto" if es else "Photo") + ": Clara Giraldo / RCNA", W - M, H - top + 8, 7, white, BODY, align="right")
    y0 = H - top - 18
    eyebrow(c, "La tripulación" if es else "The crew", M, y0 - 8)
    text(c, "Andrea Stinga", M, y0 - 36, 21, NAVY, H2)
    text(c, ("Patrona · rumbo, táctica y decisiones al timón" if es else "Helm · course, tactics and decisions"), M, y0 - 51, 9, MUTED)
    text(c, "Gabriel Gallego", M, y0 - 78, 21, NAVY, H2)
    text(c, ("Tripulante · equilibrio, maniobra y coordinación" if es else "Crew · balance, manoeuvres and coordination"), M, y0 - 93, 9, MUTED)
    result_card(c, W - M - 236, y0 - 112, 236, 112, lang)
    stats_band(c, M, y0 - 206, W - 2 * M, 80, lang)
    eyebrow(c, "Nos apoyan" if es else "Our supporters", M, y0 - 228)
    logos_grid(c, M, y0 - 286, W - 2 * M, rows=2, cell_h=46)
    c.setFillColor(NAVY); c.rect(0, 0, W, 104, 0, 1)
    brand(c, M, 64, .9)
    text(c, "agesp7.es", M, 28, 18, white, H2); c.linkURL("https://agesp7.es", (M, 22, M + 80, 44))
    text(c, "@ag_esp7", M + 96, 28, 18, CORAL, H2); c.linkURL("https://www.instagram.com/ag_esp7/", (M + 96, 22, M + 176, 44))
    spaced(c, "28° 57' N · 13° 32' W", M, 12, 7, PALE, BODY_M, 1.5)
    url = "https://agesp7.es/" + ("" if es else "en/") + "presentacion/"
    qrcode(c, url, W - M - 70, 18, 66)
    text(c, ("Escanea para ver" if es else "Scan to view"), W - M - 86, 54, 8, white, BODY_M, align="right")
    text(c, ("la presentación" if es else "the presentation"), W - M - 86, 43, 8, white, BODY_M, align="right")
    c.showPage(); c.save(); print("OK", f.name)


# ---------- dossier ----------
def dossier():
    f = OUT / "dossier-patrocinio-ag-esp7.pdf"
    c = canvas.Canvas(str(f), pagesize=A4)
    c.setTitle("AG ESP7 · Dossier de patrocinio"); c.setAuthor("AG ESP7"); c.setSubject("470 Sailing Team · Lanzarote")

    # 1 · Portada
    photo_overlay(c, "sailing.jpg", 0, 0, W, H, fx=.68, fy=.5, left=(.9, .30, .8), bottom=(320, .85))
    spaced(c, "LANZAROTE · ISLAS CANARIAS", M, H - 17, 7, white, BODY_M, 1.6)
    spaced(c, "SIGUE NUESTRA ESTELA  @AG_ESP7", W - M, H - 17, 7, white, BODY_B, 1.3, align="right")
    brand(c, M, H - 80, 1.15)
    c.setStrokeColor(CORAL); c.setLineWidth(1.8); c.line(M, 318, M + 22, 318)
    spaced(c, "DOSSIER DE PATROCINIO", M + 30, 315, 9, CORAL, BODY_B, 1.8)
    yy = 262
    for i, ln in enumerate(["Una isla.", "Un equipo.", "Todo por navegar."]):
        text(c, ln, M, yy, 58, CORAL if i == 2 else white, H1); yy -= 58
    text(c, "Andrea Stinga y Gabriel Gallego · 470 Mixto · Real Club Náutico de Arrecife", M, yy - 6, 11, white, BODY_M)
    c.setStrokeColor(Color(1, 1, 1, alpha=.25)); c.line(M, 44, W - M, 44)
    spaced(c, "28° 57' N   13° 32' W   LANZAROTE · ISLAS CANARIAS", M, 26, 7.5, white, BODY_M, 1.6)
    text(c, "Foto: Clara Giraldo / RCNA", W - M, 26, 7.5, white, BODY, align="right")
    c.showPage()

    # 2 · Tripulación
    page_head(c, "La tripulación", "Dos regatistas, un barco")
    round_img(c, "sailing-action.jpg", M, H - 326, W - 2 * M, 214, 14, fy=.45)
    colw = (W - 2 * M - 20) / 2
    for k, (who, name, role, desc, photo) in enumerate([
            ("andrea", "Andrea Stinga", "PATRONA", "Rumbo, táctica y decisiones al timón. Empezó en Optimist, con resultados documentados desde 2016, y comparte con Gabriel el recorrido por 420, Snipe y 470.", "optimist-2581-1.jpg"),
            ("gabriel", "Gabriel Gallego", "TRIPULANTE", "Equilibrio, maniobra y coordinación. Además de la vela doble con Andrea, navega con otras tripulaciones en Match Race, vela latina y cruceros.", "gabriel-matchrace-2025.jpg")]):
        x = M + k * (colw + 20); y = H - 344
        c.setFillColor(GREY); c.roundRect(x, 46, colw, y - 46, 12, 0, 1)
        round_img(c, photo, x + 14, y - 100, 86, 86, 10)
        rw = pdfmetrics.stringWidth(role, BODY_B, 7.5) + 1.2 * (len(role) - 1) + 18
        c.setFillColor(RED); c.roundRect(x + 112, y - 34, rw, 16, 4, 0, 1)
        spaced(c, role, x + 121, y - 29, 7.5, white, BODY_B, 1.2)
        text(c, name, x + 112, y - 62, 22, NAVY, H2)
        yy = text(c, desc, x + 14, y - 122, 9.2, INK, BODY, width=colw - 28, lead=13)
        yy -= 8
        text(c, "RESULTADOS DESTACADOS", x + 14, yy, 8, RED, BODY_B); yy -= 16
        for r in [r for r in R if r["who"] == who]:
            yy = text(c, f"{r['year']} · {r['class']}", x + 14, yy, 9, NAVY, BODY_B)
            yy = text(c, f"{r['title']['es']} — {r['category']['es']}", x + 14, yy + 2, 8.6, INK, BODY, width=colw - 28, lead=11.5) - 5
    footer(c, 2); c.showPage()

    # 3 · Resultados juntos
    page_head(c, "Trayectoria juntos", "Del 420 al 470 olímpico")
    result_card(c, M, H - 232, 236, 118)
    stats_grid(c, M + 250, H - 232, W - 2 * M - 250, 118)
    yy = H - 262
    eyebrow(c, "Resultados juntos", M, yy); yy -= 22
    sel = [r for r in R if r["who"] == "juntos" and r["id"] != "ce-470-2026" and r.get("dossier", True) and r["id"] != "snipe-worlds-2024"]
    for r in sel:
        yr = str(r["year"]) if r["year"] else "Sin año"
        c.setFillColor(GREY); c.roundRect(M, yy - 30, W - 2 * M, 38, 8, 0, 1)
        c.setFillColor(NAVY); c.circle(M + 22, yy - 11, 14, 0, 1)
        text(c, f"{r['place']}º", M + 22, yy - 16, 12, white, H2, align="center")
        text(c, f"{yr} · {r['class']} · {r['title']['es']}", M + 46, yy - 6, 10.5, NAVY, BODY_B)
        text(c, r["category"]["es"], M + 46, yy - 21, 9, MUTED, BODY)
        yy -= 44
    yy -= 4
    eyebrow(c, "Experiencia internacional", M, yy); yy -= 22
    intl = sorted([r for r in R if r["who"] == "juntos" and (not r.get("dossier", True) or r["id"] == "snipe-worlds-2024")], key=lambda r: -r["year"])
    for r in intl:
        where = r.get("loc", {}).get("es", "")
        yy = text(c, f"{r['year']} · {r['title']['es']} ({r['class']}) · {where}", M, yy, 9.6, NAVY, BODY_B)
        yy = text(c, r["category"]["es"], M, yy + 2, 9, MUTED, BODY) - 6
    text(c, "Todos los resultados, con su fuente, en agesp7.es/palmares", M, 44, 8.5, MUTED, BODY)
    c.linkURL("https://agesp7.es/palmares/", (M, 40, M + 260, 54))
    footer(c, 3); c.showPage()

    # 4 · Tu marca a bordo
    page_head(c, "Patrocinio", "Tu marca a bordo")
    round_img(c, "team.jpg", M, H - 300, W - 2 * M, 190, 14, fy=.5)
    blocks = [("Visibilidad", "Presencia en barco, equipación y soportes, sujeta a los espacios disponibles y a la normativa de cada competición."),
              ("Contenido", "Contenidos de entrenamientos y regatas para tus canales y los nuestros."),
              ("Menciones y acciones", "Menciones en web y redes, y acciones conjuntas acordadas."),
              ("Seguimiento", "Información de las acciones realizadas y de los resultados deportivos.")]
    bw = (W - 2 * M - 16) / 2
    for i, (t, d) in enumerate(blocks):
        x = M + (i % 2) * (bw + 16); y = H - 320 - (i // 2) * 104
        c.setFillColor(GREY); c.roundRect(x, y - 92, bw, 92, 10, 0, 1)
        c.setFillColor(RED); c.rect(x, y - 92, 4, 92, 0, 1)
        text(c, t, x + 18, y - 28, 17, NAVY, H2)
        text(c, d, x + 18, y - 46, 9.2, INK, BODY, width=bw - 34, lead=12.5)
    y = H - 548
    eyebrow(c, "Qué cubre tu apoyo", M, y); y -= 28
    x = M
    for tag in ["Desplazamientos", "Transporte del barco", "Inscripciones", "Mantenimiento", "Material", "Preparación deportiva"]:
        tw = pdfmetrics.stringWidth(tag, BODY_B, 9) + 22
        if x + tw > W - M: x = M; y -= 30
        c.setFillColor(NAVY); c.roundRect(x, y - 7, tw, 22, 6, 0, 1)
        text(c, tag, x + 11, y, 9, white, BODY_B); x += tw + 8
    text(c, "Foto: Clara Giraldo / RCNA", W - M, H - 314, 7, MUTED, BODY, align="right")
    footer(c, 4); c.showPage()

    # 5 · Modalidades
    page_head(c, "Modalidades", "Cómo colaborar")
    y = H - 116
    for i, (t, pr, per, d) in enumerate([
            ("Patrocinador principal", "12.000 €", "por temporada", "Solo uno. Tu logo, el más grande en vela, casco y ropa. Portada de la web, vídeo de temporada y una jornada navegando con el equipo."),
            ("Patrocinador de una regata", "4.000 €", "por regata", "Haces posible una competición concreta: logo en el casco, publicaciones antes, durante y después, e informe final."),
            ("Regata o trofeo con tu nombre", "3.000 €", "por evento", "«Trofeo Tu Empresa»: nombre del evento, cartelería, entrega de premios, fotos y vídeo. En pruebas acordadas con el club organizador."),
            ("Colaborador oficial", "1.000 €", "por temporada", "Logo en la ropa y en la web, y cuatro publicaciones al año."),
            ("Amigo del equipo", "300 €", "por temporada", "Tu nombre en la web y un agradecimiento en redes."),
            ("Colaborador técnico", "En especie", "material o servicios", "Material, mantenimiento, preparación o servicios profesionales. La visibilidad se acuerda según lo que aportes.")]):
        top = i == 0
        c.setFillColor(NAVY if top else GREY); c.roundRect(M, y - 88, W - 2 * M, 88, 12, 0, 1)
        text(c, t, M + 20, y - 28, 18, white if top else NAVY, H2)
        text(c, d, M + 20, y - 46, 9.6, PALE if top else INK, BODY, width=W - 2 * M - 190, lead=13)
        x = W - M - 20
        if i < 5: text(c, "DESDE", x, y - 24, 7.5, CORAL if top else RED, BODY_B, align="right")
        text(c, pr, x, y - 50, 26, white if top else NAVY, H1, align="right")
        text(c, per, x, y - 66, 8.5, PALE if top else MUTED, BODY, align="right")
        y -= 97
    text(c, "Importes orientativos: cada acuerdo se define contigo y se cierra por escrito. La publicidad en el barco y la ropa se ajusta a la normativa de la clase y de cada competición.", M, 58, 8.5, MUTED, BODY, width=W - 2 * M, lead=11)
    footer(c, 5); c.showPage()

    # 6 · A qué se destina
    page_head(c, "A qué se destina", "Competir fuera desde una isla")
    text(c, "Para medirnos con los mejores hay que salir de Canarias: cada regata en la Península o en Europa suma vuelos, barco, alojamiento e inscripción.", M, H - 124, 11, INK, BODY, width=W - 2 * M, lead=15)
    y = H - 172
    eyebrow(c, "Coste estimado de una regata fuera · 2 personas, unos 8 días", M, y); y -= 16
    for i, (a, b) in enumerate([("Vuelos", "600 – 1.000 €"), ("Alojamiento", "900 – 1.500 €"), ("Transporte o alquiler del barco", "1.000 – 2.000 €"), ("Coche", "400 – 700 €"), ("Comidas", "500 – 700 €"), ("Inscripción", "440 – 540 €")]):
        if i % 2 == 0:
            c.setFillColor(GREY); c.roundRect(M, y - 28, W - 2 * M, 28, 6, 0, 1)
        text(c, a, M + 16, y - 18, 11, INK, BODY); text(c, b, W - M - 16, y - 18, 11, NAVY, BODY_B, align="right"); y -= 28
    y -= 6
    c.setFillColor(NAVY); c.roundRect(M, y - 46, W - 2 * M, 46, 10, 0, 1)
    text(c, "Total por regata", M + 16, y - 30, 17, white, H2); text(c, "3.800 – 6.400 €", W - M - 16, y - 31, 22, white, H1, align="right"); y -= 58
    c.setFillColor(RED); c.roundRect(M, y - 46, W - 2 * M, 46, 10, 0, 1)
    text(c, "Temporada con seis regatas fuera", M + 16, y - 30, 17, white, H2); text(c, "23.000 – 39.000 €", W - M - 16, y - 31, 22, white, H1, align="right"); y -= 64
    text(c, "Estimación propia, sin entrenador ni velas nuevas. Inscripción: referencia del Trofeo Princesa Sofía 2024 para barcos de dos tripulantes.", M, y, 8.5, MUTED, BODY, width=W - 2 * M, lead=11)
    y -= 44
    eyebrow(c, "Pasos", M, y); y -= 18
    sw = (W - 2 * M - 30) / 4
    for i, s in enumerate(["Elegir objetivos", "Concretar aportación y alcance", "Acordar acciones, fechas y permisos por escrito", "Compartir seguimiento"]):
        x = M + i * (sw + 10)
        c.setFillColor(GREY); c.roundRect(x, y - 116, sw, 116, 10, 0, 1)
        c.setFillColor(RED); c.circle(x + 26, y - 26, 15, 0, 1)
        text(c, str(i + 1), x + 26, y - 32, 16, white, H2, align="center")
        text(c, s, x + 14, y - 60, 10.5, NAVY, BODY_B, width=sw - 26, lead=13.5)
    footer(c, 6); c.showPage()

    # 7 · Apoyos y contacto
    page_head(c, "Nos apoyan", "Gracias por navegar con nosotros")
    logos_grid(c, M, H - 186, W - 2 * M, rows=2, cell_h=72, bg=GREY)
    y = H - 296
    for name, _, u in SP:
        text(c, name, M, y, 9, NAVY, BODY_B)
        text(c, u.replace("https://", "").replace("www.", "").rstrip("/"), M + 170, y, 9, MUTED, BODY)
        c.linkURL(u, (M, y - 3, W - M, y + 10)); y -= 15
    c.setFillColor(NAVY); c.roundRect(M, 58, W - 2 * M, 250, 16, 0, 1)
    brand(c, M + 28, 262, 1.0)
    text(c, "Hablemos", M + 28, 208, 38, white, H1)
    text(c, "Cuéntanos tu idea y la convertimos en una propuesta a medida.", M + 28, 186, 10.5, PALE, BODY, width=280)
    text(c, "WHATSAPP", M + 28, 150, 8, CORAL, BODY_B); text(c, "+34 633 33 73 83", M + 28, 130, 20, white, H2)
    c.linkURL("https://wa.me/34633337383", (M + 28, 124, M + 200, 158))
    text(c, "WEB", M + 28, 106, 8, CORAL, BODY_B); text(c, "agesp7.es/patrocinio", M + 28, 90, 14, white, H3)
    c.linkURL("https://agesp7.es/patrocinio/", (M + 28, 84, M + 150, 114))
    text(c, "INSTAGRAM", M + 180, 106, 8, CORAL, BODY_B); text(c, "@ag_esp7", M + 180, 90, 14, white, H3)
    c.linkURL("https://www.instagram.com/ag_esp7/", (M + 180, 84, M + 260, 114))
    qrcode(c, "https://agesp7.es/presentacion/", W - M - 148, 114, 116)
    text(c, "agesp7.es/presentacion", W - M - 90, 88, 8.5, white, BODY_M, align="center")
    footer(c, 7); c.showPage(); c.save(); print("OK", f.name)


if __name__ == "__main__":
    card("es"); card("en"); dossier()
