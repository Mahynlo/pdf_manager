# Versión web

Interfaz en **Svelte** (`app/ui`, compilada con Vite) y backend en **Python**, unidos por pywebview
(WebView2 en Windows). El visor dibuja los PDF con **EmbedPDF** (motor PDFium en el navegador). Es la versión que se publica desde la 0.1.29-web; la 0.2.0-beta.2-web es la segunda versión de pruebas de la 0.2.0 y la última estable sigue siendo la 0.1.28,
la última de Flet (ya descartada). Las funciones se trajeron desde la versión Qt, ya retirada.

```
uv run python -m app.main            # arrancar (recompila la interfaz si cambió)
uv run python -m app.main --dev      # con el servidor de Vite: recarga al guardar
uv run python -m app.main --debug    # con herramientas de desarrollo (F12)
uv run pytest tests/test_app_backend.py tests/test_web_architecture.py
```

Las pruebas e2e (recorridos con Playwright en Edge, fuera de `pytest` y sin añadir Playwright como
dependencia) están en [tests/e2e](../../tests/e2e/README.md).

## Documentos

| Documento | Contenido |
|---|---|
| [como-funciona.md](como-funciona.md) | **Empieza aquí.** Cómo funciona cada parte, paso a paso y con diagramas: arranque, llamadas, abrir, guardar, OCR, censura, trabajos largos y la versión de navegador |
| [arquitectura.md](arquitectura.md) | Estructura de `app/`, comunicación JS ↔ Python, reglas y cómo migrar una herramienta |
| [modulos-python.md](modulos-python.md) | Módulos de Python (`src/pdf_core`), motor de PDF y reglas |
| [paridad.md](paridad.md) | Lista función por función de la versión Qt (retirada) y su estado en la web |
| [instalador.md](instalador.md) | Ejecutable (PyInstaller), instalador (Inno Setup), «Abrir con» e instancia única |
| [svelte.md](svelte.md) | La interfaz en Svelte (`app/ui`): estructura, compilación y cómo escribir componentes |
| [embedpdf.md](embedpdf.md) | Migración del visor a EmbedPDF paso a paso: plan, estado y cómo está hecho cada paso |
| [imagenes-pdf.md](imagenes-pdf.md) | Imágenes en el visor: el PDF que se escribe con ellas, el documento nuevo sin archivo, insertar y ajustar páginas, exportar páginas como imágenes |
| [crear-pdf.md](crear-pdf.md) | Crear PDF con código: pdfmake en un worker, el editor (CodeMirror), el panel Diseño (editar sin escribir código), la vista previa y por qué el código es JSON5 y no JavaScript |
| [navegador.md](navegador.md) | La app en un navegador: el mismo Python en wasm (Pyodide) |
| [idiomas.md](idiomas.md) | Español e inglés: cómo se elige el idioma, los catálogos de la interfaz, los mensajes de Python, la Ayuda y el instalador |
| [ayuda.md](ayuda.md) | La Ayuda: cómo se escriben las guías (título, índice, teclas, recuadros, enlaces) y cómo se regeneran sus capturas |
| [diseno.md](diseno.md) | Paleta de colores, tipografía, medidas, el estilo HeroUI/React Aria de los componentes y cómo es la pantalla de Inicio |
| [responsive.md](responsive.md) | Adaptación a cada pantalla: cortes, reglas y cómo comprobarlo |
| [versiones.md](versiones.md) | Publicar una versión: el changelog generado de los commits, cómo escribirlos y la Release |
| [seguridad.md](seguridad.md) | Seguridad: amenazas, medidas (CSP, servidor local, clave de la IA…), riesgos aceptados y cómo comprobarlo |
| [licencias.md](licencias.md) | Licencia de la app y textos de las licencias de terceros: cómo se generan y dónde van |
| [rendimiento.md](rendimiento.md) | Rendimiento: cómo se mide (app instalada y aislada), resultados, qué pasa al minimizar y mejoras posibles (en investigación) |

## Estado

### Terminado

- **Ventana y pestañas**:
  - Inicio fija, una pestaña por herramienta y una por PDF, menú de marca, tema claro/oscuro;
  - atajos y barra de estado;
  - aviso de cambios sin guardar al cerrar una pestaña o la ventana.
- **Inicio**: abrir un documento (o soltarlo), herramientas y archivos recientes con su tamaño.
- **Combinar, Seguridad y Extraer**: completas, con trabajos en segundo plano, contraseñas y progreso.
- **Ajustes y Ayuda**: tema, recientes, registro de diagnóstico, atajos y manuales.
- **Crear PDF** (beta): un documento escrito como código de pdfmake (JSON5) o con el panel Diseño, con vista
  previa al escribir, plantillas e imágenes; se abre en el visor para guardarlo (ver [crear-pdf.md](crear-pdf.md)).
- **Visor de PDF** (páginas dibujadas por EmbedPDF, ver [embedpdf.md](embedpdf.md)):
  - Lectura: zoom, modos de vista, navegación, miniaturas, índice, modo noche.
  - Páginas: rotar, mover (también arrastrando miniaturas), duplicar, insertar, eliminar y extraer.
  - Guardado: guardar y guardar como; un PDF cifrado conserva su contraseña.
  - Texto: selección con EmbedPDF (también entre páginas; palabra con doble clic, línea con triple), copiar y búsqueda con resultados.
  - Anotaciones:
    - resaltar, subrayar, tachar;
    - rectángulo, círculo, flecha, pluma;
    - texto libre, notas, sellos y leyendas guardadas;
    - estilo por herramienta (color, grosor de 0,5 a 100 pt, relleno, tamaño de letra), recordado
      entre sesiones; selector de color propio con «Aplicar», recientes y cuentagotas;
    - edición con el puntero: mover, redimensionar, estilo, orden; en figuras y trazos, duplicar y
      crear un sello propio con lo seleccionado;
    - deshacer y rehacer.
  - OCR: página actual, recorte y lotes, con métricas y cajas en el lienzo; el texto reconocido se
    selecciona, se busca y se exporta. Corrección de orientación (una página o todas).
  - Censura: términos, patrones de datos personales, selecciones, áreas marcadas a mano y perfiles
    guardados; cada coincidencia es una marca que se revisa en la página antes de la aplicación
    irreversible (solo se guarda como copia).
  - Imprimir: el diálogo de WebView2 (vista previa, impresora, copias, páginas, orientación, color,
    márgenes, escala y doble cara) con el PDF y sus anotaciones;
  - Asistente IA: chat, resumen, datos clave y datos sensibles (que se envían a «Censura»). Sin
    las dependencias del agente ni clave de API responde en modo básico.
  - Exportar: texto e imágenes.

- **Sistema**: arrastrar y soltar PDFs, instancia única y «Abrir con» (el ejecutable recibe las rutas).
- **Distribución**: ejecutable con PyInstaller e instalador con Inno Setup (`installer/web/build.ps1`, o el
  workflow `build-web.yml` con una etiqueta `v*-web`). Probado instalado: «Abrir con» y OCR.

### Pendiente

- **Pruebas de la 0.2.0-beta.2-web** (segunda versión de pruebas de la 0.2.0): uso real del visor, los formularios, Crear PDF, los dos idiomas y el instalador antes de sacar la 0.2.0-web estable.
- **Crear PDF con código**: en beta (etiqueta «Beta» en Inicio, el menú y su cabecera); falta uso real
  del panel Diseño, de abrir y guardar el `.json5` con los diálogos de Windows y de documentos largos.
  Pendiente también: elegir un bloque haciendo clic en la vista previa. Ver [crear-pdf.md](crear-pdf.md#estado-beta).
- **Rendimiento** (en investigación, sin cambios todavía): la memoria es lo mejorable:
  - `numpy` reserva 267 MB al importarse; con 2 hilos de OpenBLAS se ahorran unos 175 MB de memoria
    comprometida, pero casi nada de RAM;
  - el OCR llega a 2,4–3,5 GB mientras trabaja (1,7 GB o más en RAM) por la reserva de onnxruntime;
  - la memoria de un PDF grande no se devuelve al cerrarlo.

  Quedan pruebas por hacer poco a poco (operaciones pesadas, PDF reales, uso prolongado, navegador):
  ver «Próximas pruebas» en [rendimiento.md](rendimiento.md).
- **Asistente IA con agente**: en fase de pruebas, no está probado del todo. Sin un proveedor
  configurado (clave de API o IA local) responde en modo básico.
- **En pruebas con uso real**: censura con marcas, deshacer las operaciones de página, anotaciones,
  impresión e instalador (lista completa en el [README](../../README.md#-qué-está-en-fase-de-pruebas)).

El detalle de cada función, con las diferencias respecto a Qt, está en [paridad.md](paridad.md).
