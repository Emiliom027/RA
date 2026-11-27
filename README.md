# Escultura BCI en Realidad Aumentada (Práctica Final IHC)

Busto 3D educativo para WebAR, optimizado para móvil (Safari iOS / WebXR Android).

## Contenido

- `modelo.glb` — Modelo 3D con cabeza real + casco BCI (11 sensores EEG, 35 cm, Z=0)
- `preview_render.png` — Render EEVEE con iluminación de estudio y Glare neón
- `qr_ihc_tema2.png` — Código QR de la ficha
- `index.html` — Visor WebAR con `<model-viewer>` (quick-look / scene-viewer / webxr) y botón AR

## Archivos de generación

- `build_final_v2.py` — Script principal: importa cabeza real, escala, construye casco BCI, exporta
- `generate_print_pdf.py` — Genera ficha técnica en PDF (modo blanco, ~18.5 x 12.5 cm)

## Despliegue

- Local: `python -m http.server 8080` en `proyecto-ihc-ra/`
- GitHub Pages: rama `main`, carpeta `proyecto-ihc-ra/` o `/docs`

## Estructura

```
proyecto-ihc-ra/
├── index.html
├── modelo.glb
├── preview_render.png
└── qr_ihc_tema2.png
```
