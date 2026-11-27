# AGENTS.md - Proyecto IHC: Escultura BCI en Realidad Aumentada

## Resumen del Proyecto
Desarrollo de un objeto 3D educativo (Busto BCI minimalista) para WebAR, optimizado para visualización en Safari (iOS) y WebXR (Android).

## Especificaciones Técnicas Críticas
- **Geometría:** < 40,000 polígonos.
- **Origen:** Pivote en `Z = 0` (base del cuello).
- **Escala:** ~35 cm altura.
- **Materiales:** PBR (Cerámica blanca mate, Negro técnico/fibra, Cian emisivo).
- **Formato:** `modelo.glb`.

## Flujo de Trabajo Obligatorio
1. **Configuración:** Conectar servidores MCP de `TextureCraft` y `Blender` (ver `opencode.json`).
2. **Modelado (Blender):** Crear busto con 5 sensores, líneas en relieve y halo superior.
3. **Texturizado (TextureCraft):** Aplicar materiales PBR.
4. **Despliegue WebAR:** Estructura en `proyecto-ihc-ra/` usando `<model-viewer>`.
5. **Generación Ficha:** Crear `ficha_entrega_ihc.pdf` y `qr_ihc_tema2.png` usando Python.
   - **Datos Estudiante:** Jose Emilio Marte Navarro (22-EISM-1-051).

## Comandos y Herramientas
- Uso de `Pillow`/`reportlab` para la generación automática de la ficha técnica.
- Despliegue mediante GitHub Pages/Vercel (usar CLI).
