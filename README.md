# AG ESP7 · agesp7.es

Web de Andrea Stinga y Gabriel Gallego (470 Mixto, Lanzarote). Reconstruida el 10/12/2026 tras perderse el alojamiento original en ChatGPT Sites.

- `data/results.json` — palmarés (fuente única; se usa en web y PDF).
- `data/assets.json` — origen de cada foto/logo. Si sustituyes una imagen en `dist/assets/`, no se vuelve a descargar.
- `scripts/build_site.py` — genera las 18 páginas ES/EN en `dist/`.
- `scripts/make_pdfs.py` — tarjeta ES/EN y dossier en `dist/descargas/`.
- `.github/workflows/publicar.yml` — al subir cambios: descarga imágenes, genera páginas y PDF, y publica en GitHub Pages.
