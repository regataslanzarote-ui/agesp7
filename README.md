# AG ESP7 · agesp7.es

Web oficial de **Andrea Stinga y Gabriel Gallego**, tripulación de 470 Mixto de Lanzarote y subcampeones de España sub-24 en 2026.

- Web: https://agesp7.es
- Patrocinio: https://agesp7.es/patrocinio/
- Kit de prensa: https://agesp7.es/prensa/
- Instagram: [@ag_esp7](https://www.instagram.com/ag_esp7/)

## Cómo está hecha

- `data/results.json`: palmarés (fuente única para la web y los PDF).
- `data/calendar.json`: calendario de la temporada.
- `data/assets.json`: origen de cada foto o logotipo. Las imágenes que ya están en `dist/assets/` no se vuelven a descargar.
- `scripts/build_site.py`: genera las páginas en español e inglés en `dist/`.
- `scripts/make_pdfs.py`: tarjeta de presentación y dossier en `dist/descargas/`.
- `.github/workflows/publicar.yml`: al subir cambios a `main`, genera todo y lo publica.

Las fotografías y los logotipos pertenecen a sus autores y titulares.
