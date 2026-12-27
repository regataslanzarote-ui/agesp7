#!/usr/bin/env python3
"""Genera las páginas (ES + EN) de agesp7.es en dist/.
Reconstrucción de 12/2026 tras la pérdida del alojamiento original.
Los datos deportivos están en data/results.json (única fuente)."""
import json, html, os, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
V = "20261228a"
THEME_JS = (DIST / "theme.js").read_text(encoding="utf-8").strip()
RESULTS = json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))
e = html.escape

_cls = set()
for _r in RESULTS:
    c = _r["class"].lower()
    for k, v in [("optimist", "Optimist"), ("420", "420"), ("snipe", "Snipe"), ("470", "470"), ("match", "Match Race"), ("latina", "Vela latina"), ("crucer", "Cruceros"), ("f18", "F18")]:
        if k in c: _cls.add(v)
STATS = {"results": len(RESULTS), "classes": len(_cls),
         "worlds": sum(1 for r in RESULTS if r["who"] == "juntos" and "mundial" in r["title"]["es"].lower()),
         "since": min(r["year"] for r in RESULTS if r["year"])}

PAGES = ["", "equipo/", "trayectoria/", "regatas/", "palmares/", "actualidad/", "galeria/", "patrocinio/", "presentacion/"]
NAV = {
    "es": ["Inicio", "El equipo", "Trayectoria", "Regatas", "Palmarés", "Actualidad", "Galería", "Patrocinio", "Presentación"],
    "en": ["Home", "The team", "Track record", "Regattas", "Results", "News", "Gallery", "Sponsorship", "Presentation"],
}
IG = "https://www.instagram.com/ag_esp7/"
WA_NUM, WA_TXT = "34633337383", "+34 633 33 73 83"
def wa(lang):
    from urllib.parse import quote
    return f"https://wa.me/{WA_NUM}?text=" + quote("¡Hola, AG ESP7! Me gustaría hablar sobre patrocinio." if lang == "es" else "Hello AG ESP7! I would like to talk about sponsorship.")
FB_A = "https://www.facebook.com/andrea.stingagonzalez"
FB_G = "https://www.facebook.com/gabriel.gallego.391"
SPONSORS = [
    ("ASailor", "https://www.facebook.com/asailor.word", "/assets/asailor-logo.png", "key-white"),
    ("Cabildo de Lanzarote", "https://www.cabildodelanzarote.com/", "/assets/cabildo.jpg", "key-white"),
    ("Ayuntamiento de Teguise", "https://teguise.es/", "/assets/teguise-logo.png", ""),
    ("CACT Lanzarote", "https://cactlanzarote.com/", "/assets/cact-logo.svg", ""),
    ("Real Club Náutico de Arrecife", "https://rcna.es/", "/assets/rcna-logo.png", ""),
    ("Inox Naval Lanzarote", "https://www.instagram.com/inoxnavallanzarote/", "/assets/inoxnaval-logo.png", ""),
    ("M Sails Lanzarote", "https://www.instagram.com/msails_lanzarote/", "/assets/msails-logo.png", ""),
    ("Hobby Arte Lanzarote", "https://www.instagram.com/hobbyartelz/", "/assets/hobbyarte-logo.png", "key-white"),
    ("Club de Regatas 4Vientos", "https://www.cr4vientos.com/", "/assets/cr4vientos-logo.png", ""),
]
PDF_CARD = {"es": "/descargas/tarjeta-presentacion-ag-esp7.pdf", "en": "/descargas/presentation-card-ag-esp7-en.pdf"}
PDF_DOSSIER = "/descargas/dossier-patrocinio-ag-esp7.pdf?v=" + V

ICONS = {
    "sail": '<svg viewBox="0 0 40 40" aria-hidden="true"><path d="M20 3v26" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><path d="M21.5 5.5 33 26H21.5z" fill="currentColor"/><path d="M18.5 9 8.5 26h10z" fill="currentColor" opacity=".75"/><path d="M5 30h30l-3.5 4.5h-23z" fill="currentColor"/><path d="M3 37.5c3 0 3-1.6 6-1.6s3 1.6 6 1.6 3-1.6 6-1.6 3 1.6 6 1.6 3-1.6 6-1.6 3 1.6 4 1.6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" opacity=".7"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>',
    "down": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 5v14M6 13l6 6 6-6"/></svg>',
    "home": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 11l9-8 9 8v10h-6v-6H9v6H3z"/></svg>',
    "flag": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 22V3M5 4h12l-2 4 2 4H5"/></svg>',
    "trophy": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 01-10 0zM7 6H4a3 3 0 003 4M17 6h3a3 3 0 01-3 4"/></svg>',
    "hand": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M7 11l4-4 3 3 5-5M3 13l5 5 3-1 5 4 5-5-4-4"/></svg>',
    "moon": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 13A9 9 0 1111 3a7 7 0 0010 10z"/></svg>',
    "menu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg>',
}

FLAGS = {
    "en": '<svg class="flag" viewBox="0 0 60 30" aria-hidden="true"><clipPath id="fuk"><path d="M0 0v30h60V0z"/></clipPath><clipPath id="fuk2"><path d="M30 15h30v15zv15H0zH0V0zV0h30z"/></clipPath><g clip-path="url(#fuk)"><path d="M0 0v30h60V0z" fill="#012169"/><path d="M0 0l60 30m0-30L0 30" stroke="#fff" stroke-width="6"/><path d="M0 0l60 30m0-30L0 30" clip-path="url(#fuk2)" stroke="#C8102E" stroke-width="4"/><path d="M30 0v30M0 15h60" stroke="#fff" stroke-width="10"/><path d="M30 0v30M0 15h60" stroke="#C8102E" stroke-width="6"/></g></svg>',
    "es": '<svg class="flag" viewBox="0 0 750 500" aria-hidden="true"><path fill="#AA151B" d="M0 0h750v500H0z"/><path fill="#F1BF00" d="M0 125h750v250H0z"/></svg>',
}

def L(lang, es, en):
    return es if lang == "es" else en

def url(lang, page):
    return ("/en/" if lang == "en" else "/") + page

def _logo_w(img, h):
    p = DIST / img.lstrip("/")
    try:
        if p.suffix == ".svg":
            vb = re.search(r'viewBox="[\d.\-]+ [\d.\-]+ ([\d.]+) ([\d.]+)"', p.read_text(encoding="utf-8"))
            return round(float(vb.group(1)) / float(vb.group(2)) * h)
        from PIL import Image
        with Image.open(p) as im:
            return round(im.width / im.height * h)
    except Exception:
        return h

def logo_html(name, img, key, h=64):
    if not img:
        return f'<span class="logo-fallback" aria-hidden="true">{e(name)}</span>'
    return f'<img class="logo {key}" src="{img}" alt="" width="{_logo_w(img, h)}" height="{h}" loading="lazy">'

SVG_FILTERS = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>'
    '<filter id="logo-white-key" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 -1.2 -1.2 -1.2 0 3.4"/></filter>'
    '<filter id="logo-black-key" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 1.2 1.2 1.2 0 -0.2"/></filter>'
    '</defs></svg>')

def schema(lang):
    """Datos estructurados (schema.org): quiénes son, deporte, club y redes."""
    import json as _j
    club = {"@type": "SportsOrganization", "name": "Real Club Náutico de Arrecife", "url": "https://rcna.es/"}
    def who(i, name, role, fb):
        return {"@type": "Person", "@id": f"https://agesp7.es/#{i}", "name": name, "jobTitle": role,
                "url": "https://agesp7.es" + url(lang, "equipo/"), "memberOf": club, "sameAs": [fb]}
    team = {"@type": "SportsTeam", "@id": "https://agesp7.es/#team", "name": "AG ESP7", "sport": L(lang, "Vela (470 Mixto)", "Sailing (Mixed 470)"),
            "url": "https://agesp7.es/", "logo": "https://agesp7.es/prensa/ag-esp7-logo.svg", "image": f"https://agesp7.es/assets/og-{lang}.jpg",
            "description": L(lang, "Tripulación de 470 Mixto de Lanzarote, subcampeona de España sub-24 en 2026.", "Mixed 470 crew from Lanzarote, Spanish U24 runners-up in 2026."),
            "location": {"@type": "Place", "name": "Lanzarote, Islas Canarias"}, "memberOf": club, "sameAs": [IG],
            "athlete": [who("andrea", "Andrea Stinga", L(lang, "Regatista, patrona de 470", "Sailor, 470 helm"), FB_A),
                        who("gabriel", "Gabriel Gallego", L(lang, "Regatista, tripulante de 470", "Sailor, 470 crew"), FB_G)]}
    site = {"@type": "WebSite", "name": "AG ESP7", "url": "https://agesp7.es/", "inLanguage": ["es", "en"], "about": {"@id": "https://agesp7.es/#team"}}
    data = {"@context": "https://schema.org", "@graph": [team, site]}
    return '<script type="application/ld+json">' + _j.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>"

def page(lang, slug, title, desc, body, home=False, nav_slug=None):
    cur = nav_slug if nav_slug is not None else slug
    other = "en" if lang == "es" else "es"
    nav = "".join(
        f'<a href="{url(lang, p)}"{" aria-current=\"page\"" if p == cur else ""}>{e(n)}</a>'
        for p, n in zip(PAGES, NAV[lang]))
    bar_items = [("", "home", NAV[lang][0]), ("regatas/", "flag", NAV[lang][3]), ("palmares/", "trophy", NAV[lang][4]), ("patrocinio/", "hand", NAV[lang][7])]
    bar = "".join(f'<a href="{url(lang, p)}"{" aria-current=\"page\"" if p == cur else ""}>{ICONS[ic]}<span>{e(n)}</span></a>' for p, ic, n in bar_items)
    switch = (f'<a class="lang" href="{url(other, slug)}" hreflang="{other}" lang="{other}" '
              f'aria-label="{other.upper()} · {L(lang, "Read in English", "Leer en español")}">{FLAGS[other]}<span>{other.upper()}</span></a>')
    full_title = f"{title} · AG ESP7" if slug else L(lang, "Andrea Stinga y Gabriel Gallego · 470 Mixto, Lanzarote | AG ESP7", "Andrea Stinga & Gabriel Gallego · Mixed 470, Lanzarote | AG ESP7")
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#10284a">
<link rel="canonical" href="https://agesp7.es{url(lang, slug)}">
<link rel="alternate" hreflang="es" href="https://agesp7.es{url('es', slug)}">
<link rel="alternate" hreflang="en" href="https://agesp7.es{url('en', slug)}">
<link rel="alternate" hreflang="x-default" href="https://agesp7.es{url('es', slug)}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="AG ESP7">
<meta property="og:url" content="https://agesp7.es{url(lang, slug)}">
<meta property="og:image" content="https://agesp7.es/assets/og-{lang}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{L(lang, 'AG ESP7 · Una isla. Un equipo. Todo por navegar.', 'AG ESP7 · One island. One team. So much ahead.')}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://agesp7.es/assets/og-{lang}.jpg">
<meta property="og:locale" content="{L(lang, 'es_ES', 'en_GB')}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{schema(lang) if slug in ("", "equipo/") else ""}
<link rel="preload" href="/fonts/barlow-condensed-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/dm-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<script>{THEME_JS}</script>
<link rel="stylesheet" href="/style.min.css?v={V}">
</head>
<body class="{'home' if home else 'page'}">
{SVG_FILTERS}
<a class="skip" href="#main">{L(lang, 'Saltar al contenido', 'Skip to content')}</a>
<header class="site-header">
 <div class="topbar"><div class="wrap"><span>LANZAROTE · {L(lang, 'ISLAS CANARIAS', 'CANARY ISLANDS')}</span><a href="{IG}" rel="noopener">{L(lang, 'Sigue nuestra estela', 'Follow our wake')} <strong>@ag_esp7</strong> {ICONS['arrow']}</a></div></div>
 <div class="wrap mainbar">
  <a class="brand" href="{url(lang, '')}" aria-label="AG ESP7 · {L(lang, 'Inicio', 'Home')}"><span class="brand-mark">{ICONS['sail']}</span><span><strong>AG <em>ESP7</em></strong><small>470 SAILING TEAM · LANZAROTE</small></span></a>
  <nav class="nav" id="site-nav" aria-label="{L(lang, 'Principal', 'Main')}">{nav}</nav>
  <div class="tools">{switch}<button class="icon-btn theme-btn" id="theme-toggle" type="button">{ICONS['moon']}<span class="theme-label" data-dark="{L(lang, 'Modo oscuro', 'Dark mode')}" data-light="{L(lang, 'Modo claro', 'Light mode')}">{L(lang, 'Modo oscuro', 'Dark mode')}</span></button><button class="icon-btn menu-btn" id="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="{L(lang, 'Menú', 'Menu')}">{ICONS['menu']}</button></div>
 </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
 <div class="wrap">
  <div class="f-brand"><a class="brand" href="{url(lang, '')}"><span class="brand-mark">{ICONS['sail']}</span><span><strong>AG <em>ESP7</em></strong><small>470 SAILING TEAM · LANZAROTE</small></span></a><p>Andrea Stinga · Gabriel Gallego<br>{L(lang, 'Club de referencia', 'Home club')}: <a href="https://rcna.es/">Real Club Náutico de Arrecife</a></p><p class="coords">28° 57′ N · 13° 32′ W</p></div>
  <div><strong>{L(lang, 'Contacto y redes', 'Contact and social')}</strong><a href="https://wa.me/{WA_NUM}" rel="noopener">WhatsApp {WA_TXT}</a><a href="{IG}">Instagram @ag_esp7</a><a href="{FB_A}">Facebook Andrea</a><a href="{FB_G}">Facebook Gabriel</a></div>
  <div><strong>{L(lang, 'Explora', 'Explore')}</strong><a href="{url(lang, 'palmares/')}">{NAV[lang][4]}</a><a href="{url(lang, 'regatas/')}">{NAV[lang][3]}</a><a href="{url(lang, 'galeria/')}">{NAV[lang][6]}</a><a href="{url(lang, 'temporada-2026/')}">{L(lang, 'Temporada 2026', '2026 season')}</a><a href="{url(lang, 'calendario/')}">{L(lang, 'Calendario 2027', '2027 calendar')}</a></div>
  <div><strong>{L(lang, 'Colabora', 'Support us')}</strong><a href="{url(lang, 'patrocinio/')}">{L(lang, 'Propuestas de patrocinio', 'Sponsorship proposals')}</a><a href="{url(lang, 'presentacion/')}">{L(lang, 'Presentación y dossier', 'Presentation and dossier')}</a><a href="{url(lang, 'prensa/')}">{L(lang, 'Kit de prensa', 'Press kit')}</a></div>
  <p class="copy">© 2026 AG ESP7. {L(lang, 'Fotografías y logotipos pertenecen a sus autores y titulares; créditos indicados en cada imagen.', 'Photos and logos belong to their authors and owners; credits shown with each image.')}</p>
 </div>
</footer>
<nav class="mobile-bar" aria-label="{L(lang, 'Accesos rápidos', 'Quick links')}">{bar}</nav>
<script src="/app.js?v={V}" defer></script>
</body>
</html>
"""

def page_hero(lang, eyebrow, h1, p, img="/assets/sailing-action.jpg"):
    return f'<section class="page-hero"><img class="ph-bg" src="{img}" alt="" fetchpriority="high" decoding="async"><div class="wrap"><span class="eyebrow">{e(eyebrow)}</span><h1>{e(h1)}</h1><p>{p}</p></div></section>'

def sponsor_strip(lang, cards=False):
    items = []
    for name, href, img, key in SPONSORS:
        if cards:
            items.append(f'<div class="card">{logo_html(name, img, key)}<strong>{e(name)}</strong><a href="{href}" rel="noopener">{L(lang, "Visitar", "Visit")} ↗</a></div>')
        else:
            items.append(f'<a href="{href}" rel="noopener" title="{e(name)}">{logo_html(name, img, key)}<span>{e(name)}</span></a>')
    return f'<div class="{"sponsor-cards" if cards else "sponsor-strip"}">{"".join(items)}</div>'

# ---------------- Palmarés ----------------
MEDAL = {1: "gold", 2: "silver", 3: "bronze"}

def result_card(lang, r):
    pos = r["place"]
    cls = MEDAL.get(pos, "other")
    tags = [r["class"], str(r["year"]) if r["year"] else L(lang, "Sin año documentado", "Year not documented")]
    tag_html = "".join(f'<span class="tag{" undated" if (t == tags[1] and not r["year"]) else ""}">{e(t)}</span>' for t in tags)
    cat = r["category"][lang]
    note = f'<p class="small muted">{e(r["note"][lang])}</p>' if r.get("note") else ""
    src = f'<a href="{e(r["source_url"])}" rel="noopener">{e(r["source_name"])}</a>'
    return (f'<article class="card result" data-who="{r["who"]}"><div class="place {cls}" aria-label="{L(lang, "Puesto", "Place")} {pos}">{pos}.º</div>'
            f'<div><h3>{e(r["title"][lang])}</h3><div class="tags">{tag_html}</div><p class="small"><strong>{e(cat)}</strong></p>{note}'
            f'<p class="src">{L(lang, "Fuente", "Source")}: {src}</p>' + (f'<p class="small"><a class="ficha" href="{ev_url(lang, EV_BY_RESULT[r["id"]])}">{L(lang, "Ver ficha de la regata", "See regatta details")} →</a></p>' if r["id"] in EV_BY_RESULT else "") + '</div></article>')

def sorted_results():
    dated = sorted([r for r in RESULTS if r["year"]], key=lambda r: (-r["year"], r.get("order", 0)))
    undated = [r for r in RESULTS if not r["year"]]
    return dated + undated

# ---------------- Galería ----------------
GALLERY = [
    ("470", "/assets/sailing.jpg", {"es": "Andrea Stinga y Gabriel Gallego navegando en 470 Mixto", "en": "Andrea Stinga and Gabriel Gallego sailing a Mixed 470"}, {"es": "Campeonato de España 470 Mixto 2026, Vilagarcía de Arousa", "en": "Spanish Mixed 470 Championship 2026, Vilagarcía de Arousa"}, "Clara Giraldo / RCNA"),
    ("470", "/assets/sailing-action.jpg", {"es": "La tripulación AG ESP7 en plena navegación en 470", "en": "The AG ESP7 crew sailing the 470"}, {"es": "Campeonato de España 470 Mixto 2026", "en": "Spanish Mixed 470 Championship 2026"}, "Clara Giraldo / RCNA"),
    ("470", "/assets/team.jpg", {"es": "El 470 de AG ESP7 en la ría de Arousa", "en": "The AG ESP7 470 in the Arousa estuary"}, {"es": "Campeonato de España 470 Mixto 2026", "en": "Spanish Mixed 470 Championship 2026"}, "Clara Giraldo / RCNA"),
    ("470", "/assets/podium.jpg", {"es": "Podio sub-24 del Campeonato de España de 470 Mixto", "en": "U24 podium at the Spanish Mixed 470 Championship"}, {"es": "Subcampeones de España sub-24, 2026", "en": "Spanish U24 runners-up, 2026"}, "Clara Giraldo / RCNA"),
    ("470", "/assets/470-de-espaldas-2026.jpg", {"es": "Andrea al timón y Gabriel colgado del trapecio, vistos desde atrás, con otro 470 al fondo", "en": "Andrea at the helm and Gabriel out on the trapeze, seen from behind, with another 470 in the background"}, {"es": "Regata de 470 Mixto, 2026", "en": "Mixed 470 racing, 2026"}, "Clara Giraldo"),
    ("470", "/assets/medalla-espana-470-2026.jpg", {"es": "Andrea Stinga y Gabriel Gallego con sus medallas junto al mar", "en": "Andrea Stinga and Gabriel Gallego wearing their medals by the sea"}, {"es": "Medallas del Campeonato de España 470 Mixto 2026, Vilagarcía de Arousa", "en": "Medals from the Spanish Mixed 470 Championship 2026, Vilagarcía de Arousa"}, "Instagram @ag_esp7"),
    ("470", "/assets/470-trapecio-2026.jpg", {"es": "Gabriel y Andrea colgados por la borda del 470, con salpicaduras en el casco", "en": "Gabriel and Andrea leaning out over the side of the 470, with spray along the hull"}, {"es": "Navegando en 470 Mixto, 2026", "en": "Sailing the Mixed 470, 2026"}, "Clara Giraldo"),
    ("420", "/assets/equipo-420-mixto-2022.jpg", {"es": "Tripulaciones campeonas de Canarias de 420 en 2022", "en": "Canary Islands 420 champion crews, 2022"}, {"es": "Campeonato de Canarias de 420, 2022", "en": "Canary Islands 420 Championship, 2022"}, "Crónicas de Lanzarote"),
    ("420", "/assets/420-regata.jpg", {"es": "Un 420 navegando con viento y ola", "en": "A 420 sailing in wind and waves"}, {"es": "Regata de 420", "en": "420 regatta"}, "Archivo AG ESP7"),
    ("420", "/assets/420-spinnaker.jpg", {"es": "Un 420 con spinnaker rojo planeando con viento fuerte", "en": "A 420 planing under red spinnaker in strong wind"}, {"es": "Regata de 420 con spinnaker", "en": "420 race under spinnaker"}, "Archivo AG ESP7"),
    ("420", "/assets/420-preparando-barco.jpg", {"es": "Preparando el 420 en tierra antes de salir al agua", "en": "Rigging the 420 ashore before going afloat"}, {"es": "420 · Preparando el barco en tierra", "en": "420 · Rigging the boat ashore"}, "Archivo AG ESP7"),
    ("snipe", "/assets/snipe-mundial-2024-miami.jpg", {"es": "Snipe del equipo de Lanzarote en el Mundial juvenil de 2024", "en": "Lanzarote Snipe at the 2024 Junior Worlds"}, {"es": "Mundial juvenil de Snipe 2024, Miami (Florida)", "en": "Snipe Junior World Championship 2024, Miami (Florida)"}, "Lexi Pline Photography"),
    ("snipe", "/assets/snipe-mundial-2024-miami-2.jpg", {"es": "Snipe 21 del RCNA navegando con ola en el Mundial juvenil de 2024", "en": "RCNA Snipe 21 sailing in waves at the 2024 Junior Worlds"}, {"es": "Mundial juvenil de Snipe 2024, Miami (Florida)", "en": "Snipe Junior World Championship 2024, Miami (Florida)"}, "Lexi Pline Photography"),
    ("snipe", "/assets/snipe-preparacion-2024.jpg", {"es": "Preparativos del Mundial juvenil de Snipe 2024", "en": "Preparing for the 2024 Snipe Junior Worlds"}, {"es": "Preparación del Mundial juvenil de Snipe (Miami, 2024)", "en": "Preparing for the Snipe Junior Worlds (Miami, 2024)"}, "RCNA"),
    ("optimist", "/assets/optimist-2581-1.jpg", {"es": "Optimist ESP 2581 en plena regata", "en": "Optimist ESP 2581 racing"}, {"es": "Optimist · ESP 2581, etapa de Andrea en Optimist", "en": "Optimist · ESP 2581, Andrea's Optimist years"}, "Archivo AG ESP7"),
    ("optimist", "/assets/optimist-2581-2.jpg", {"es": "Optimist ESP 2581 navegando con ola", "en": "Optimist ESP 2581 sailing in waves"}, {"es": "Optimist · ESP 2581", "en": "Optimist · ESP 2581"}, "Archivo AG ESP7"),
    ("optimist", "/assets/optimist-clasificatorio-fcv-2019.jpg", {"es": "Optimist en el 3.º clasificatorio de la FCV de 2019", "en": "Optimist at the 2019 FCV 3rd qualifier"}, {"es": "Optimist · 3.º Clasificatorio FCV, 2019", "en": "Optimist · 3rd FCV Qualifier, 2019"}, "FCV"),
    ("optimist", "/assets/optimist-2581-3.jpg", {"es": "Optimist navegando con mar movida", "en": "Optimist sailing in rough sea"}, {"es": "Optimist · Navegación con mar movida", "en": "Optimist · Sailing in rough sea"}, "Archivo AG ESP7"),
    ("optimist", "/assets/optimist-2581-4.jpg", {"es": "Optimist en regata", "en": "Optimist racing"}, {"es": "Optimist", "en": "Optimist"}, "Archivo AG ESP7"),
    ("optimist", "/assets/optimist-2581-5.jpg", {"es": "Optimist navegando de ceñida", "en": "Optimist sailing upwind"}, {"es": "Optimist", "en": "Optimist"}, "Archivo AG ESP7"),
    ("optimist", "/assets/andrea-optimist-podium.jpg", {"es": "Andrea Stinga en el podio de Optimist", "en": "Andrea Stinga on the Optimist podium"}, {"es": "Campeonato insular de Fuerteventura de Optimist, 2018", "en": "Fuerteventura Island Optimist Championship, 2018"}, "La Voz de Lanzarote"),
    ("optimist", "/assets/andrea-optimist.jpg", {"es": "Andrea Stinga y el Náutico de Arrecife, vencedores del X Trofeo ACCN", "en": "Andrea Stinga and Náutico de Arrecife, winners of the 10th ACCN Trophy"}, {"es": "X Trofeo Asociación Canaria de Clubes Náuticos, Optimist, 2017", "en": "10th Canarian Yacht Clubs Association Trophy, Optimist, 2017"}, "La Voz de Lanzarote"),
    ("otras", "/assets/cruceros-antigua-craiova-1.jpg", {"es": "Antigua Craiova, Grand Soleil 40 del RCNA, navegando de ceñida", "en": "Antigua Craiova, RCNA's Grand Soleil 40, sailing upwind"}, {"es": "Cruceros · Antigua Craiova (RCNA), Las Palmas de Gran Canaria", "en": "Keelboats · Antigua Craiova (RCNA), Las Palmas de Gran Canaria"}, "Archivo AG ESP7"),
    ("otras", "/assets/cruceros-antigua-craiova-2.jpg", {"es": "Antigua Craiova con el spinnaker amarillo frente a Las Palmas", "en": "Antigua Craiova under yellow spinnaker off Las Palmas"}, {"es": "Cruceros · Antigua Craiova (RCNA), Las Palmas de Gran Canaria", "en": "Keelboats · Antigua Craiova (RCNA), Las Palmas de Gran Canaria"}, "Archivo AG ESP7"),
    ("otras", "/assets/cruceros-antigua-craiova-3.jpg", {"es": "Maniobra de arriado de spinnaker a bordo de Antigua Craiova", "en": "Spinnaker drop on board Antigua Craiova"}, {"es": "Cruceros · Antigua Craiova (RCNA), Las Palmas de Gran Canaria", "en": "Keelboats · Antigua Craiova (RCNA), Las Palmas de Gran Canaria"}, "Archivo AG ESP7"),
    ("otras", "/assets/cruceros-antigua-craiova-premios.jpg", {"es": "Tripulación de Antigua Craiova en la entrega de premios", "en": "Antigua Craiova crew at the prize-giving"}, {"es": "Cruceros · Entrega de premios con la tripulación de Antigua Craiova, Las Palmas de Gran Canaria", "en": "Keelboats · Prize-giving with the Antigua Craiova crew, Las Palmas de Gran Canaria"}, "Archivo AG ESP7"),
    ("otras", "/assets/gabriel-matchrace-2025.jpg", {"es": "Tripulación de Gabriel Gallego en el Campeonato de España de Match Race 2025", "en": "Gabriel Gallego's crew at the 2025 Spanish Match Race Championship"}, {"es": "Match Race · Campeonato de España 2025, Calpe (Gabriel con su tripulación)", "en": "Match Race · Spanish Championship 2025, Calpe (Gabriel with his crew)"}, "RCN Calpe / Cadena SER"),
    ("otras", "/assets/matchrace-calpe-2025-2.jpg", {"es": "Tripulación de Match Race en plena maniobra en Calpe", "en": "Match Race crew mid-manoeuvre in Calpe"}, {"es": "Match Race · Campeonato de España 2025, Calpe", "en": "Match Race · Spanish Championship 2025, Calpe"}, "Archivo AG ESP7"),
    ("otras", "/assets/matchrace-calpe-2025-3.jpg", {"es": "Proa de un barco de Match Race del RCN Calpe", "en": "Bow of an RCN Calpe Match Race boat"}, {"es": "Match Race · Campeonato de España 2025, Calpe", "en": "Match Race · Spanish Championship 2025, Calpe"}, "Archivo AG ESP7"),
    ("otras", "/assets/vela-latina.webp", {"es": "El Romerito, campeón de Canarias de barquillos de vela latina", "en": "El Romerito, Canary Islands lateen-sail champion"}, {"es": "Vela latina, barquillos de 5 m · Campeonato de Canarias 2025 (Gabriel con la tripulación de David Martín)", "en": "Lateen sail, 5 m boats · Canary Islands Championship 2025 (Gabriel with David Martín's crew)"}, "RTVC"),
    ("otras", "/assets/vela-latina-romerito-celebracion.jpg", {"es": "La tripulación de El Romerito celebra a bordo", "en": "El Romerito's crew celebrating on board"}, {"es": "Vela latina · Celebración a bordo de El Romerito (Gabriel con la tripulación de David Martín)", "en": "Lateen sail · Celebration on board El Romerito (Gabriel with David Martín's crew)"}, "Archivo AG ESP7"),
    ("otras", "/assets/vela-latina-romerito-equipo.jpg", {"es": "Tripulación y equipo de El Romerito junto al barquillo", "en": "El Romerito's crew and team next to the boat"}, {"es": "Vela latina · El equipo de El Romerito junto al barco", "en": "Lateen sail · The El Romerito team with the boat"}, "Archivo AG ESP7"),
]


EVENTS = json.loads((ROOT / "data" / "events.json").read_text(encoding="utf-8"))
EV_BY_RESULT = {ev["result_id"]: ev for ev in EVENTS}


def ev_url(lang, ev):
    return url(lang, f"regatas/{ev['slug']}/")


def _num(v):
    return int("".join(ch for ch in v if ch.isdigit()) or 0)


def event_card(lang, ev):
    r = next(x for x in RESULTS if x["id"] == ev["result_id"])
    bg = f"background-image:url('{ev['hero']}')" if ev["hero"] else ""
    return (f'<a class="ev-card{" has-photo" if ev["hero"] else ""}" href="{ev_url(lang, ev)}"><span class="ev-bg" style="{bg}"></span>'
            f'<span class="ev-body"><span class="eyebrow">{e(ev["dates"][lang])}</span><strong>{e(ev["name"][lang])}</strong>'
            f'<span class="ev-res"><b>{r["place"]}º</b> {e(ev["headline"][lang])}</span><span class="more">{L(lang, "Ver ficha", "See details")} →</span></span></a>')


LIGHTBOX = ('<div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="{lbl}" aria-hidden="true">'
            '<span class="lb-count"></span><button class="lb-btn lb-close" type="button" aria-label="{close}">×</button>'
            '<button class="lb-btn lb-prev" type="button" aria-label="{prev}">‹</button><img src="" alt="">'
            '<button class="lb-btn lb-next" type="button" aria-label="{next}">›</button><div class="cap"></div></div>')


def event_page(lang, ev):
    r = next(x for x in RESULTS if x["id"] == ev["result_id"])
    vals = [(lbl, v, v.startswith("(")) for lbl, v in ev["races"]]
    counted = [_num(v) for _, v, d in vals if not d]
    best = min(counted)
    fleet = ev["fleet"]
    bars = "".join(
        f'<li class="{"disc" if d else ""}{" best" if (not d and _num(v) == best) else ""}"><span class="bar" style="--h:{max(6, round((fleet - _num(v) + 1) / fleet * 100))}%"><em>{e(v)}</em></span><small>{e(lbl)}</small></li>'
        for lbl, v, d in vals)
    if ev["hero"]:
        hero_html = page_hero(lang, ev["short"][lang], ev["name"][lang], f'{e(ev["dates"][lang])} · {e(ev["venue"][lang])}', ev["hero"])
    else:
        hero_html = (f'<section class="page-hero ev-hero-plain"><div class="wrap"><span class="eyebrow">{e(ev["short"][lang])}</span>'
                     f'<h1>{e(ev["name"][lang])}</h1><p>{e(ev["dates"][lang])} · {e(ev["venue"][lang])}</p></div></section>')
    photos = ""
    if ev["photos"]:
        gal = {g[1]: g for g in GALLERY}
        figs = "".join(
            f'<figure data-cat="x"><button type="button" aria-label="{L(lang, "Ampliar", "Enlarge")}: {e(gal[p][2][lang])}"><img src="{p}" data-full="{p}" alt="{e(gal[p][2][lang])}" loading="lazy"></button>'
            f'<figcaption>{e(gal[p][3][lang])}<small>{L(lang, "Foto", "Photo")}: {e(gal[p][4])}</small></figcaption></figure>'
            for p in ev["photos"] if p in gal)
        photos = (f'<section class="block"><div class="wrap"><div class="section-head"><div><span class="eyebrow">{NAV[lang][6]}</span>'
                  f'<h2>{L(lang, "Fotos de la regata", "Regatta photos")}</h2></div></div><div class="gallery">{figs}</div></div></section>'
                  + LIGHTBOX.format(lbl=L(lang, "Visor de imágenes", "Image viewer"), close=L(lang, "Cerrar", "Close"),
                                    prev=L(lang, "Anterior", "Previous"), next=L(lang, "Siguiente", "Next")))
    others = "".join(event_card(lang, o) for o in EVENTS if o["slug"] != ev["slug"])

    def src_name(n):
        if lang == "es":
            return n
        return n.replace("Clasificación oficial", "Official results").replace("Lista de inscritos", "Entry list")
    srcs = "".join(f'<li><a href="{e(u)}" rel="noopener">{e(src_name(n))}</a></li>' for n, u in ev["sources"])
    cls = r["class"] if lang == "es" else r["class"].replace("Mixto", "Mixed")
    story = "".join(f"<p>{e(x)}</p>" for x in ev["summary"][lang])
    body = hero_html + f"""
<section class="block"><div class="wrap ev-top">
 <div class="ev-result">
  <span class="rc-top">{e(ev["short"][lang])} · {e(ev["category"][lang])}</span>
  <span class="ev-big">{r["place"]}<sup>º</sup></span>
  <strong>{e(ev["headline"][lang])}</strong>
  <span>{L(lang, "de", "of")} {fleet} {e(ev["fleet_label"][lang])}</span>
 </div>
 <dl class="ev-facts">
  <div><dt>{L(lang, "Vela", "Sail no.")}</dt><dd>{e(ev["sail"])}</dd></div>
  <div><dt>{L(lang, "Clase", "Class")}</dt><dd>{e(cls)}</dd></div>
  <div><dt>{L(lang, "Mangas", "Races")}</dt><dd>{len(vals)}</dd></div>
  <div><dt>{L(lang, "Mejor manga", "Best race")}</dt><dd>{best}º</dd></div>
  <div><dt>{L(lang, "Puntos netos", "Net points")}</dt><dd>{ev["net"]}</dd></div>
  <div><dt>{L(lang, "Puntos totales", "Total points")}</dt><dd>{ev["total"]}</dd></div>
 </dl>
</div></section>
<section class="block alt"><div class="wrap">
 <div class="section-head"><div><span class="eyebrow">{L(lang, "Manga a manga", "Race by race")}</span><h2>{L(lang, "Así fue la regata", "How the regatta went")}</h2></div><p class="muted small">{L(lang, "Puesto en cada manga: cuanto más alta la barra, mejor. Entre paréntesis, la manga descartada.", "Place in each race: the taller the bar, the better. In brackets, the discarded race.")}</p></div>
 <ol class="race-bars" aria-label="{L(lang, 'Puestos por manga', 'Places by race')}">{bars}</ol>
</div></section>
<section class="block"><div class="wrap ev-story">
 <div><span class="eyebrow">{L(lang, "Crónica", "Report")}</span><h2>{L(lang, "La regata", "The regatta")}</h2>{story}
 <div class="btn-row"><a class="btn" href="{e(ev["results_url"])}" rel="noopener">{L(lang, "Clasificación oficial", "Official results")} ↗</a><a class="btn navy" href="{url(lang, 'trayectoria/')}#mapa">{L(lang, "Ver en el mapa", "See on the map")}</a></div></div>
 <aside class="card"><h3>{L(lang, "Fuentes", "Sources")}</h3><ul class="src-list">{srcs}</ul></aside>
</div></section>
{photos}
<section class="block alt"><div class="wrap"><div class="section-head"><div><span class="eyebrow">{L(lang, "Más regatas", "More regattas")}</span><h2>{L(lang, "Otras fichas", "Other regattas")}</h2></div><a class="btn navy" href="{url(lang, 'palmares/')}">{NAV[lang][4]}</a></div><div class="ev-grid">{others}</div></div></section>
"""
    desc = f'{ev["name"][lang]}: {ev["headline"][lang]}. {ev["dates"][lang]}, {ev["venue"][lang]}.'
    return page(lang, f"regatas/{ev['slug']}/", ev["short"][lang], desc, body, nav_slug="regatas/")


def map_section(lang):
    import json as _json
    groups = {}
    for r in sorted_results():
        if "loc" not in r: continue
        k = (r["loc"]["lat"], r["loc"]["lon"])
        g = groups.setdefault(k, {"name": r["loc"][lang], "lat": k[0], "lon": k[1], "items": []})
        yr = str(r["year"]) if r["year"] else ""
        who = {"andrea": "Andrea", "gabriel": "Gabriel", "juntos": L(lang, "Juntos", "Together")}[r["who"]]
        g["items"].append({"t": f'{yr} · {r["class"]} · {r["title"][lang]}', "c": r["category"][lang], "w": who})
    data = list(groups.values())
    n_loc = sum(1 for r in RESULTS if "loc" in r)
    lis = "".join(f'<li><button type="button" class="map-place" data-i="{i}"><strong>{e(g["name"])}</strong><span>{len(g["items"])} {L(lang, "resultado" if len(g["items"]) == 1 else "resultados", "result" if len(g["items"]) == 1 else "results")}</span></button></li>' for i, g in enumerate(data))
    return f"""
<section class="block alt" id="mapa"><div class="wrap">
 <div class="section-head"><div><span class="eyebrow">{L(lang, 'Mapa de regatas', 'Regatta map')}</span><h2>{L(lang, 'Por dónde hemos navegado', 'Where we have raced')}</h2></div>
 <p class="muted small">{L(lang, f'{n_loc} de {len(RESULTS)} resultados tienen el lugar documentado en su fuente; el resto no se sitúa en el mapa.', f'{n_loc} of {len(RESULTS)} results have their venue documented in the source; the rest are not placed on the map.')}</p></div>
 <div class="map-wrap">
  <div id="regatta-map" class="regatta-map" role="region" aria-label="{L(lang, 'Mapa interactivo de regatas', 'Interactive regatta map')}" data-lang="{lang}"></div>
  <div class="map-side"><div class="map-zoom"><button type="button" class="filter" data-zoom="all" aria-pressed="true">{L(lang, 'Todo', 'All')}</button><button type="button" class="filter" data-zoom="canarias" aria-pressed="false">{L(lang, 'Canarias', 'Canaries')}</button><button type="button" class="filter" data-zoom="europa" aria-pressed="false">{L(lang, 'Europa', 'Europe')}</button></div>
  <ol class="map-list">{lis}</ol>
  <p class="small"><a href="{url(lang, 'palmares/')}">{L(lang, 'Ver el palmarés completo', 'See all results')} →</a></p></div>
 </div>
 <script type="application/json" id="regatta-data">{_json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}</script>
</div></section>
"""

# Fotos de noticias: fecha → (archivo, texto alternativo ES/EN, crédito ES/EN)
NEWS_IMG = {
    "17/12/2026": ("/assets/cabildo-deportes-2026.jpg",
        {"es": "Andrea Stinga, Juan Monzón y Gabriel Gallego sostienen un banderín del Servicio Insular de Deportes del Cabildo de Lanzarote", "en": "Andrea Stinga, Juan Monzón and Gabriel Gallego holding a pennant from the Lanzarote Cabildo's sports service"},
        {"es": "Foto facilitada por el equipo", "en": "Photo supplied by the team"}),
    "16/11/2026": ("/assets/teguise-gabriel-2026.jpg",
        {"es": "Alejandro Ramírez Doblado y Gabriel Gallego muestran la medalla del Campeonato de España", "en": "Alejandro Ramírez Doblado and Gabriel Gallego showing the Spanish Championship medal"},
        {"es": "Foto: Instagram @ag_esp7", "en": "Photo: Instagram @ag_esp7"}),
    "04/11/2026": ("/assets/medalla-espana-470-2026.jpg",
        {"es": "Andrea Stinga y Gabriel Gallego con sus medallas de subcampeones de España sub-24", "en": "Andrea Stinga and Gabriel Gallego wearing their Spanish U24 silver medals"},
        {"es": "Foto: Instagram @ag_esp7", "en": "Photo: Instagram @ag_esp7"}),
}
def news_photo(lang, d, credit=True):
    if d not in NEWS_IMG: return ""
    src, alt, cr = NEWS_IMG[d]
    cap = f'<figcaption>{e(cr[lang])}</figcaption>' if credit else ""
    from PIL import Image as _I
    with _I.open(DIST / src.lstrip("/")) as im: w, h = im.size
    return f'<figure class="news-photo"><img src="{src}" alt="{e(alt[lang])}" width="{w}" height="{h}" loading="lazy">{cap}</figure>'

def news_items(lang):
    return [
        ("17/12/2026", L(lang, "El Cabildo de Lanzarote respalda a Andrea y Gabriel", "The Cabildo of Lanzarote backs Andrea and Gabriel"),
         L(lang, "El consejero de Deportes del Cabildo, Juan Monzón, recibió a la tripulación en el Servicio Insular de Deportes, que les dedicó un banderín en agradecimiento a su compromiso con el deporte lanzaroteño. Gabriel ha agradecido públicamente al Servicio Insular su apoyo y patrocinio, y su apuesta por los deportistas de la isla.", "The Cabildo's councillor for Sports, Juan Monzón, welcomed the crew at the island's sports service, which presented them with a pennant in thanks for their commitment to sport in Lanzarote. Gabriel has publicly thanked the service for its support and sponsorship, and for its commitment to the island's athletes."),
         [("Facebook Gabriel Gallego", FB_G)]),
        ("29/11/2026", L(lang, "En Vilamoura, con la élite olímpica del 470 Mixto", "In Vilamoura, among the Mixed 470 Olympic elite"),
         L(lang, "Andrea y Gabriel (ESP 7) compitieron en la Ronda 1 del 9.º Portugal Grand Prix, del 26 al 29 de noviembre, en una flota de 42 tripulaciones de nivel olímpico. Inscritos como sub-22, terminaron 41.º de 42 en la general, con un 26.º como mejor manga.", "Andrea and Gabriel (ESP 7) raced Round 1 of the 9th Portugal Grand Prix, 26–29 November, in a fleet of 42 Olympic-level crews. Entered as a U22 crew, they finished 41st of 42 overall, with a 26th as their best race."),
         [("Vilamoura Sailing", "https://vilamourasailing.sailti.com/en/default/races/race-resultsall?text=9PGPR1-en"), ("Yachts & Yachting", "https://www.yachtsandyachting.com/news/301941/9th-Portugal-Grand-Prix-overall")]),
        ("16/11/2026", L(lang, "Teguise recibe a Gabriel Gallego tras el subcampeonato de España", "Teguise welcomes Gabriel Gallego after the Spanish U24 silver"),
         L(lang, "El concejal de Deportes de Teguise, Alejandro Ramírez Doblado, recibió a Gabriel Gallego, vecino del municipio. Gabriel le enseñó la medalla que ganó junto a su patrona, Andrea Stinga, como subcampeones de España sub-24 de 470 Mixto en Vilagarcía de Arousa. El equipo agradece su cercanía y su apoyo a los deportistas jóvenes del municipio.", "Teguise's councillor for Sports, Alejandro Ramírez Doblado, welcomed Gabriel Gallego, who lives in the municipality. Gabriel showed him the medal he won with his helm, Andrea Stinga, as Spanish U24 runners-up in the Mixed 470 in Vilagarcía de Arousa. The team is grateful for his warm welcome and his support for the municipality's young athletes."),
         [("Instagram @ag_esp7", "https://www.instagram.com/ag_esp7/p/DfzYZtJDiwt/")]),
        ("04/11/2026", L(lang, "Subcampeones de España sub-24 en 470 Mixto", "Spanish U24 runners-up in the Mixed 470"),
         L(lang, "Andrea y Gabriel terminan 4.º en la general y 2.º sub-24 del Campeonato de España de 470 Mixto en Vilagarcía de Arousa, tras nueve mangas y 31 puntos.", "Andrea and Gabriel finish 4th overall and 2nd U24 at the Spanish Mixed 470 Championship in Vilagarcía de Arousa, after nine races and 31 points."),
         [("RCNA", "https://rcna.es/category/nautica/clase-470/"), ("RFEV", "https://rfev.es/konitzer/torrado-y-ruiz/korecka-campeones-de-espana-de-49er-y-470/"), ("RFGVela", "https://www.rfgvela.es/2026/11/las-inmejorables-condiciones-de-mar-y-viento-en-vilagarcia-de-arousa-rubrican-un-brillante-campeonato-de-espana-de-470-y-49er/"), ("Cadena SER", "https://cadenaser.com/canarias/2026/11/04/andrea-stinga-y-gabriel-gallego-subcampeones-en-el-campeonato-de-espana-470-mixto-ser-lanzarote/"), ("Lanzarote Deportes", "https://lanzarotedeportes.com/andrea-stinga-y-gabriel-gallego-subcampeones-en-el-campeonato-de-espana-470-mixto2026/"), ("Radio Marca Lanzarote (05/11)", "https://www.radiomarcalanzarote.com/mas-deportes/nuevo-podio-nacional-para-la-vela-lanzarotena")]),
        ("17/10/2026", L(lang, "Gabriel, bronce en el Campeonato de España de Cruceros", "Gabriel takes bronze at the Spanish Keelboat Championship"),
         L(lang, "Con Antigua Craiova, del RCNA, en Calpe.", "With RCNA's Antigua Craiova, in Calpe."),
         [("La Voz de Lanzarote", "https://www.lavozdelanzarote.com/deportes/lanzarote-logra-bronce-en-campeonato-espana-cruceros_246744_102.html")]),
        ("17/07/2026", L(lang, "Mundial Juvenil de 470 en Gdynia (Polonia)", "470 Junior Worlds in Gdynia (Poland)"),
         L(lang, "Andrea y Gabriel (ESP 7) compitieron del 11 al 17 de julio en el Mundial Juvenil de 470, con 55 equipos de 18 países. Terminaron 47.º, con 200 puntos netos, en una experiencia que ellos mismos resumieron como un gran aprendizaje dentro y fuera del agua.", "Andrea and Gabriel (ESP 7) raced the 470 Junior World Championship from 11 to 17 July, with 55 teams from 18 nations. They finished 47th on 200 net points, an experience they described as a great learning curve on and off the water."),
         [("470 Class", "https://2026juniorworlds.470.org/en/default/races/race-resultsall"), ("Sail-World", "https://www.sail-world.com/news/298108/470-Junior-Worlds-2026-at-Gdynia-overall"), ("Instagram @ag_esp7", "https://www.instagram.com/p/DbC471tOGob/")]),
        ("30/11/2025", L(lang, "El Romerito gana en La Graciosa", "El Romerito wins in La Graciosa"),
         L(lang, "Gabriel, en la tripulación de David Martín, gana el V Encuentro de Vela Latina - Trofeo Fundación Líneas Romero, con 20 embarcaciones de Lanzarote, Fuerteventura, Gran Canaria y La Graciosa.", "Gabriel, in David Martín's crew, wins the 5th Lateen Sail Meeting - Fundación Líneas Romero Trophy, with 20 boats from Lanzarote, Fuerteventura, Gran Canaria and La Graciosa."),
         [("Fuertevela", "https://www.fuertevela.com/noticia-espectacular-colofon-de-temporada-con-el-v-encuentro-de-vela-latina-trofeo-fundacion-lineas-romero")]),
        ("08/11/2025", L(lang, "El Romerito, campeón de Canarias de vela latina", "El Romerito, Canary Islands lateen-sail champion"),
         L(lang, "Gabriel, en la tripulación de David Martín, gana el XXXIV Campeonato de Canarias de barquillos de 5 metros en Arrecife.", "Gabriel, in David Martín's crew, wins the 34th Canary Islands Championship for 5-metre lateen boats in Arrecife."),
         [("RTVC", "https://rtvc.es/romerito-campeon-camponato-canarias-barquillos-vela-latina-8-noviembre-2025/")]),
        ("17/06/2025", L(lang, "Campeones de España de Match Race", "Spanish Match Race champions"),
         L(lang, "Gabriel y su tripulación, primera tripulación española y 3.ª de la general internacional en Calpe.", "Gabriel and his crew, first Spanish crew and 3rd in the international standings in Calpe."),
         [("Cadena SER", "https://cadenaser.com/canarias/2025/06/17/alberto-morales-miguel-morales-y-gabriel-gallego-campeones-de-espana-de-match-race-ser-lanzarote/")]),
        ("14/07/2024", L(lang, "Andrea, plata en la Regata de la Mujer", "Andrea takes silver at the Women's Regatta"),
         L(lang, "Andrea, como patrona del equipo del RCNA con Gabriela Gil y Marina Armas, termina segunda en la bahía de Las Palmas de Gran Canaria, en barcos F18.", "Andrea, helming the RCNA crew with Gabriela Gil and Marina Armas, finishes second in the bay of Las Palmas de Gran Canaria, sailing F18 boats."),
         [("RFCV", "https://www.rfcvela.com/noticias/263/1/patricia-reino-isa-hernandez-y-carlota-sanchez-campeonas-de-la-regata-de-la-mujer-2024")]),
        ("02/01/2024", L(lang, "Rumbo al Mundial juvenil de Snipe en Miami", "Heading to the Snipe Junior Worlds in Miami"),
         L(lang, "Andrea y Gabriel representan al RCNA en el Mundial juvenil de Snipe (Coconut Grove Sailing Club). Terminaron 24.º de 46 tripulaciones.", "Andrea and Gabriel represent RCNA at the Snipe Junior Worlds (Coconut Grove Sailing Club). They finished 24th of 46 crews."),
         [("RCNA", "https://rcna.es/junior-snipe-world-championship-2024/"), ("NETVela", "https://netvela.com.br/competicoes_sub_edicoes_results.php?ca=0517&idx=9015")]),
        ("29/07/2023", L(lang, "Primer mundial juntos: 420 en Alicante", "First Worlds together: 420 in Alicante"),
         L(lang, "Andrea y Gabriel debutan en un mundial en Alicante, en un campeonato con 277 tripulaciones de 22 países. En la categoría absoluta y mixta terminan 37.º de los 44 barcos mixtos y 113.º de 130 en total.", "Andrea and Gabriel sail their first World Championship in Alicante, at an event with 277 crews from 22 nations. In the open and mixed fleet they finish 37th of the 44 mixed boats and 113th of 130 overall."),
         [("420 Class", "https://2023worlds.420sailing.org/en/default/races/race-resultsall"), ("RCNA", "https://rcna.es/420-world-championship-alicante-25-07-2023/")]),
    ]

# ---------------- Calendario 2027 y kit de prensa ----------------
CAL = json.loads((ROOT / "data" / "calendar.json").read_text(encoding="utf-8"))
PRESS = json.loads((ROOT / "data" / "press.json").read_text(encoding="utf-8"))
EXTRA = ["calendario/", "prensa/", "temporada-2026/"]
ICS_URL = "/descargas/calendario-470-2027.ics"
MONTHS = {"es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
          "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]}
MON3 = {"es": ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"],
        "en": ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]}


def _d(s):
    y, m, d = (int(x) for x in s.split("-"))
    return y, m, d


def date_range(lang, a, b):
    ya, ma, da = _d(a)
    yb, mb, db = _d(b)
    if ma == mb:
        return L(lang, f"{da}–{db} de {MONTHS['es'][ma-1]}", f"{da}–{db} {MONTHS['en'][ma-1]}")
    return L(lang, f"{da} de {MONTHS['es'][ma-1]} – {db} de {MONTHS['es'][mb-1]}", f"{da} {MONTHS['en'][ma-1]} – {db} {MONTHS['en'][mb-1]}")


def cal_item(lang, ev):
    ya, ma, da = _d(ev["start"])
    yb, mb, db = _d(ev["end"])
    box = f'<span class="d">{da}–{db}</span><span class="m">{MON3[lang][ma-1]}{"–" + MON3[lang][mb-1] if ma != mb else ""}</span>'
    cls = "cal-item" + (" home" if ev.get("home") else "") + (" key" if ev.get("key") else "")
    badge = f'<span class="cal-flag">{L(lang, "En casa", "Home waters")}</span>' if ev.get("home") else ""
    note = ""
    if ev.get("note"):
        src = f' <a href="{e(ev["note_src"])}" rel="noopener">{L(lang, "Fuente", "Source")} ↗</a>' if ev.get("note_src") else ""
        note = f'<p class="small">{e(ev["note"][lang])}{src}</p>'
    return (f'<li class="{cls}" data-start="{ev["start"]}" data-end="{ev["end"]}">'
            f'<div class="cal-date" aria-hidden="true">{box}</div>'
            f'<div class="cal-body"><span class="eyebrow">{e(ev["kind"][lang])}</span>{badge}'
            f'<h3>{e(ev["name"][lang])}</h3>'
            f'<p class="cal-meta"><strong>{date_range(lang, ev["start"], ev["end"])} 2027</strong> · {e(ev["place"][lang])} <span class="cc">{ev["cc"]}</span></p>'
            f'{note}<div class="cal-foot"><a href="{e(ev["url"])}" rel="noopener">{L(lang, "Web oficial", "Official website")} ↗</a>'
            f'<span class="cal-status" data-txt-days="{L(lang, "Faltan {n} días", "{n} days to go")}" data-txt-now="{L(lang, "En curso", "Under way")}" data-txt-past="{L(lang, "Terminada", "Finished")}"></span>'
            f'<span class="cal-ag">AG ESP7: {L(lang, "por confirmar", "to be confirmed")}</span></div></div></li>')


def calendar_page(lang):
    evs = sorted(CAL["events"], key=lambda x: x["start"])
    groups, last = [], None
    for ev in evs:
        m = _d(ev["start"])[1]
        if m != last:
            groups.append((m, []))
            last = m
        groups[-1][1].append(ev)
    body = "".join(f'<h2 class="cal-month">{MONTHS[lang][m-1].capitalize()} 2027</h2><ol class="cal-list">{"".join(cal_item(lang, ev) for ev in items)}</ol>' for m, items in groups)
    y, mo, d = _d(CAL["checked"])
    pend = "".join(f"<li>{e(p[lang])}</li>" for p in CAL["pending"])
    return page(lang, "calendario/", L(lang, "Calendario 2027", "2027 calendar"),
        L(lang, "Calendario 2027 de regatas internacionales de 470 Mixto: Lanzarote, Vilamoura, Palma, Hyères, Kiel, Balaton y el Mundial de Gdynia.",
                "2027 calendar of international Mixed 470 regattas: Lanzarote, Vilamoura, Palma, Hyères, Kiel, Balaton and the Gdynia Worlds."),
        page_hero(lang, L(lang, "Temporada 2027", "2027 season"), L(lang, "Calendario 2027", "2027 calendar"),
                  L(lang, "Las grandes regatas de 470 Mixto publicadas para 2027. Marcaremos en cuáles compite AG ESP7 cuando cada participación esté confirmada.",
                          "The major Mixed 470 regattas published for 2027. We will mark the ones AG ESP7 races as each entry is confirmed."), "/assets/team.jpg") + f"""
<section class="block"><div class="wrap cal-wrap">
 <div class="cal-intro card"><p>{L(lang, 'Es el calendario de la clase, no una lista de inscripciones: por ahora <strong>ninguna participación de AG ESP7 está confirmada</strong>.', 'This is the class calendar, not an entry list: for now <strong>no AG ESP7 entry has been confirmed</strong>.')}</p>
  <div class="btn-row"><a class="btn" href="{ICS_URL}" download>{L(lang, 'Añadir a mi calendario (.ics)', 'Add to my calendar (.ics)')}</a><a class="btn navy" href="{url(lang, 'regatas/')}">{L(lang, 'Regatas de 2026', '2026 regattas')}</a></div></div>
 {body}
 <div class="card cal-pending"><h2>{L(lang, 'Pendiente de publicar', 'Not yet published')}</h2><ul>{pend}</ul></div>
 <p class="small muted">{L(lang, 'Fuentes: <a href="' + CAL['source']['url'] + '" rel="noopener">calendario de la clase 470</a> y la web oficial de cada regata, consultados el ' + f'{d}/{mo}/{y}' + '. Las fechas pueden cambiar: confirma siempre en la web oficial.', 'Sources: the <a href="' + CAL['source']['url'] + '" rel="noopener">470 Class calendar</a> and each regatta’s official website, checked on ' + f'{d}/{mo}/{y}' + '. Dates may change: always check the official website.')}</p>
</div></section>
""", nav_slug="regatas/")


def write_ics():
    import datetime
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//AG ESP7//Calendario 470 2027//ES", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
             "X-WR-CALNAME:Calendario 470 2027 · AG ESP7"]
    def esc(s):
        return s.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")
    for ev in CAL["events"]:
        end = datetime.date(*_d(ev["end"])) + datetime.timedelta(days=1)
        lines += ["BEGIN:VEVENT", f"UID:{ev['id']}@agesp7.es", f"DTSTAMP:{stamp}",
                  f"DTSTART;VALUE=DATE:{ev['start'].replace('-', '')}", f"DTEND;VALUE=DATE:{end.strftime('%Y%m%d')}",
                  f"SUMMARY:{esc(ev['name']['es'])} (470)", f"LOCATION:{esc(ev['place']['es'])}",
                  f"DESCRIPTION:{esc(ev['kind']['es'] + '. Participación de AG ESP7 por confirmar. ' + ev['url'])}",
                  f"URL:{ev['url']}", "TRANSP:TRANSPARENT", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    (DIST / "descargas").mkdir(exist_ok=True)
    def fold(l):
        b, out = l.encode("utf-8"), []
        while len(b) > 75:
            cut = 75 if not out else 74
            while (b[cut] & 0xC0) == 0x80:
                cut -= 1
            out.append(b[:cut].decode("utf-8")); b = b[cut:]
        out.append(b.decode("utf-8"))
        return "\r\n ".join(out)
    (DIST / ICS_URL.lstrip("/")).write_text("\r\n".join(fold(l) for l in lines) + "\r\n", encoding="utf-8")


def _kb(path):
    p = DIST / path.lstrip("/")
    return f"{p.stat().st_size / 1e6:.1f} MB" if p.is_file() and p.stat().st_size > 1e6 else (f"{round(p.stat().st_size / 1024)} KB" if p.is_file() else "")


def _px(path):
    try:
        from PIL import Image
        with Image.open(DIST / path.lstrip("/")) as im:
            return f"{im.width}×{im.height} px"
    except Exception:
        return ""


def press_page(lang):
    gal = {g[1]: g for g in GALLERY}
    r = {x["id"]: x for x in RESULTS}
    ce, jw, pgp = r["ce-470-2026"], r["junior-worlds-470-2026"], r["pgp-vilamoura-2026"]
    facts = [
        (L(lang, "Equipo", "Team"), "AG ESP7"),
        (L(lang, "Clase", "Class"), L(lang, "470 Mixto (clase olímpica)", "Mixed 470 (Olympic class)")),
        (L(lang, "Patrona", "Helm"), "Andrea Stinga"),
        (L(lang, "Tripulante", "Crew"), "Gabriel Gallego"),
        (L(lang, "Club", "Club"), L(lang, "Real Club Náutico de Arrecife · Lanzarote, Islas Canarias", "Real Club Náutico de Arrecife · Lanzarote, Canary Islands")),
        (L(lang, "Juntos desde", "Together since"), L(lang, "el 420 (resultados conjuntos documentados desde 2021)", "the 420 (joint results documented since 2021)")),
        (L(lang, "Mejor resultado en 470", "Best 470 result"), f'{e(ce["category"][lang])} · {e(ce["title"][lang])} 2026 <a href="{e(ce["source_url"])}" rel="noopener">{e(ce["source_name"])} ↗</a>'),
        (L(lang, "Internacional 2026", "International 2026"), f'{e(jw["title"][lang])} (Gdynia): {e(jw["category"][lang])} <a href="{e(jw["source_url"])}" rel="noopener">{e(jw["source_name"])} ↗</a><br>{e(pgp["title"][lang])}: {e(pgp["category"][lang])} <a href="{e(pgp["source_url"])}" rel="noopener">{e(pgp["source_name"])} ↗</a>'),
        (L(lang, "Redes", "Social"), f'<a href="{IG}" rel="noopener">Instagram @ag_esp7</a> · <a href="https://agesp7.es">agesp7.es</a>'),
    ]
    facts_html = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in facts)

    def bio_block(bid, title, text):
        paras = "".join(f"<p>{e(p)}</p>" for p in text.split("\n\n"))
        return (f'<article class="card bio"><div class="bio-head"><h3>{title}</h3>'
                f'<button class="btn navy btn-sm" type="button" data-copy="{bid}" data-done="{L(lang, "Copiado ✓", "Copied ✓")}">{L(lang, "Copiar texto", "Copy text")}</button></div>'
                f'<div id="{bid}">{paras}</div></article>')

    bios = (bio_block(f"bio-short-{lang}", L(lang, "Biografía corta", "Short bio") + f' <span class="muted small">({len(PRESS["bio_short"][lang].split())} {L(lang, "palabras", "words")})</span>', PRESS["bio_short"][lang]) +
            bio_block(f"bio-long-{lang}", L(lang, "Biografía larga", "Long bio") + f' <span class="muted small">({len(PRESS["bio_long"][lang].split())} {L(lang, "palabras", "words")})</span>', PRESS["bio_long"][lang]))
    crew = (bio_block(f"bio-andrea-{lang}", "Andrea Stinga", PRESS["andrea"][lang]) + bio_block(f"bio-gabriel-{lang}", "Gabriel Gallego", PRESS["gabriel"][lang]))

    def ph(src, own):
        g = gal.get(src)
        cap = g[3][lang] if g else ""
        alt = g[2][lang] if g else ""
        cr = g[4] if g else ""
        dl = (f'<a class="btn btn-sm" href="{src}" download>{L(lang, "Descargar", "Download")} · {_px(src)}</a>' if own
              else f'<span class="small muted">{L(lang, "Para publicarla, pide permiso a su autor.", "Ask the author for permission to publish it.")}</span>')
        return (f'<figure class="press-ph"><img src="{src}" alt="{e(alt)}" loading="lazy">'
                f'<figcaption><strong>{e(cap)}</strong><small>{L(lang, "Foto", "Photo")}: {e(cr)}</small>{dl}</figcaption></figure>')

    own = "".join(ph(s, True) for s in PRESS["team_photos"])
    third = "".join(ph(s, False) for s in PRESS["third_party_photos"])

    seen, media = set(), []
    for d, t, _s, src in news_items(lang):
        for n, u in src:
            if u in seen or "instagram" in u or n in ("470 Class", "Vilamoura Sailing", "NETVela"):
                continue
            seen.add(u)
            media.append(f'<li><span class="small muted">{d}</span> <a href="{e(u)}" rel="noopener"><strong>{e(n)}</strong> · {e(t)}</a></li>')

    zip_url = "/prensa/kit-prensa-ag-esp7.zip"
    return page(lang, "prensa/", L(lang, "Kit de prensa", "Press kit"),
        L(lang, "Kit de prensa de AG ESP7: datos verificados, biografías, logotipo y fotos de Andrea Stinga y Gabriel Gallego, 470 Mixto de Lanzarote.",
                "AG ESP7 press kit: verified facts, bios, logo and photos of Andrea Stinga and Gabriel Gallego, Mixed 470 crew from Lanzarote."),
        page_hero(lang, L(lang, "Para medios", "For media"), L(lang, "Kit de prensa", "Press kit"),
                  L(lang, "Todo lo que necesitas para hablar de AG ESP7: datos con fuente, textos listos para copiar, logotipo y fotos.",
                          "Everything you need to write about AG ESP7: sourced facts, ready-to-copy texts, logo and photos."), "/assets/sailing-action.jpg") + f"""
<section class="block"><div class="wrap">
 <div class="cta press-cta"><div><span class="eyebrow">{L(lang, 'Todo en un archivo', 'All in one file')}</span><h2>{L(lang, 'Descarga el kit completo', 'Download the full kit')}</h2><p>{L(lang, 'Logotipos, biografías en español e inglés, fotos del archivo del equipo y los PDF de presentación.', 'Logos, bios in Spanish and English, photos from the team archive and the presentation PDFs.')}</p></div>
 <div class="btn-row"><a class="btn" href="{zip_url}" download>{L(lang, 'Kit de prensa', 'Press kit')} (ZIP · {_kb(zip_url)})</a><a class="btn ghost" href="{PDF_DOSSIER}">Dossier (PDF)</a><a class="btn ghost" href="{PDF_CARD[lang]}?v={V}">{L(lang, 'Tarjeta (PDF)', 'Card (PDF)')}</a></div></div>
</div></section>
<section class="block alt" id="datos"><div class="wrap">
 <div class="section-head"><div><span class="eyebrow">{L(lang, 'Datos verificados', 'Verified facts')}</span><h2>{L(lang, 'AG ESP7 en breve', 'AG ESP7 at a glance')}</h2></div></div>
 <dl class="facts">{facts_html}</dl>
 <p class="small muted">{L(lang, 'Cada resultado enlaza a su clasificación o noticia. El historial completo está en el <a href="' + url(lang, 'palmares/') + '">palmarés</a>.', 'Each result links to its results sheet or report. The full record is in the <a href="' + url(lang, 'palmares/') + '">results</a> page.')}</p>
</div></section>
<section class="block" id="biografias"><div class="wrap">
 <div class="section-head"><div><span class="eyebrow">{L(lang, 'Textos listos para usar', 'Ready-to-use texts')}</span><h2>{L(lang, 'Biografías', 'Bios')}</h2></div><a class="btn navy" href="{url('en' if lang == 'es' else 'es', 'prensa/')}#biografias">{L(lang, 'Versión en inglés', 'Spanish version')}</a></div>
 <div class="grid-2 bios">{bios}</div>
 <h3 class="press-sub">{L(lang, 'La tripulación', 'The crew')}</h3>
 <div class="grid-2 bios">{crew}</div>
</div></section>
<section class="block alt" id="logotipo"><div class="wrap">
 <div class="section-head"><div><span class="eyebrow">{L(lang, 'Identidad', 'Identity')}</span><h2>{L(lang, 'Logotipo', 'Logo')}</h2></div></div>
 <div class="grid logos-press">
  <figure class="logo-tile light"><img src="/prensa/ag-esp7-logo.svg" alt="{L(lang, 'Logotipo de AG ESP7 en color', 'AG ESP7 logo in colour')}" loading="lazy"><figcaption>{L(lang, 'Para fondos claros', 'For light backgrounds')}<span><a href="/prensa/ag-esp7-logo.svg" download>SVG</a> · <a href="/prensa/ag-esp7-logo.png" download>PNG</a></span></figcaption></figure>
  <figure class="logo-tile dark"><img src="/prensa/ag-esp7-logo-blanco.svg" alt="{L(lang, 'Logotipo de AG ESP7 en blanco', 'AG ESP7 logo in white')}" loading="lazy"><figcaption>{L(lang, 'Para fondos oscuros', 'For dark backgrounds')}<span><a href="/prensa/ag-esp7-logo-blanco.svg" download>SVG</a> · <a href="/prensa/ag-esp7-logo-blanco.png" download>PNG</a></span></figcaption></figure>
  <figure class="logo-tile light sym"><img src="/prensa/ag-esp7-simbolo.svg" alt="{L(lang, 'Símbolo de AG ESP7', 'AG ESP7 symbol')}" loading="lazy"><figcaption>{L(lang, 'Símbolo (perfiles y avatares)', 'Symbol (profiles and avatars)')}<span><a href="/prensa/ag-esp7-simbolo.svg" download>SVG</a> · <a href="/prensa/ag-esp7-simbolo.png" download>PNG</a></span></figcaption></figure>
 </div>
 <p class="small muted">{L(lang, 'Colores: azul marino #10284A y rojo #D52D40. No deformes ni recolorees el logotipo.', 'Colours: navy #10284A and red #D52D40. Please do not distort or recolour the logo.')}</p>
</div></section>
<section class="block" id="fotos"><div class="wrap">
 <div class="section-head"><div><span class="eyebrow">{L(lang, 'Imágenes', 'Images')}</span><h2>{L(lang, 'Fotos del archivo del equipo', 'Photos from the team archive')}</h2></div></div>
 <p>{L(lang, 'Puedes publicarlas indicando <strong>«Foto: Archivo AG ESP7»</strong>. Son de calidad web (proceden de redes sociales): sirven para webs y redes, pero no para prensa impresa.', 'You may publish them with the credit <strong>“Photo: AG ESP7 archive”</strong>. They are web quality (taken from social media): fine for websites and social media, not for print.')}</p>
 <div class="press-grid">{own}</div>
 <h3 class="press-sub">{L(lang, 'Fotos de otros autores', 'Photos by other photographers')}</h3>
 <p>{L(lang, 'Estas fotos aparecen en la web, pero pertenecen a sus autores. Para publicarlas en un medio, contacta con el autor o el club indicado.', 'These photos appear on the website, but they belong to their authors. To publish them in the media, contact the photographer or club credited.')}</p>
 <div class="press-grid third">{third}</div>
</div></section>
<section class="block alt" id="medios"><div class="wrap grid-2 press-media">
 <div><span class="eyebrow">{L(lang, 'Cobertura', 'Coverage')}</span><h2>{L(lang, 'Han hablado de nosotros', 'In the media')}</h2><ul class="media-list">{''.join(media)}</ul></div>
 <div class="card"><h2>{L(lang, 'Contacto de prensa', 'Press contact')}</h2><p>{L(lang, 'Para entrevistas, fotos o datos, escríbenos por mensaje directo en Instagram.', 'For interviews, photos or facts, send us a direct message on Instagram.')}</p>
  <div class="btn-row"><a class="btn" href="https://ig.me/m/ag_esp7" rel="noopener">{L(lang, 'Escribir a @ag_esp7', 'Message @ag_esp7')} ↗</a></div>
  <p class="small muted">{L(lang, 'Próximas regatas en el', 'Upcoming regattas in the')} <a href="{url(lang, 'calendario/')}">{L(lang, 'calendario 2027', '2027 calendar')}</a>.</p></div>
</div></section>
""")

# ---------------- Resumen de la temporada 2026 ----------------
HOME_LL = (28.963, -13.548)  # Arrecife


def _km(a, b):
    import math
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return round(6371 * 2 * math.asin(math.sqrt(h)) / 10) * 10


def _fmt(n, lang):
    s = f"{n:,}"
    return s.replace(",", ".") if lang == "es" else s


def season_page(lang):
    import json as _json
    order = ["mundial-juvenil-470-2026", "campeonato-espana-470-2026", "portugal-grand-prix-vilamoura-2026"]
    evs = [next(ev for ev in EVENTS if ev["slug"] == s) for s in order]
    rs = {r["id"]: r for r in RESULTS}
    n_races = sum(len(ev["races"]) for ev in evs)
    thirds = sum(1 for ev in evs for _, v in ev["races"] if _num(v) == 3)
    countries = L(lang, "Polonia, España y Portugal", "Poland, Spain and Portugal")
    month = {"mundial-juvenil-470-2026": L(lang, "Julio", "July"), "campeonato-espana-470-2026": L(lang, "Octubre – noviembre", "October – November"), "portugal-grand-prix-vilamoura-2026": L(lang, "Noviembre", "November")}
    story = {
        "mundial-juvenil-470-2026": L(lang, "El gran campeonato internacional del verano: el Mundial Juvenil de 470, en aguas del Báltico, frente a 55 equipos de 18 países. Doce mangas entre fase de clasificación, final y Medal Series.",
                                          "The big international championship of the summer: the 470 Junior Worlds on the Baltic, against 55 teams from 18 nations. Twelve races across qualifying, final series and Medal Series."),
        "campeonato-espana-470-2026": L(lang, "Nueve mangas en la ría de Arousa con muy buenas condiciones. Cinco de ellas terminaron en tercera posición y el resultado final fue el mejor del año: subcampeones de España sub-24 y cuartos de la general absoluta, con el apoyo de CACT Lanzarote.",
                                            "Nine races in the Arousa estuary in great conditions. Five of them ended in third place, and the final result was the best of the year: Spanish U24 runners-up and fourth overall, supported by CACT Lanzarote."),
        "portugal-grand-prix-vilamoura-2026": L(lang, "Cierre de temporada en el Algarve, en la primera ronda del circuito de Vilamoura, con 42 barcos de nivel olímpico. Su mejor manga fue la sexta, en el puesto 26.",
                                                    "Season finale in the Algarve, at Round 1 of the Vilamoura series, among 42 Olympic-level boats. Their best race was the sixth, in 26th place."),
    }
    chapters, pins = [], [{"name": "Lanzarote", "lat": HOME_LL[0], "lon": HOME_LL[1], "home": True, "t": L(lang, "Casa · Real Club Náutico de Arrecife", "Home · Real Club Náutico de Arrecife")}]
    for i, ev in enumerate(evs, 1):
        r = rs[ev["result_id"]]
        loc = r["loc"]
        km = _km(HOME_LL, (loc["lat"], loc["lon"]))
        fleet = ev["fleet"]
        bars = "".join(f'<li class="{"disc" if v.startswith("(") else ""}"><span style="--h:{max(8, round((fleet - _num(v) + 1) / fleet * 100))}%"></span></li>' for _, v in ev["races"])
        best = min(_num(v) for _, v in ev["races"] if not v.startswith("("))
        pins.append({"name": loc[lang], "lat": loc["lat"], "lon": loc["lon"], "n": i, "t": f'{ev["name"][lang]} · {r["category"][lang]}'})
        chapters.append(f"""
<article class="chapter">
 <div class="ch-num" aria-hidden="true">{i:02d}</div>
 <div class="ch-body">
  <span class="eyebrow">{month[ev["slug"]]} · {e(loc[lang])}</span>
  <h3>{e(ev["name"][lang])}</h3>
  <p class="ch-res"><strong>{r["place"]}<sup>º</sup></strong> <span>{e(r["category"][lang])}</span></p>
  <p>{e(story[ev["slug"]])}</p>
  <ul class="ch-facts"><li><b>{len(ev["races"])}</b> {L(lang, "mangas", "races")}</li><li><b>{best}º</b> {L(lang, "mejor manga", "best race")}</li><li><b>{fleet}</b> {L(lang, "barcos", "boats")}</li><li><b>{_fmt(km, lang)} km</b> {L(lang, "desde Lanzarote, en línea recta", "from Lanzarote, as the crow flies")}</li></ul>
  <ol class="mini-bars" aria-label="{L(lang, 'Puesto en cada manga; más alta, mejor', 'Place in each race; taller is better')}">{bars}</ol>
  <a class="btn navy btn-sm" href="{ev_url(lang, ev)}">{L(lang, "Ver la ficha completa", "See the full report")} →</a>
 </div>
</article>""")
    cr = rs["cruceros-2026"]
    ce_photos = next(ev for ev in EVENTS if ev["slug"] == "campeonato-espana-470-2026")["photos"][:3]
    gal = {g[1]: g for g in GALLERY}
    strip = "".join(f'<figure><img src="{p}" alt="{e(gal[p][2][lang])}" loading="lazy"><figcaption>{L(lang, "Foto", "Photo")}: {e(gal[p][4])}</figcaption></figure>' for p in ce_photos if p in gal)
    share_txt = L(lang, "Así fue la temporada 2026 de AG ESP7, Andrea Stinga y Gabriel Gallego en 470 Mixto", "AG ESP7's 2026 season: Andrea Stinga and Gabriel Gallego in the Mixed 470")
    body = page_hero(lang, L(lang, "Temporada 2026", "2026 season"), L(lang, "Así fue nuestro 2026", "Our 2026 season"),
                     L(lang, "Tres regatas de 470 Mixto en tres países, del Báltico al Algarve, y un subcampeonato de España sub-24.", "Three Mixed 470 regattas in three countries, from the Baltic to the Algarve, and a Spanish U24 runners-up finish."), "/assets/sailing.jpg") + f"""
<section class="stats" aria-label="{L(lang, 'La temporada en cifras', 'The season in numbers')}"><div class="wrap">
 <div class="stat"><strong>{len(evs)}</strong><span>{L(lang, 'regatas de 470 Mixto juntos', 'Mixed 470 regattas together')}</span></div>
 <div class="stat"><strong>3</strong><span>{L(lang, 'países', 'countries')}: {countries}</span></div>
 <div class="stat"><strong>{n_races}</strong><span>{L(lang, 'mangas navegadas', 'races sailed')}</span></div>
 <div class="stat"><strong>{thirds}</strong><span>{L(lang, 'mangas terminadas en 3.ª posición', 'races finished in 3rd place')}</span></div>
</div></section>
<section class="block"><div class="wrap season">
 <div class="section-head"><div><span class="eyebrow">{L(lang, 'Capítulo a capítulo', 'Chapter by chapter')}</span><h2>{L(lang, 'La temporada', 'The season')}</h2></div><p class="muted small">{L(lang, 'Las barras muestran el puesto en cada manga: cuanto más alta, mejor. En gris, la manga descartada.', 'Bars show the place in each race: the taller, the better. In grey, the discarded race.')}</p></div>
 <div class="chapters">{''.join(chapters)}</div>
 <aside class="card side-note"><span class="eyebrow">{L(lang, 'Fuera del 470', 'Beyond the 470')}</span><h3>{L(lang, 'Gabriel, bronce en Cruceros', 'Gabriel, bronze in keelboats')}</h3><p>{e(cr["title"][lang])} · {e(cr["category"][lang])}. Calpe, 2026.</p><a href="{e(cr["source_url"])}" rel="noopener">{e(cr["source_name"])} ↗</a></aside>
</div></section>
<section class="block alt"><div class="wrap">
 <div class="section-head"><div><span class="eyebrow">{L(lang, 'El mapa del año', 'The year on a map')}</span><h2>{L(lang, 'Desde Lanzarote', 'From Lanzarote')}</h2></div></div>
 <div id="season-map" class="regatta-map season-map" role="region" aria-label="{L(lang, 'Mapa de la temporada 2026', '2026 season map')}"></div>
 <script type="application/json" id="season-data">{_json.dumps(pins, ensure_ascii=False).replace("</", "<\\/")}</script>
 <p class="small muted">{L(lang, 'Las líneas unen Lanzarote con cada sede; no representan los viajes reales.', 'Lines join Lanzarote with each venue; they do not show the actual journeys.')}</p>
</div></section>
<section class="block"><div class="wrap">
 <div class="section-head"><div><span class="eyebrow">Vilagarcía de Arousa</span><h2>{L(lang, 'En imágenes', 'In pictures')}</h2></div><a class="btn navy" href="{url(lang, 'galeria/')}">{NAV[lang][6]}</a></div>
 <div class="season-strip">{strip}</div>
</div></section>
<section class="block alt"><div class="wrap">
 <div class="section-head"><div><span class="eyebrow">{L(lang, 'Gracias', 'Thank you')}</span><h2>{L(lang, 'Quienes lo hicieron posible', 'Who made it possible')}</h2></div></div>
 {sponsor_strip(lang)}
</div></section>
<section class="block"><div class="wrap">
 <div class="cta"><div><span class="eyebrow">{L(lang, 'Rumbo a 2027', 'Heading for 2027')}</span><h2>{L(lang, 'La próxima temporada empieza en casa', 'Next season starts at home')}</h2><p>{L(lang, 'El calendario 2027 arranca en enero con la Lanzarote International Regatta. ¿Navegas con nosotros?', 'The 2027 calendar kicks off in January with the Lanzarote International Regatta. Will you sail with us?')}</p></div>
 <div class="btn-row"><a class="btn" href="{url(lang, 'calendario/')}">{L(lang, 'Calendario 2027', '2027 calendar')}</a><a class="btn ghost" href="{url(lang, 'patrocinio/')}">{NAV[lang][7]}</a><button class="btn ghost" type="button" id="share-btn" data-title="{e(share_txt)}" data-done="{L(lang, 'Enlace copiado ✓', 'Link copied ✓')}">{L(lang, 'Compartir', 'Share')}</button></div></div>
</div></section>
"""
    return page(lang, "temporada-2026/", L(lang, "Temporada 2026", "2026 season"),
                L(lang, "Resumen de la temporada 2026 de AG ESP7: Mundial Juvenil de Gdynia, subcampeones de España sub-24 en Vilagarcía y Portugal Grand Prix en Vilamoura.",
                        "AG ESP7's 2026 season: Gdynia Junior Worlds, Spanish U24 runners-up in Vilagarcía and the Portugal Grand Prix in Vilamoura."), body, nav_slug="regatas/")


def build(lang):
    out = {}
    # ---------- INICIO ----------
    r470 = next(r for r in RESULTS if r["id"] == "ce-470-2026")
    n3 = news_items(lang)[:3]
    NEWS_HOME = "".join(f'<a class="card news-card" href="{url(lang, "actualidad/")}">{news_photo(lang, d, False)}<span class="eyebrow">{d}</span><h3>{e(ti)}</h3><p>{e(su)}</p><span class="more">{L(lang, "Leer más", "Read more")} →</span></a>' for d, ti, su, _ in n3)
    picks = ["/assets/sailing-action.jpg", "/assets/snipe-mundial-2024-miami-2.jpg", "/assets/cruceros-antigua-craiova-2.jpg", "/assets/optimist-2581-2.jpg", "/assets/420-spinnaker.jpg"]
    gal = {g[1]: g for g in GALLERY}
    GAL_HOME = "".join(f'<a href="{url(lang, "galeria/")}"><img src="{p}" alt="{e(gal[p][2][lang])}" loading="lazy"><span>{e(gal[p][0].upper() if gal[p][0] != "otras" else L(lang, "Cruceros", "Keelboats"))}</span></a>' for p in picks)
    out[""] = page(lang, "", L(lang, "Inicio", "Home"),
        L(lang, "Andrea Stinga y Gabriel Gallego, tripulación de 470 Mixto de Lanzarote. Subcampeones de España sub-24 en 2026.",
                "Andrea Stinga and Gabriel Gallego, a Mixed 470 crew from Lanzarote. Spanish U24 runners-up in 2026."),
        f"""
<section class="hero">
 <img class="hero-bg" src="/assets/sailing.jpg" alt="{L(lang, 'Andrea Stinga y Gabriel Gallego navegando en 470 Mixto', 'Andrea Stinga and Gabriel Gallego sailing a Mixed 470')}" width="2048" height="1366" fetchpriority="high">
 <span class="photo-credit">{L(lang, 'Foto', 'Photo')}: Clara Giraldo / RCNA</span>
 <div class="wrap hero-content">
  <span class="eyebrow">AG ESP7 · 470 SAILING TEAM · LANZAROTE</span>
  <h1>{L(lang, '<span>Una isla.</span><span>Un equipo.</span><span>Todo por navegar.</span>', '<span>One island.</span><span>One team.</span><span>So much ahead.</span>')}</h1>
  <p>{L(lang, 'Andrea Stinga y Gabriel Gallego.<br>Desde Lanzarote, con el siguiente reto en la proa.', 'Andrea Stinga and Gabriel Gallego.<br>From Lanzarote, with the next challenge on the bow.')}</p>
  <div class="btn-row"><a class="btn btn-lg" href="{url(lang, 'equipo/')}">{L(lang, 'Conoce a la tripulación', 'Meet the crew')} {ICONS['arrow']}</a><a class="link-cta" href="{url(lang, 'patrocinio/')}">{L(lang, 'Tu marca puede subir a bordo', 'Your brand can come aboard')} <span aria-hidden="true">→</span></a></div>
  <a class="result-card" href="{url(lang, 'palmares/')}">
   <span class="rc-top">{L(lang, 'Campeonato de España · 2026', 'Spanish Championship · 2026')}</span>
   <span class="rc-main"><span class="big">2<sup>º</sup></span><span class="rc-text"><strong>{L(lang, 'Sub-24 · 470 Mixto', 'U24 · Mixed 470')}</strong><span>{L(lang, '4.º absoluto · Vilagarcía de Arousa', '4th overall · Vilagarcía de Arousa')}</span></span></span>
   <span class="rc-foot">{L(lang, 'El trabajo tiene su recompensa', 'Hard work pays off')} {ICONS['arrow']}</span>
  </a>
 </div>
 <div class="hero-foot"><div class="wrap"><span>28° 57′ N &nbsp; 13° 32′ W <em>LANZAROTE · {L(lang, 'ISLAS CANARIAS', 'CANARY ISLANDS')}</em></span><a href="#tripulacion">{L(lang, 'Descubre el equipo', 'Discover the team')} {ICONS['down']}</a></div></div>
</section>
<section class="stats" aria-label="{L(lang, 'El equipo en cifras', 'The team in numbers')}"><div class="wrap">
 <a class="stat" href="{url(lang, 'palmares/')}"><strong>{STATS['results']}</strong><span>{L(lang, 'resultados documentados con fuente', 'results documented with sources')}</span></a>
 <a class="stat" href="{url(lang, 'trayectoria/')}"><strong>{STATS['classes']}</strong><span>{L(lang, 'clases navegadas, de Optimist a cruceros', 'classes sailed, from Optimist to keelboats')}</span></a>
 <a class="stat" href="{url(lang, 'palmares/')}"><strong>{STATS['worlds']}</strong><span>{L(lang, 'mundiales juntos (420, Snipe y 470)', 'world championships together (420, Snipe and 470)')}</span></a>
 <a class="stat" href="{url(lang, 'trayectoria/')}"><strong>{STATS['since']}</strong><span>{L(lang, 'primer resultado documentado', 'first documented result')}</span></a>
</div></section>
<section class="block" id="tripulacion"><div class="wrap">
 <div class="section-head"><div><span class="eyebrow">{L(lang, 'La tripulación', 'The crew')}</span><h2>Andrea &amp; Gabriel</h2></div><a class="btn navy" href="{url(lang, 'equipo/')}">{L(lang, 'Ver el equipo', 'See the team')}</a></div>
 <div class="grid-2 crew-home">
  <a class="card crew-mini" href="{url(lang, 'palmares/')}#historia-andrea"><img src="/assets/optimist-2581-1.jpg" alt="{L(lang, 'Andrea Stinga en su etapa de Optimist', 'Andrea Stinga in her Optimist years')}" loading="lazy"><div><span class="role">{L(lang, 'Patrona', 'Helm')}</span><h3>Andrea Stinga</h3><p>{L(lang, 'Rumbo, táctica y decisiones al timón. De Optimist al 470, con resultados documentados desde 2016.', 'Course, tactics and decisions on the helm. From Optimist to 470, with documented results since 2016.')}</p></div></a>
  <a class="card crew-mini" href="{url(lang, 'palmares/')}#historia-gabriel"><img src="/assets/gabriel-matchrace-2025.jpg" alt="{L(lang, 'Tripulación de Gabriel Gallego en Match Race', 'Gabriel Gallego crew in Match Race')}" loading="lazy"><div><span class="role">{L(lang, 'Tripulante', 'Crew')}</span><h3>Gabriel Gallego</h3><p>{L(lang, 'Equilibrio, maniobra y coordinación. Vela doble con Andrea y experiencia en Match Race, vela latina y cruceros.', 'Balance, manoeuvres and coordination. Double-handed with Andrea, plus Match Race, lateen-sail and keelboat experience.')}</p></div></a>
 </div>
</div></section>
<section class="block alt"><div class="wrap">
 <div class="section-head"><div><span class="eyebrow">{L(lang, 'Última hora', 'Latest')}</span><h2>{L(lang, 'Desde el agua', 'From the water')}</h2></div><div class="btn-row"><a class="btn" href="{url(lang, 'temporada-2026/')}">{L(lang, 'Resumen de 2026', '2026 in review')}</a><a class="btn navy" href="{url(lang, 'actualidad/')}">{L(lang, 'Toda la actualidad', 'All news')}</a></div></div>
 <div class="grid news-home">{NEWS_HOME}</div>
</div></section>
<section class="block"><div class="wrap">
 <div class="section-head"><div><span class="eyebrow">{NAV[lang][6]}</span><h2>{L(lang, 'Así navegamos', 'How we sail')}</h2></div><a class="btn navy" href="{url(lang, 'galeria/')}">{L(lang, 'Ver las {n} fotos', 'See all {n} photos').replace('{n}', str(len(GALLERY)))}</a></div>
 <div class="gal-strip">{GAL_HOME}</div>
</div></section>
<section class="block alt"><div class="wrap">
 <div class="section-head"><div><span class="eyebrow">{L(lang, 'Nos apoyan', 'Our supporters')}</span><h2>{L(lang, 'Gracias por navegar con nosotros', 'Thank you for sailing with us')}</h2></div></div>
 {sponsor_strip(lang)}
</div></section>
<section class="block"><div class="wrap">
 <div class="cta"><div><span class="eyebrow">{NAV[lang][7]}</span><h2>{L(lang, '¿Tu marca sube a bordo?', 'Will your brand come aboard?')}</h2><p>{L(lang, 'Buscamos apoyos para desplazamientos, transporte del barco, inscripciones, material y preparación.', 'We are looking for support for travel, boat transport, entry fees, equipment and training.')}</p></div>
 <div class="btn-row"><a class="btn" href="{url(lang, 'patrocinio/')}">{L(lang, 'Ver propuestas', 'See proposals')}</a><a class="btn ghost" href="{wa(lang)}" target="_blank" rel="noopener">WhatsApp ↗</a><a class="btn ghost" href="{PDF_DOSSIER}">{L(lang, 'Descargar dossier', 'Download dossier')}</a><a class="btn ghost" href="{url(lang, 'presentacion/')}">{L(lang, 'Tarjeta de presentación', 'Presentation card')}</a></div></div>
</div></section>
""", home=True)

    # ---------- EQUIPO ----------
    out["equipo/"] = page(lang, "equipo/", NAV[lang][1],
        L(lang, "Andrea Stinga, patrona, y Gabriel Gallego, tripulante: la tripulación AG ESP7 de 470 Mixto.", "Andrea Stinga, helm, and Gabriel Gallego, crew: the AG ESP7 Mixed 470 team."),
        page_hero(lang, "AG ESP7", NAV[lang][1], L(lang, "Dos regatistas del Real Club Náutico de Arrecife que comparten barco desde el 420 y hoy compiten juntos en 470 Mixto.", "Two sailors from Real Club Náutico de Arrecife who have shared a boat since the 420 and now race together in the Mixed 470.")) + f"""
<section class="block"><div class="wrap"><div class="grid-2">
 <article class="card crew-card"><img src="/assets/sailing-action.jpg" alt="{L(lang, 'La tripulación AG ESP7 navegando en 470', 'The AG ESP7 crew sailing the 470')}" loading="lazy"><div class="body">
  <span class="role">{L(lang, 'Patrona', 'Helm')}</span><h2>Andrea Stinga</h2>
  <p>{L(lang, 'Rumbo, táctica y decisiones al timón.', 'Course, tactics and decisions on the helm.')}</p>
  <p>{L(lang, 'Empezó en Optimist, con resultados documentados desde 2016, y después compartió con Gabriel el recorrido por 420, Snipe y 470.', 'She started in the Optimist, with documented results since 2016, and then shared the path through 420, Snipe and 470 with Gabriel.')}</p>
  <ul><li>{L(lang, '2018 · Campeona insular de Fuerteventura de Optimist (absoluta y femenina)', '2018 · Fuerteventura Island Optimist champion (overall and women)')}</li><li>{L(lang, '2017 · Ganadora del X Trofeo ACCN, Optimist B', '2017 · Winner of the 10th ACCN Trophy, Optimist B')}</li><li>{L(lang, '2026 · 2.ª sub-24 en el Campeonato de España de 470 Mixto, con Gabriel', '2026 · 2nd U24 at the Spanish Mixed 470 Championship, with Gabriel')}</li></ul>
  <div class="links-inline"><a class="btn navy" href="{url(lang, 'palmares/')}#historia-andrea">{L(lang, 'Palmarés de Andrea', "Andrea's results")}</a><a class="btn ghost" href="{FB_A}" rel="noopener">Facebook</a></div>
 </div></article>
 <article class="card crew-card"><img src="/assets/team.jpg" alt="{L(lang, 'El 470 de AG ESP7 en regata', 'The AG ESP7 470 racing')}" loading="lazy"><div class="body">
  <span class="role">{L(lang, 'Tripulante', 'Crew')}</span><h2>Gabriel Gallego</h2>
  <p>{L(lang, 'Equilibrio, maniobra y coordinación.', 'Balance, manoeuvres and coordination.')}</p>
  <p>{L(lang, 'Además de su recorrido con Andrea en vela doble, navega con otras tripulaciones en Match Race, barquillos de vela latina y cruceros.', 'Besides his double-handed path with Andrea, he sails with other crews in Match Race, lateen-sail boats and keelboats.')}</p>
  <ul><li>{L(lang, '2026 · Bronce en el Campeonato de España de Cruceros con Antigua Craiova (RCNA)', '2026 · Bronze at the Spanish Keelboat Championship with Antigua Craiova (RCNA)')}</li><li>{L(lang, '2025 · Campeón de Canarias de vela latina con El Romerito', '2025 · Canary Islands lateen-sail champion with El Romerito')}</li><li>{L(lang, '2025 · Campeón de España de Match Race con su tripulación', '2025 · Spanish Match Race champion with his crew')}</li></ul>
  <div class="links-inline"><a class="btn navy" href="{url(lang, 'palmares/')}#historia-gabriel">{L(lang, 'Palmarés de Gabriel', "Gabriel's results")}</a><a class="btn ghost" href="{FB_G}" rel="noopener">Facebook</a></div>
 </div></article>
</div></div></section>
<section class="block alt"><div class="wrap"><div class="card together"><img src="/assets/medalla-espana-470-2026.jpg" alt="{L(lang, 'Andrea Stinga y Gabriel Gallego con sus medallas en Vilagarcía de Arousa', 'Andrea Stinga and Gabriel Gallego with their medals in Vilagarcía de Arousa')}" width="508" height="508" loading="lazy"><div><h2>{L(lang, 'Juntos en el barco', 'Together on board')}</h2><p>{L(lang, 'Andrea y Gabriel compiten juntos desde el 420, pasaron por el Snipe —con un Mundial juvenil en Miami en 2024— y hoy navegan en 470 Mixto, clase olímpica. Su club de referencia es el Real Club Náutico de Arrecife.', 'Andrea and Gabriel have raced together since the 420, moved on to the Snipe —including the 2024 Junior Worlds in Miami— and now sail the Olympic Mixed 470. Their home club is Real Club Náutico de Arrecife.')}</p><a class="btn" href="{url(lang, 'trayectoria/')}">{L(lang, 'Ver trayectoria', 'See track record')}</a></div></div></div></section>
""")

    # ---------- TRAYECTORIA ----------
    tl = [
        ("2016", L(lang, "Andrea, 2.ª en el Trofeo Santa Rosa (Optimist C).", "Andrea, 2nd at the Santa Rosa Trophy (Optimist C).")),
        ("2017", L(lang, "Andrea gana el X Trofeo ACCN en Optimist B; el RCNA gana por clubes.", "Andrea wins the 10th ACCN Trophy in Optimist B; RCNA wins the club ranking.")),
        ("2018", L(lang, "Andrea, campeona insular de Fuerteventura de Optimist.", "Andrea, Fuerteventura Island Optimist champion.")),
        ("2021", L(lang, "Juntos en 420: 2.º mixto sub-19 en la Copa de España (El Balís).", "Together in the 420: 2nd mixed U19 at the Spanish Cup (El Balís).")),
        ("2022", L(lang, "420: campeones de Canarias mixtos y 2.º mixto en la Copa de Canarias.", "420: Canary Islands mixed champions and 2nd mixed at the Canary Islands Cup.")),
        ("2023", L(lang, "Primer mundial juntos, en 420 (Alicante). Paso al Snipe: 5.º en la Semana Olímpica Canaria de Vela.", "First Worlds together, in the 420 (Alicante). Move to the Snipe: 5th at the Canary Islands Olympic Sailing Week.")),
        ("2024", L(lang, "Mundial juvenil de Snipe en Miami: 24.º de 46 tripulaciones. Andrea, plata en la Regata de la Mujer.", "Snipe Junior Worlds in Miami: 24th of 46 crews. Andrea, silver at the Women's Regatta.")),
        ("2025", L(lang, "Gabriel, campeón de España de Match Race y de Canarias de vela latina con otras tripulaciones.", "Gabriel, Spanish Match Race champion and Canary lateen-sail champion with other crews.")),
        ("2026", L(lang, "470 Mixto: Mundial Juvenil en Gdynia, subcampeones de España sub-24 y 4.º absoluto, y Portugal Grand Prix en Vilamoura. Gabriel, bronce en Cruceros.", "Mixed 470: Junior Worlds in Gdynia, Spanish U24 runners-up and 4th overall, and the Portugal Grand Prix in Vilamoura. Gabriel, bronze in keelboats.")),
    ]
    out["trayectoria/"] = page(lang, "trayectoria/", NAV[lang][2],
        L(lang, "Trayectoria individual y conjunta de Andrea Stinga y Gabriel Gallego.", "Individual and joint track record of Andrea Stinga and Gabriel Gallego."),
        page_hero(lang, "2016 – 2026", NAV[lang][2], L(lang, "Del Optimist al 470 Mixto: la evolución de la tripulación, año a año.", "From the Optimist to the Mixed 470: the crew's progress, year by year.")) + f"""
<section class="block"><div class="wrap grid-2">
 <div><ol class="timeline">{''.join(f'<li><span class="year">{y}</span><p>{t}</p></li>' for y, t in tl)}</ol></div>
 <div class="card"><h2>{L(lang, 'Clases navegadas', 'Classes sailed')}</h2><ul><li><strong>Optimist</strong> — {L(lang, 'etapa individual de Andrea', "Andrea's solo stage")}</li><li><strong>420</strong> — {L(lang, 'primera etapa juntos', 'first stage together')}</li><li><strong>Snipe</strong> — {L(lang, 'Semana Olímpica Canaria y Mundial juvenil', 'Canary Olympic Week and Junior Worlds')}</li><li><strong>470 Mixto</strong> — {L(lang, 'clase olímpica actual', 'current Olympic class')}</li><li><strong>Match Race, vela latina, cruceros</strong> — {L(lang, 'Gabriel con otras tripulaciones', 'Gabriel with other crews')}</li></ul>
 <div class="btn-row"><a class="btn" href="{url(lang, 'palmares/')}">{NAV[lang][4]}</a><a class="btn navy" href="{url(lang, 'regatas/')}">{NAV[lang][3]}</a></div></div>
</div></section>
"""+map_section(lang))

    # ---------- REGATAS ----------
    hist = [r for r in sorted_results() if r["who"] == "juntos"]
    out["regatas/"] = page(lang, "regatas/", NAV[lang][3],
        L(lang, "Regatas de AG ESP7: Campeonato de España de 470 Mixto 2026 y participaciones anteriores.", "AG ESP7 regattas: 2026 Spanish Mixed 470 Championship and previous events."),
        page_hero(lang, L(lang, "Calendario y crónicas", "Calendar and reports"), NAV[lang][3], L(lang, "Las regatas de la tripulación, con resultados y fuentes.", "The crew's regattas, with results and sources."), "/assets/team.jpg") + f"""
<section class="block"><div class="wrap grid-2">
 <article class="card"><span class="eyebrow">{L(lang, 'Última regata', 'Latest regatta')}</span><h2>{L(lang, 'Campeonato de España 470 Mixto', 'Spanish Mixed 470 Championship')}</h2>
  <p><strong>Vilagarcía de Arousa · {L(lang, '30 de octubre – 1 de noviembre de 2026', '30 October – 1 November 2026')}</strong></p>
  <p>{L(lang, 'Nueve mangas con muy buenas condiciones de mar y viento. Andrea y Gabriel terminaron con 31 puntos: <strong>4.º en la general absoluta</strong> y <strong>subcampeones de España sub-24</strong>, con el apoyo de CACT Lanzarote.', 'Nine races in great wind and sea conditions. Andrea and Gabriel finished on 31 points: <strong>4th overall</strong> and <strong>Spanish U24 runners-up</strong>, supported by CACT Lanzarote.')}</p>
  <div class="btn-row"><a class="btn" href="https://escora.rfgvela.es/results/semana-olimpica-galicia" rel="noopener">{L(lang, 'Clasificación oficial', 'Official results')} ↗</a><a class="btn navy" href="{url(lang, 'actualidad/')}">{L(lang, 'Crónicas', 'Reports')}</a></div></article>
 <article class="card"><span class="eyebrow">{L(lang, 'Próximas regatas', 'Upcoming regattas')}</span><h2>{L(lang, 'Calendario 2027', '2027 calendar')}</h2><p>{L(lang, 'Ya están publicadas las grandes regatas de 470 de 2027, empezando por la Lanzarote International Regatta (26–31 de enero). Todavía no hay participaciones de AG ESP7 confirmadas.', 'The major 470 regattas of 2027 are out, starting with the Lanzarote International Regatta (26–31 January). No AG ESP7 entries have been confirmed yet.')}</p><p><a class="btn" href="{url(lang, 'calendario/')}">{L(lang, 'Ver el calendario 2027', 'See the 2027 calendar')}</a></p><p class="small">{L(lang, 'Última regata internacional: 9.º Portugal Grand Prix, Vilamoura (26–29 nov 2026).', 'Latest international regatta: 9th Portugal Grand Prix, Vilamoura (26–29 Nov 2026).')} <a href="https://vilamourasailing.sailti.com/en/default/races/race-resultsall?text=9PGPR1-en" rel="noopener">{L(lang, 'Clasificación', 'Results')} ↗</a></p><p><a href="{IG}">{L(lang, 'Síguenos en Instagram', 'Follow us on Instagram')} @ag_esp7</a></p><p><a class="btn navy" href="{url(lang, 'trayectoria/')}#mapa">{L(lang, 'Ver el mapa de regatas', 'See the regatta map')}</a></p></article>
</div></section>
<section class="block alt"><div class="wrap"><div class="section-head"><div><span class="eyebrow">{L(lang, 'Fichas', 'In detail')}</span><h2>{L(lang, 'Regatas en detalle', 'Regattas in detail')}</h2></div><a class="btn" href="{url(lang, 'temporada-2026/')}">{L(lang, 'Resumen de la temporada 2026', '2026 season in review')}</a></div><div class="ev-grid">{"".join(event_card(lang, ev) for ev in EVENTS)}</div></div></section>
<section class="block"><div class="wrap"><h2>{L(lang, 'Regatas anteriores juntos', 'Previous regattas together')}</h2><div class="results">{''.join(result_card(lang, r) for r in hist)}</div></div></section>
""")

    # ---------- PALMARÉS ----------
    cards = "".join(result_card(lang, r) for r in sorted_results())
    out["palmares/"] = page(lang, "palmares/", NAV[lang][4],
        L(lang, "Palmarés de Andrea Stinga, Gabriel Gallego y de la tripulación conjunta, con fuentes.", "Results of Andrea Stinga, Gabriel Gallego and the joint crew, with sources."),
        page_hero(lang, L(lang, "Resultados con fuente", "Sourced results"), NAV[lang][4], L(lang, "Filtra por Andrea, Gabriel o los resultados conseguidos juntos. Ordenados del más reciente al más antiguo.", "Filter by Andrea, Gabriel or the results achieved together. Ordered from newest to oldest."), "/assets/podium.jpg") + f"""
<section class="block" id="palmares"><div class="wrap">
 <span id="historias"></span><span id="historia-andrea"></span><span id="historia-gabriel"></span>
 <div class="filters" role="tablist" aria-label="{L(lang, 'Filtrar palmarés', 'Filter results')}">
  <button class="filter" role="tab" type="button" data-pfilter="andrea" aria-controls="results-list">Andrea</button>
  <button class="filter" role="tab" type="button" data-pfilter="gabriel" aria-controls="results-list">Gabriel</button>
  <button class="filter" role="tab" type="button" data-pfilter="juntos" aria-controls="results-list">{L(lang, 'Juntos', 'Together')}</button>
 </div>
 <h2 class="sr-only">{L(lang, 'Resultados', 'Results')}</h2>
 <p class="counter" id="results-count" aria-live="polite"></p>
 <div class="results" id="results-list" role="tabpanel">{cards}</div>
 <p class="small muted" style="margin-top:2rem">{L(lang, 'Cada resultado corresponde a su clase, categoría y competición; no se suman como medallas de una única categoría. Los resultados sin año documentado en el archivo consultado aparecen al final.', 'Each result belongs to its own class, category and event; they are not added up as medals of a single category. Results without a documented year in the consulted archive appear last.')}</p>
</div></section>
""")

    # ---------- ACTUALIDAD ----------
    news = news_items(lang)
    news_html = "".join(
        f'<article class="card">{news_photo(lang, d)}<span class="eyebrow">{d}</span><h3>{e(t)}</h3><p>{e(s)}</p><p class="small">{L(lang, "Fuentes", "Sources")}: ' +
        " · ".join(f'<a href="{e(u)}" rel="noopener">{e(n)}</a>' for n, u in src) + '</p></article>'
        for d, t, s, src in news)
    out["actualidad/"] = page(lang, "actualidad/", NAV[lang][5],
        L(lang, "Noticias de AG ESP7, Andrea Stinga y Gabriel Gallego.", "News about AG ESP7, Andrea Stinga and Gabriel Gallego."),
        page_hero(lang, L(lang, "Noticias", "News"), NAV[lang][5], L(lang, "Lo último de la tripulación, siempre con enlace a la fuente.", "The latest from the crew, always linked to the source."), "/assets/sailing.jpg") +
        f'<section class="block"><div class="wrap"><h2 class="sr-only">{L(lang, "Noticias", "News")}</h2><div class="grid">{news_html}</div></div></section>')

    # ---------- GALERÍA ----------
    cats = [("all", L(lang, "Todas", "All")), ("470", "470"), ("420", "420"), ("snipe", "Snipe"), ("optimist", "Optimist"), ("otras", L(lang, "Otras clases", "Other classes"))]
    figs = "".join(
        f'<figure data-cat="{c}"><button type="button" aria-label="{L(lang, "Ampliar", "Enlarge")}: {e(alt[lang])}"><img src="{src}" data-full="{src}" alt="{e(alt[lang])}" loading="lazy"></button>'
        f'<figcaption>{e(cap[lang])}<small>{L(lang, "Foto", "Photo")}: {e(cr if isinstance(cr, str) else cr[lang])}</small></figcaption></figure>'
        for c, src, alt, cap, cr in GALLERY)
    out["galeria/"] = page(lang, "galeria/", NAV[lang][6],
        L(lang, "Galería de fotos de AG ESP7 por clases: 470, 420, Snipe y otras.", "AG ESP7 photo gallery by class: 470, 420, Snipe and others."),
        page_hero(lang, L(lang, "Fotos con crédito", "Credited photos"), NAV[lang][6], L(lang, "Fotos del equipo, de clubes y de medios, cada una con su crédito.", "Photos from the team, clubs and media, each with its credit."), "/assets/sailing-action.jpg") + f"""
<section class="block"><div class="wrap">
 <div class="filters" role="group" aria-label="{L(lang, 'Filtrar por clase', 'Filter by class')}">{''.join(f'<button class="filter" type="button" data-gfilter="{k}" aria-pressed="false">{v}</button>' for k, v in cats)}</div>
 <p class="counter" id="gallery-count" aria-live="polite"></p>
 <div class="gallery">{figs}</div>
</div></section>
<div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="{L(lang, 'Visor de imágenes', 'Image viewer')}" aria-hidden="true">
 <span class="lb-count"></span>
 <button class="lb-btn lb-close" type="button" aria-label="{L(lang, 'Cerrar', 'Close')}">×</button>
 <button class="lb-btn lb-prev" type="button" aria-label="{L(lang, 'Anterior', 'Previous')}">‹</button>
 <img src="" alt="">
 <button class="lb-btn lb-next" type="button" aria-label="{L(lang, 'Siguiente', 'Next')}">›</button>
 <div class="cap"></div>
</div>
""")

    # ---------- PATROCINIO ----------
    season, event, race = L(lang, "temporada", "season"), L(lang, "evento", "event"), L(lang, "regata", "regatta")
    eur = lambda n: L(lang, f"{n:,}".replace(",", ".") + " €", f"€{n:,}")
    frm = L(lang, "Desde", "From")
    modes = [
        (L(lang, "Patrocinador principal", "Main sponsor"), f"{frm} {eur(12000)} / {season}", L(lang, "Solo uno. Tu logo, el más grande en vela, casco y ropa. Presencia en la portada de la web, vídeo de temporada y una jornada navegando con el equipo.", "Only one. Your logo, the largest on sail, hull and clothing. Presence on our home page, a season video and a day sailing with the team.")),
        (L(lang, "Patrocinador de una regata", "Regatta sponsor"), f"{frm} {eur(4000)} / {race}", L(lang, "Haces posible una competición concreta: logo en el casco, publicaciones antes, durante y después, e informe final.", "You make one specific event possible: logo on the hull, posts before, during and after, and a final report.")),
        (L(lang, "Regata o trofeo con tu nombre", "Regatta or trophy in your name"), f"{frm} {eur(3000)} / {event}", L(lang, "«Trofeo Tu Empresa»: nombre del evento, cartelería, entrega de premios, fotos y vídeo. En pruebas acordadas con el club organizador.", "“Your Company Trophy”: event name, posters, prize-giving, photos and video. At events agreed with the organising club.")),
        (L(lang, "Colaborador oficial", "Official partner"), f"{frm} {eur(1000)} / {season}", L(lang, "Logo en la ropa y en la web, y cuatro publicaciones al año.", "Logo on clothing and website, and four posts a year.")),
        (L(lang, "Amigo del equipo", "Friend of the team"), f"{frm} {eur(300)} / {season}", L(lang, "Tu nombre en la web y un agradecimiento en redes.", "Your name on the website and a thank-you on social media.")),
        (L(lang, "Colaborador técnico", "Technical partner"), L(lang, "Material o servicios", "Equipment or services"), L(lang, "Material, mantenimiento, preparación o servicios profesionales. La visibilidad se acuerda según lo que aportes.", "Equipment, maintenance, training or professional services. Visibility is agreed according to your contribution.")),
    ]
    needs = L(lang, ["Desplazamientos", "Transporte del barco", "Inscripciones", "Mantenimiento", "Material", "Preparación deportiva"],
                    ["Travel", "Boat transport", "Entry fees", "Maintenance", "Equipment", "Training"])
    steps = L(lang, ["Elegir objetivos", "Concretar aportación y alcance", "Acordar acciones, fechas y permisos por escrito", "Compartir seguimiento"],
                    ["Choose objectives", "Define contribution and scope", "Agree actions, dates and permissions in writing", "Share follow-up"])
    out["patrocinio/"] = page(lang, "patrocinio/", NAV[lang][7],
        L(lang, "Apoya a AG ESP7: modalidades de patrocinio y colaboración con la tripulación de 470 Mixto de Lanzarote.", "Support AG ESP7: sponsorship and partnership options with Lanzarote's Mixed 470 crew."),
        page_hero(lang, L(lang, "Tu marca a bordo", "Your brand on board"), NAV[lang][7], L(lang, "Una tripulación joven de Lanzarote, con resultados nacionales y un proyecto olímpico en 470 Mixto.", "A young crew from Lanzarote with national results and an Olympic-class project in the Mixed 470."), "/assets/sailing.jpg").replace('</div></section>', f'<div class="btn-row"><a class="btn" href="{wa(lang)}" target="_blank" rel="noopener">{L(lang, "Escríbenos por WhatsApp", "Message us on WhatsApp")} ↗</a></div></div></section>') + f"""
<section class="block"><div class="wrap">
 <h2>{L(lang, 'Qué ofrecemos', 'What we offer')}</h2>
 <div class="grid">
  <div class="card"><h3>{L(lang, 'Visibilidad', 'Visibility')}</h3><p>{L(lang, 'Presencia en barco, equipación y soportes, sujeta a los espacios disponibles y a la normativa de cada competición.', 'Presence on the boat, kit and materials, subject to available space and each event’s rules.')}</p></div>
  <div class="card"><h3>{L(lang, 'Contenido', 'Content')}</h3><p>{L(lang, 'Contenidos de entrenamientos y regatas para tus canales y los nuestros.', 'Training and racing content for your channels and ours.')}</p></div>
  <div class="card"><h3>{L(lang, 'Menciones y acciones', 'Mentions and activities')}</h3><p>{L(lang, 'Menciones en web y redes, y acciones conjuntas acordadas.', 'Mentions on the website and social media, and agreed joint activities.')}</p></div>
  <div class="card"><h3>{L(lang, 'Seguimiento', 'Follow-up')}</h3><p>{L(lang, 'Te contamos qué acciones se hicieron y qué resultados deportivos se obtuvieron.', 'We report the activities carried out and the sporting results achieved.')}</p></div>
 </div>
</div></section>
<section class="block alt"><div class="wrap">
 <h2>{L(lang, 'Modalidades', 'Options')}</h2>
 <div class="grid modes">{''.join(f'<div class="card{" main" if k == 0 else ""}"><h3>{e(t)}</h3><p class="price">{e(pr)}</p><p>{e(d)}</p></div>' for k, (t, pr, d) in enumerate(modes))}</div>
 <p class="muted small">{L(lang, 'Importes orientativos: cada acuerdo se define contigo y se cierra por escrito. La publicidad en el barco y la ropa se ajusta a la normativa de la clase y de cada competición.', 'Indicative amounts: every agreement is defined with you and closed in writing. Advertising on the boat and clothing follows class and event rules.')}</p>
 <h2 style="margin-top:3rem">{L(lang, 'Qué cubre tu apoyo', 'What your support covers')}</h2>
 <div class="tags">{''.join(f'<span class="tag">{e(n)}</span>' for n in needs)}</div>
 <h2 style="margin-top:3rem">{L(lang, 'Cómo lo hacemos', 'How it works')}</h2>
 <ol class="steps">{''.join(f'<li class="card">{e(s)}</li>' for s in steps)}</ol>
</div></section>
<section class="block"><div class="wrap grid-2">
 <div class="card"><h2>{L(lang, 'Cuéntanos tu idea', 'Tell us your idea')}</h2>
  <p class="muted small">{L(lang, 'Rellénalo y se abrirá WhatsApp con el mensaje escrito; solo tendrás que pulsar enviar. Esta web no guarda tus datos.', 'Fill it in and WhatsApp will open with the message written; you just press send. This website does not store your data.')}</p>
  <form class="form" id="sponsor-form" data-wa="{WA_NUM}" novalidate>
   <label>{L(lang, 'Marca o empresa', 'Brand or company')}<input name="brand" autocomplete="organization" required></label>
   <label>{L(lang, 'Modalidad', 'Option')}<select name="mode">{''.join(f'<option>{e(t)}</option>' for t, _, _ in modes)}</select></label>
   <label>{L(lang, 'Idea o propuesta', 'Idea or proposal')}<textarea name="idea" required></textarea></label>
   <button class="btn" type="submit">{L(lang, 'Continuar en WhatsApp', 'Continue on WhatsApp')} ↗</button>
  </form>
  <p class="status" id="sponsor-status" aria-live="polite"></p>
  <div class="out" id="sponsor-msg" hidden></div>
  <div class="btn-row"><button class="btn navy" type="button" id="sponsor-copy" hidden>{L(lang, 'Copiar mensaje', 'Copy message')}</button><a class="btn" id="sponsor-ig" href="https://ig.me/m/ag_esp7" rel="noopener" hidden>{L(lang, 'Abrir Instagram', 'Open Instagram')} ↗</a></div>
 </div>
 <div class="card"><h2>{L(lang, 'Quienes ya nos apoyan', 'Who already supports us')}</h2>{sponsor_strip(lang, cards=True)}
  <div class="btn-row"><a class="btn" href="{PDF_DOSSIER}">{L(lang, 'Dossier de patrocinio (PDF, en español)', 'Sponsorship dossier (PDF, in Spanish)')}</a><a class="btn navy" href="{url(lang, 'presentacion/')}">{NAV[lang][8]}</a></div></div>
</div></section>
""")

    # ---------- PRESENTACIÓN ----------
    out["presentacion/"] = page(lang, "presentacion/", NAV[lang][8],
        L(lang, "Tarjeta de presentación y dossier de patrocinio de AG ESP7.", "AG ESP7 presentation card and sponsorship dossier."),
        page_hero(lang, "AG ESP7", NAV[lang][8], L(lang, "Todo lo esencial del equipo en una página, para leer aquí o descargar.", "Everything essential about the team on one page, to read here or download."), "/assets/sailing.jpg") + f"""
<section class="block alt"><div class="wrap">
 <div class="pres"><div class="photo" style="background-image:url('/assets/sailing.jpg')" role="img" aria-label="{L(lang, 'Andrea y Gabriel navegando en 470', 'Andrea and Gabriel sailing the 470')}"></div>
 <div class="body"><span class="eyebrow">AG ESP7 · 470 SAILING TEAM · LANZAROTE</span>
  <h2>{L(lang, 'Una isla. Un equipo. Todo por navegar.', 'One island. One team. So much ahead.')}</h2>
  <p><strong>Andrea Stinga</strong> — {L(lang, 'patrona', 'helm')}<br><strong>Gabriel Gallego</strong> — {L(lang, 'tripulante', 'crew')}</p>
  <p class="result-card" style="max-width:none"><span class="big" style="font-size:2.2rem">2.º</span> {L(lang, 'España sub-24 · 4.º absoluto · 470 Mixto 2026', 'Spain U24 · 4th overall · Mixed 470 2026')}</p>
  <p><a href="https://agesp7.es">agesp7.es</a> · <a href="{IG}">@ag_esp7</a></p>
  <div class="btn-row"><a class="btn" href="{PDF_CARD[lang]}?v={V}" download>{L(lang, 'Descargar tarjeta (PDF)', 'Download card (PDF)')}</a><a class="btn navy" href="{PDF_CARD['en' if lang == 'es' else 'es']}?v={V}">{L(lang, 'Tarjeta en inglés', 'Card in Spanish')}</a><a class="btn ghost" href="{url(lang, 'prensa/')}">{L(lang, 'Kit de prensa', 'Press kit')}</a></div>
 </div></div>
 <h2 style="margin-top:3rem">{L(lang, 'Nos apoyan', 'Our supporters')}</h2>
 {sponsor_strip(lang)}
 <details class="viewer"><summary>{L(lang, 'Leer el dossier completo aquí', 'Read the full dossier here (in Spanish)')}</summary>
  <iframe src="{PDF_DOSSIER}" title="{L(lang, 'Dossier de patrocinio AG ESP7', 'AG ESP7 sponsorship dossier')}" loading="lazy"></iframe></details>
 <p><a href="{PDF_DOSSIER}" target="_blank" rel="noopener">{L(lang, 'Abrir el dossier en otra pestaña', 'Open the dossier in a new tab')} ↗</a>{'' if lang == 'es' else ' — the full dossier is in Spanish.'}</p>
</div></section>
""")
    for ev in EVENTS:
        out[f"regatas/{ev['slug']}/"] = event_page(lang, ev)
    out["calendario/"] = calendar_page(lang)
    out["prensa/"] = press_page(lang)
    out["temporada-2026/"] = season_page(lang)
    return out


import re as _re
_WDIR = DIST / "assets" / "w"

def _var(path, w):
    stem = pathlib.Path(path).stem
    p = _WDIR / f"{stem}-{w}.webp"
    return f"/assets/w/{stem}-{w}.webp" if p.exists() else None

def optimize_images(html_text):
    def img(m):
        tag = m.group(0)
        src = m.group(1)
        v8, v16 = _var(src, 800), _var(src, 1600)
        if not (v8 and v16) or "srcset=" in tag:
            return tag
        sizes = "100vw" if ("hero-bg" in tag or "ph-bg" in tag) else "(max-width: 760px) 100vw, 50vw"
        tag = tag.replace(f'data-full="{src}"', f'data-full="{v16}"')
        return tag.replace(f'src="{src}"', f'src="{v16}" srcset="{v8} 800w, {v16} 1600w" sizes="{sizes}"', 1)
    html_text = _re.sub(r'<img[^>]*?src="(/assets/[^"/]+\.(?:jpg|jpeg|webp|png))"[^>]*>', img, html_text)
    def bg(m):
        v = _var(m.group(1), 1600)
        return f"url('{v}')" if v else m.group(0)
    return _re.sub(r"url\('(/assets/[^'/]+\.(?:jpg|jpeg|webp|png))'\)", bg, html_text)

def write_sitemap():
    import datetime
    today = datetime.date.today().isoformat()
    rows = []
    for slug in PAGES + EXTRA + [f"regatas/{ev['slug']}/" for ev in EVENTS]:
        for lang in ("es", "en"):
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="https://agesp7.es{url(l, slug)}"/>' for l in ("es", "en"))
            alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="https://agesp7.es{url("es", slug)}"/>'
            pr = "1.0" if slug == "" else "0.8"
            rows.append(f"<url><loc>https://agesp7.es{url(lang, slug)}</loc><lastmod>{today}</lastmod><priority>{pr}</priority>{alts}</url>")
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(rows) + "\n</urlset>\n", encoding="utf-8")
    (DIST / "robots.txt").write_text("User-agent: *\nAllow: /\n\nSitemap: https://agesp7.es/sitemap.xml\n", encoding="utf-8")

def main():
    for lang in ("es", "en"):
        for slug, content in build(lang).items():
            p = DIST / (("en/" if lang == "en" else "") + slug) / "index.html"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(optimize_images(content), encoding="utf-8")
    (DIST / "favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="32" fill="#d52d40"/><path d="M32 10v36M32 12l14 26H32M30 16L18 38h12M12 46h40l-4 6H16z" fill="none" stroke="#fff" stroke-width="3.5" stroke-linejoin="round"/></svg>', encoding="utf-8")
    (DIST / "404.html").write_text('<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AG ESP7</title><link rel="stylesheet" href="/style.css"><body style="display:grid;place-items:center;min-height:100vh;text-align:center"><div><h1>404</h1><p>Página no encontrada · Page not found</p><a class="btn" href="/">agesp7.es</a></div></body></html>', encoding="utf-8")
    write_sitemap()
    write_ics()
    css = (DIST / "style.css").read_text(encoding="utf-8")
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};,>])\s*", r"\1", css).replace(";}", "}")
    (DIST / "style.min.css").write_text(css.strip() + "\n", encoding="utf-8")
    (DIST / "CNAME").write_text("agesp7.es\n")
    (DIST / ".nojekyll").write_text("")
    print("OK", sum(1 for _ in DIST.rglob("index.html")), "páginas")

if __name__ == "__main__":
    main()
