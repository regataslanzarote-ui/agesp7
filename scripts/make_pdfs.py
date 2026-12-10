#!/usr/bin/env python3
"""Genera dist/descargas/: tarjeta de presentación (ES y EN) y dossier de patrocinio (6 págs., ES).
Texto seleccionable y enlaces. Si falta una imagen, se dibuja un bloque azul marino."""
import json, pathlib
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF

ROOT = pathlib.Path(__file__).resolve().parent.parent
A = ROOT / "dist" / "assets"
OUT = ROOT / "dist" / "descargas"; OUT.mkdir(parents=True, exist_ok=True)
R = json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))
NAVY, RED, GREY, INK = HexColor("#10284a"), HexColor("#d52d40"), HexColor("#f1f3f6"), HexColor("#18212f")
W, H = A4
SP = [("ASailor", "asailor-logo.png", "https://www.facebook.com/asailor.word"),
      ("Cabildo de Lanzarote", "cabildo.jpg", "https://www.cabildodelanzarote.com/"),
      ("Ayuntamiento de Teguise", "teguise-logo.png", "https://teguise.es/"),
      ("CACT Lanzarote", "cact-logo.png", "https://cactlanzarote.com/"),
      ("Real Club Náutico de Arrecife", "rcna-logo.png", "https://rcna.es/")]

def img(c, name, x, y, w, h, cover=True):
    p = A / name
    if not p.exists():
        c.setFillColor(NAVY); c.rect(x, y, w, h, 0, 1); return
    ir = ImageReader(str(p)); iw, ih = ir.getSize()
    if cover:
        s = max(w / iw, h / ih); dw, dh = iw * s, ih * s
        c.saveState(); pth = c.beginPath(); pth.rect(x, y, w, h); c.clipPath(pth, 0, 0)
        c.drawImage(ir, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh); c.restoreState()
    else:
        s = min(w / iw, h / ih); dw, dh = iw * s, ih * s
        mask = [235, 255, 235, 255, 235, 255] if name.endswith(".jpg") else "auto"
        c.drawImage(ir, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh, mask=mask)

def text(c, s, x, y, size=11, color=INK, font="Helvetica", width=None, lead=None):
    c.setFillColor(color); c.setFont(font, size)
    lines = simpleSplit(s, font, size, width) if width else [s]
    for ln in lines:
        c.drawString(x, y, ln); y -= lead or size * 1.35
    return y

def logos(c, y, h=46, link=True):
    n = len(SP); gw = (W - 80) / n
    for i, (name, f, u) in enumerate(SP):
        x = 40 + i * gw
        if f and (A / f).exists():
            img(c, f, x + 8, y, gw - 16, h, cover=False)
        else:
            c.setFillColor(NAVY); c.roundRect(x + 8, y + 6, gw - 16, h - 12, 6, 0, 1)
            from reportlab.pdfbase.pdfmetrics import stringWidth
            lab = name.upper() if len(name) < 10 else name; fs = 11
            while fs > 6 and stringWidth(lab, "Helvetica-Bold", fs) > gw - 26: fs -= 0.5
            c.setFillColor(white); c.setFont("Helvetica-Bold", fs); c.drawCentredString(x + gw / 2, y + h / 2 - fs / 3, lab)
        if link: c.linkURL(u, (x, y, x + gw, y + h))

def qrcode(c, url, x, y, s=90):
    q = qr.QrCodeWidget(url); b = q.getBounds(); d = Drawing(s, s, transform=[s / (b[2] - b[0]), 0, 0, s / (b[3] - b[1]), 0, 0]); d.add(q)
    renderPDF.draw(d, c, x, y); c.linkURL(url, (x, y, x + s, y + s))

def header(c, title):
    c.setFillColor(NAVY); c.rect(0, H - 70, W, 70, 0, 1)
    text(c, "AG ESP7", 40, H - 42, 20, white, "Helvetica-Bold")
    text(c, "470 SAILING TEAM · LANZAROTE", 40, H - 58, 8, white)
    c.setFillColor(RED); c.rect(W - 230, H - 70, 230, 70, 0, 1)
    text(c, title, W - 215, H - 42, 13, white, "Helvetica-Bold")

def footer(c, n):
    c.setFillColor(NAVY); c.rect(0, 0, W, 28, 0, 1)
    text(c, "agesp7.es · Instagram @ag_esp7", 40, 10, 9, white); c.linkURL("https://agesp7.es", (40, 6, 140, 22))
    text(c, str(n), W - 50, 10, 9, white)

def card(lang):
    es = lang == "es"
    f = OUT / ("tarjeta-presentacion-ag-esp7.pdf" if es else "presentation-card-ag-esp7-en.pdf")
    c = canvas.Canvas(str(f), pagesize=A4); c.setTitle("AG ESP7 · " + ("Tarjeta de presentación" if es else "Presentation card")); c.setAuthor("AG ESP7")
    img(c, "sailing.jpg", 0, H * 0.45, W, H * 0.55)
    c.setFillColor(NAVY); c.setFillAlpha(0.75); c.rect(0, H - 110, W, 110, 0, 1); c.setFillAlpha(1)
    text(c, "AG ESP7", 40, H - 60, 30, white, "Helvetica-Bold"); text(c, "470 SAILING TEAM · LANZAROTE", 40, H - 82, 11, white)
    text(c, "Foto: Clara Giraldo / RCNA" if es else "Photo: Clara Giraldo / RCNA", W - 170, H * 0.45 + 8, 8, white)
    y = H * 0.45 - 50
    for ln in (["Una isla.", "Un equipo.", "Todo por navegar."] if es else ["One island.", "One team.", "So much ahead."]):
        text(c, ln, 40, y, 26, NAVY if "navegar" not in ln and "ahead" not in ln else RED, "Helvetica-Bold"); y -= 30
    y -= 10
    y = text(c, "Andrea Stinga — " + ("patrona" if es else "helm"), 40, y, 13, INK, "Helvetica-Bold")
    y = text(c, "Gabriel Gallego — " + ("tripulante" if es else "crew"), 40, y, 13, INK, "Helvetica-Bold")
    c.setFillColor(RED); c.roundRect(W - 250, H * 0.45 - 165, 210, 120, 10, 0, 1)
    text(c, "2.º", W - 232, H * 0.45 - 92, 40, white, "Helvetica-Bold")
    text(c, "España sub-24" if es else "Spain U24", W - 160, H * 0.45 - 78, 13, white, "Helvetica-Bold")
    text(c, ("4.º absoluto · 470 Mixto" if es else "4th overall · Mixed 470"), W - 232, H * 0.45 - 120, 11, white)
    text(c, ("Campeonato de España 2026" if es else "Spanish Championship 2026"), W - 232, H * 0.45 - 136, 10, white)
    text(c, "Nos apoyan" if es else "Our supporters", 40, 172, 11, NAVY, "Helvetica-Bold")
    logos(c, 112)
    qrcode(c, "https://agesp7.es/" + ("" if es else "en/") + "presentacion/", W - 130, 30, 90)
    text(c, "agesp7.es", 40, 80, 16, NAVY, "Helvetica-Bold"); c.linkURL("https://agesp7.es", (40, 74, 140, 96))
    text(c, "@ag_esp7", 40, 58, 13, RED, "Helvetica-Bold"); c.linkURL("https://www.instagram.com/ag_esp7/", (40, 52, 120, 72))
    c.showPage(); c.save(); print("OK", f.name)

def dossier():
    f = OUT / "dossier-patrocinio-ag-esp7.pdf"
    c = canvas.Canvas(str(f), pagesize=A4); c.setTitle("AG ESP7 · Dossier de patrocinio"); c.setAuthor("AG ESP7")
    # 1 Portada
    img(c, "sailing.jpg", 0, 0, W, H)
    c.setFillColor(NAVY); c.setFillAlpha(0.8); c.rect(0, 0, W, H * 0.42, 0, 1); c.setFillAlpha(1)
    text(c, "DOSSIER DE PATROCINIO", 40, H * 0.42 - 50, 12, HexColor("#ff8a98"), "Helvetica-Bold")
    y = H * 0.42 - 95
    for ln in ["Una isla.", "Un equipo.", "Todo por navegar."]:
        text(c, ln, 40, y, 34, white, "Helvetica-Bold"); y -= 40
    text(c, "Andrea Stinga y Gabriel Gallego · 470 Mixto · Lanzarote", 40, y - 6, 13, white)
    text(c, "Foto: Clara Giraldo / RCNA", 40, 30, 8, white)
    c.showPage()
    # 2 Tripulación
    header(c, "La tripulación")
    img(c, "sailing-action.jpg", 40, H - 330, W - 80, 240)
    y = H - 370
    y = text(c, "Andrea Stinga · patrona", 40, y, 16, NAVY, "Helvetica-Bold")
    y = text(c, "Rumbo, táctica y decisiones al timón. Empezó en Optimist, con resultados documentados desde 2016, y comparte con Gabriel el recorrido por 420, Snipe y 470.", 40, y, 11, width=W - 80)
    for r in [x for x in R if x["who"] == "andrea"]:
        y = text(c, f"• {r['year']} · {r['class']} · {r['title']['es']} — {r['category']['es']}", 50, y, 10.5, width=W - 100)
    y -= 14
    y = text(c, "Gabriel Gallego · tripulante", 40, y, 16, NAVY, "Helvetica-Bold")
    y = text(c, "Equilibrio, maniobra y coordinación. Además de la vela doble con Andrea, navega con otras tripulaciones en Match Race, vela latina y cruceros.", 40, y, 11, width=W - 80)
    for r in [x for x in R if x["who"] == "gabriel"]:
        y = text(c, f"• {r['year']} · {r['class']} · {r['title']['es']} — {r['category']['es']}", 50, y, 10.5, width=W - 100)
    footer(c, 2); c.showPage()
    # 3 Resultados conjuntos
    header(c, "Resultados juntos")
    c.setFillColor(RED); c.roundRect(40, H - 210, W - 80, 110, 10, 0, 1)
    text(c, "2.º España sub-24 · 4.º absoluto", 60, H - 140, 22, white, "Helvetica-Bold")
    text(c, "Campeonato de España de 470 Mixto · Vilagarcía de Arousa · 2026 · 31 puntos en 9 mangas", 60, H - 165, 11, white)
    text(c, "Con el apoyo de CACT Lanzarote · Real Club Náutico de Arrecife", 60, H - 185, 10, white)
    y = H - 245
    for r in [x for x in R if x["who"] == "juntos" and x["id"] != "ce-470-2026" and x.get("dossier", True)]:
        yr = str(r["year"]) if r["year"] else "Sin año documentado"
        y = text(c, f"{yr} · {r['class']} · {r['title']['es']}", 40, y, 12, NAVY, "Helvetica-Bold")
        y = text(c, r["category"]["es"] + (" — " + r["note"]["es"] if r.get("note") else ""), 40, y, 10.5, width=W - 80) - 8
    footer(c, 3); c.showPage()
    # 4 Propuesta para marcas
    header(c, "Tu marca a bordo")
    img(c, "team.jpg", 40, H - 320, W - 80, 230)
    y = H - 360
    for t, d in [("Visibilidad", "Presencia en barco, equipación y soportes, sujeta a espacios disponibles y a la normativa de cada competición."),
                 ("Contenido", "Contenidos de entrenamientos y regatas para tus canales y los nuestros."),
                 ("Menciones y acciones conjuntas", "Menciones en web y redes, y acciones conjuntas acordadas."),
                 ("Seguimiento", "Información de las acciones realizadas y de los resultados deportivos.")]:
        y = text(c, t, 40, y, 13, NAVY, "Helvetica-Bold"); y = text(c, d, 40, y, 11, width=W - 80) - 8
    y = text(c, "Qué cubre el apoyo", 40, y - 6, 13, RED, "Helvetica-Bold")
    text(c, "Desplazamientos · Transporte del barco · Inscripciones · Mantenimiento · Material · Preparación deportiva", 40, y, 11, width=W - 80)
    footer(c, 4); c.showPage()
    # 5 Modalidades y pasos
    header(c, "Cómo colaborar")
    y = H - 120
    for i, (t, d) in enumerate([("Patrocinador principal / alianza de temporada", "Presencia destacada durante la temporada y acciones conjuntas."),
                                ("Patrocinador de regata", "Apoyo a una competición concreta: desplazamiento, inscripción o transporte."),
                                ("Colaborador técnico / material y servicios", "Material, mantenimiento, preparación o servicios profesionales.")]):
        c.setFillColor(GREY); c.roundRect(40, y - 62, W - 80, 76, 8, 0, 1)
        text(c, t, 56, y - 10, 13, NAVY, "Helvetica-Bold"); text(c, d, 56, y - 30, 11, width=W - 120); y -= 95
    y = text(c, "Pasos", 40, y - 10, 15, RED, "Helvetica-Bold") - 6
    for i, s in enumerate(["Elegir objetivos.", "Concretar aportación y alcance.", "Acordar acciones, fechas y permisos por escrito.", "Compartir seguimiento."], 1):
        c.setFillColor(RED); c.circle(52, y + 4, 11, 0, 1); text(c, str(i), 48.5, y, 11, white, "Helvetica-Bold")
        y = text(c, s, 72, y, 12) - 12
    footer(c, 5); c.showPage()
    # 6 Patrocinadores y contacto
    header(c, "Nos apoyan")
    text(c, "Gracias a quienes ya navegan con nosotros", 40, H - 120, 16, NAVY, "Helvetica-Bold")
    logos(c, H - 220, 70)
    y = H - 290
    for name, _, u in SP:
        y = text(c, f"{name} — {u}", 40, y, 10.5); c.linkURL(u, (40, y + 10, W - 40, y + 24))
    c.setFillColor(NAVY); c.roundRect(40, 60, W - 80, 220, 12, 0, 1)
    text(c, "Hablemos", 64, 240, 22, white, "Helvetica-Bold")
    text(c, "Web: agesp7.es", 64, 205, 13, white); c.linkURL("https://agesp7.es/patrocinio/", (64, 200, 220, 218))
    text(c, "Instagram: @ag_esp7 (mensaje directo)", 64, 182, 13, white); c.linkURL("https://www.instagram.com/ag_esp7/", (64, 177, 330, 195))
    text(c, "Real Club Náutico de Arrecife · Lanzarote", 64, 159, 11, white)
    c.setFillColor(white); c.rect(W - 190, 90, 130, 130, 0, 1)
    qrcode(c, "https://agesp7.es/presentacion/", W - 180, 100, 110)
    footer(c, 6); c.showPage(); c.save(); print("OK", f.name)

if __name__ == "__main__":
    card("es"); card("en"); dossier()
