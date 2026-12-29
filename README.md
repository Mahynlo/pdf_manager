<p align="center">
  <img src="app/ui/src/assets/logo.png" alt="Logotipo de Extraer PDFs" width="128" height="128">
</p>

<h1 align="center">Extraer PDFs</h1>

<p align="center">
  <strong>Ver, anotar, rellenar, censurar y manipular archivos PDF en Windows.</strong><br>
  Con OCR, formularios, extracción por palabras clave, combinación y seguridad. Todo se procesa en tu equipo.
</p>

<p align="center">
  <a href="https://github.com/Mahynlo/pdf_manager/releases"><img alt="Última versión" src="https://img.shields.io/github/v/release/Mahynlo/pdf_manager?include_prereleases&label=versi%C3%B3n"></a>
  <img alt="Windows" src="https://img.shields.io/badge/plataforma-Windows-0078D6">
  <img alt="Python 3.10 o superior" src="https://img.shields.io/badge/Python-3.10%2B-3776AB">
  <img alt="Svelte 5" src="https://img.shields.io/badge/interfaz-Svelte%205-FF3E00">
  <img alt="Motor PDFium" src="https://img.shields.io/badge/motor-PDFium-4285F4">
  <a href="LICENSE"><img alt="Licencia Apache 2.0" src="https://img.shields.io/badge/licencia-Apache%202.0-blue"></a>
</p>

<p align="center">
  <a href="https://github.com/Mahynlo/pdf_manager/releases"><strong>Descargar</strong></a> ·
  <a href="docs/web/como-funciona.md">Cómo funciona</a> ·
  <a href="docs/web/README.md">Documentación</a> ·
  <a href="CHANGELOG.md">Cambios</a> ·
  <a href="https://github.com/Mahynlo/pdf_manager/issues">Avisar de un fallo</a>
</p>

![El visor de PDF](docs/web/imagenes/visor.png)

> [!NOTE]
> **Versión 0.2.0-beta.2-web: segunda versión de pruebas (beta) de la 0.2.0.** La interfaz ahora usa tecnología web
> (Svelte) dentro de una ventana de escritorio (pywebview + WebView2), con el backend en Python. Todo
> el trabajo con PDF usa un solo motor, PDFium (licencia Apache/BSD). **La última versión estable
> sigue siendo la 0.1.28** (Flet), que queda en la rama `Flet`. Ver [docs/README.md](docs/README.md).

## Contenido

- [Características](#características)
- [Qué está en fase de pruebas](#qué-está-en-fase-de-pruebas)
- [Instalación](#instalación)
- [Arquitectura](#arquitectura)
- [Desarrollo](#desarrollo)
- [Compilación](#compilación)
- [Versiones](#versiones)
- [Licencia](#licencia)
- [Versión Flet](#versión-flet)

## Características

| Herramienta | Para qué sirve |
|---|---|
| [Inicio](#inicio) | Accesos a cada herramienta y archivos recientes, en pestañas |
| [Visor de PDF](#visor-de-pdf) | Leer, anotar, sellar, firmar, organizar páginas, imprimir y exportar |
| [Formularios](#formularios) | Rellenar los campos de un PDF, crear campos nuevos y guardar sus datos |
| [Imágenes a PDF](#imágenes-a-pdf) | Convertir fotos y escaneos en un PDF, o añadirlos a uno abierto |
| [Censura](#censura) | Borrar para siempre datos personales y texto sensible |
| [OCR](#ocr) | Reconocer el texto de las páginas escaneadas |
| [Asistente IA](#asistente-ia-en-pruebas) | Preguntar sobre el documento, resumirlo y detectar datos sensibles (en pruebas) |
| [Combinar PDF](#combinar-pdf) | Unir varios PDF eligiendo y ordenando las páginas |
| [Extraer](#extraer) | Sacar de muchos PDF las páginas que mencionan algo |
| [Seguridad](#seguridad) | Poner o quitar contraseñas y permisos |
| [Crear PDF con código](#crear-pdf-con-código-beta) | Escribir un documento con código (pdfmake) o con el panel Diseño, viéndolo mientras tanto (beta) |

### Inicio

Accesos a cada herramienta y archivos recientes. Cada PDF y cada herramienta se abren en su pestaña.

![Inicio](docs/web/imagenes/inicio.png)

### Visor de PDF

- Zoom, scroll continuo, doble página o página única, miniaturas, índice y modo noche.
- Selección de texto (también entre páginas) y búsqueda con lista de resultados.
- **Anotaciones:** resaltar, subrayar, tachar, formas, flechas, pluma, texto libre, notas e imágenes.
  Se mueven, se redimensionan y se cambian de color, grosor y orden.
- **Sellos:** estándar (Aprobado, Borrador, Confidencial…), de texto (tus leyendas, editables como
  texto libre) y propios, creados desde una imagen (PNG, JPG, SVG) o desde anotaciones de la página.
- **Firmas:** dibujadas, escritas o desde una imagen, con iniciales opcionales. Se pueden guardar en
  el equipo para reutilizarlas. Es una firma visual, sin certificado digital.
- **Páginas:** girar, mover (también arrastrando miniaturas), duplicar, insertar, eliminar y extraer.
- Deshacer y rehacer (Ctrl+Z / Ctrl+Y) tanto las anotaciones como las operaciones de página.
- Imprimir con el diálogo de Windows/Edge (vista previa, páginas, orientación, color, márgenes,
  escala y doble cara), con las anotaciones y en calidad vectorial.
- Exportar el texto y las imágenes del documento, y **las páginas como imágenes** (PNG o JPG, a 96,
  150 o 300 ppp, con sus anotaciones).

📚 [Cómo está hecho el visor](docs/web/embedpdf.md)

### Formularios

- **Rellenar** los campos del PDF (texto, casillas, botones de opción y listas), pasar de un campo al
  siguiente y ver en un panel cuáles tienen valor.
- **Crear campos** nuevos sobre la página, uno o varios seguidos, y moverlos o cambiarles el tamaño.
- **Propiedades** como en los editores de formularios: nombre, obligatorio, solo lectura, no exportar,
  longitud máxima, multilínea, contraseña, un carácter por casilla, opciones de las listas, grupos de
  botones de opción y estilo.
- **Datos:** exportar los valores a un `.json`, importarlos en otro PDF con los mismos campos y vaciar
  el formulario, con deshacer.

![Formularios](docs/web/imagenes/formularios.png)

📚 [Guía de uso](src/assets/ayuda/03_FORMULARIOS.md) · [Cómo está hecho](docs/web/embedpdf.md#formularios-hechos-plugin-form)

### Imágenes a PDF

- Abre imágenes (PNG, JPG, WebP, BMP, GIF, SVG) desde Inicio, con Ctrl+O o arrastrándolas: cada una
  es una página de un **PDF nuevo** que se abre en el visor sin guardar (Ctrl+S → «Guardar como»).
- Tamaño de hoja (A4, Carta, Oficio, Legal, A5, A3 o el de la imagen), margen y encajar o rellenar.
- **Orientación automática** (cada página según su imagen) y, en las páginas que haga falta,
  **a mano** (vertical u horizontal), con la vista previa de todas las páginas tal como quedarán.
- Los JPG van tal cual (sin perder calidad) y las fotos del móvil salen derechas.
- En un PDF abierto: **insertar páginas desde imágenes** y **ajustar la imagen** de una página
  (otro tamaño, margen u orientación), con deshacer.

![Imágenes a PDF](docs/web/imagenes/imagenes-pdf.png)

📚 [Guía de uso](src/assets/ayuda/06_IMAGENES%20A%20PDF.md) · [Cómo está hecho](docs/web/imagenes-pdf.md)

### Censura

Marca lo que hay que tapar y revísalo en la página antes de aplicarlo:

- frases, expresiones regulares y patrones de datos personales (correos, teléfonos, tarjetas, RFC/CURP...);
- texto seleccionado y áreas dibujadas a mano;
- perfiles de censura guardados.

Cada coincidencia es una marca que se puede mover, borrar o deshacer. Al aplicar, el contenido de
debajo se borra para siempre y el documento solo se guarda como copia.

![Censura](docs/web/imagenes/censura.png)

### OCR

Reconoce el texto de páginas escaneadas (página actual, recorte o documento entero) y corrige la
orientación. El texto reconocido se puede seleccionar, buscar, censurar y exportar.

![OCR](docs/web/imagenes/ocr.png)

### Asistente IA (en pruebas)

Chat sobre el documento, resumen, datos clave y detección de datos sensibles (que se envían a
Censura). Sin clave de API responde en modo básico.

![Asistente IA en modo básico](docs/web/imagenes/asistente-ia.png)

> [!WARNING]
> El agente de IA está **en fase de pruebas** y todavía no está probado del todo. Necesita un
> proveedor configurado en el panel del asistente (Gemini u OpenAI con su clave de API, o una IA local como Ollama);
> sin él solo funciona el modo básico.

### Combinar PDF

Une varios PDF eligiendo, girando y reordenando las páginas, con vista previa del resultado.

![Combinar PDF](docs/web/imagenes/combinar.png)

### Extraer

Busca en varios PDF por palabras clave (o por rango de páginas) y genera un PDF con las páginas
encontradas.

![Extraer](docs/web/imagenes/extraer.png)

### Seguridad

- **Proteger:** contraseña de usuario y de propietario (AES-256) y permisos.
- **Desbloquear:** quita la protección de un PDF del que se conoce la contraseña.

![Seguridad](docs/web/imagenes/seguridad.png)

### Crear PDF con código (beta)

Escribe un documento como código de [pdfmake](https://pdfmake.github.io/docs/) (formato JSON5, nunca
JavaScript) o ármalo con el panel **Diseño** sin escribir código, con la vista previa al lado.
Trae plantillas, imágenes, tablas, listas, columnas, índice y códigos QR. El código se abre y se guarda
como archivo `.json5`, y el documento se abre en el visor para guardarlo como PDF, anotarlo o firmarlo.

![Crear PDF con código](docs/web/imagenes/crear-pdf.png)

> [!WARNING]
> Crear PDF está **en beta**: es nueva y todavía no está probada del todo. En la app lleva la etiqueta
> «Beta». Guarda el código a menudo («Archivo → Guardar») y revisa el PDF en el visor antes de usarlo.

## Qué está en fase de pruebas

La 0.2.0-beta.2-web es la **segunda versión de pruebas de la 0.2.0** (antes hubo la 0.2.0-beta-web, la
0.1.29-web y las 0.1.30 beta). La app cambió tanto desde la 0.1.28 (otra interfaz, un solo motor de PDF, versión para
navegador, formularios, Crear PDF con código, español e inglés) que deja la serie 0.1. Funciona en
general y pasa las pruebas automáticas, pero le falta uso real. Para trabajo importante, usa la 0.1.28
o guarda una copia del PDF antes de editarlo.

Qué conviene probar con uso real:

| Aspecto | Qué probar |
|---|---|
| **Abrir y guardar** | PDF variados (escaneados, de Word, grandes, con contraseña, con formularios). Guardar, «Guardar como» y volver a abrir: que no falte nada y que la contraseña se conserve |
| **Páginas** | Girar, mover (también arrastrando miniaturas), insertar, duplicar, eliminar y extraer, con Ctrl+Z / Ctrl+Y en medio, y guardar al final |
| **Anotaciones, sellos y firmas** | Crearlas, editarlas, guardarlas y abrir el PDF en otro lector (Edge, Acrobat) para ver que se ven igual |
| **Formularios** | Rellenar formularios reales, crear campos y cambiar sus propiedades, exportar e importar los datos, guardar y rellenar el PDF en otro lector |
| **Censura** | Marcar, aplicar y guardar la copia; comprobar en otro lector que el texto tapado ya no se puede copiar ni buscar (tampoco el del OCR) |
| **OCR** | Página, área y documento entero en escaneos reales; corregir orientación; buscar y exportar el texto reconocido |
| **Imágenes a PDF** | Fotos del móvil (verticales y apaisadas), capturas, PNG con transparencia y SVG; orientación automática y a mano; insertar y ajustar páginas en un PDF abierto; exportar páginas como imágenes y abrir el PDF guardado en otro lector |
| **Imprimir** | Distintas impresoras y «Microsoft Print to PDF», con anotaciones y páginas giradas |
| **Crear PDF con código (beta)** | Las plantillas, el panel Diseño (añadir, mover y cambiar bloques; deshacer), abrir y guardar el `.json5` con los diálogos de Windows, imágenes grandes, documentos largos (la vista previa muestra 30 páginas), la ventana estrecha y el PDF abierto en otro lector |
| **Asistente IA** | Con Gemini u OpenAI (clave de API) o con una IA local (Ollama, LM Studio). Sin proveedor responde en modo básico |
| **Combinar, Extraer y Seguridad** | Los diálogos de Windows para elegir archivos y carpetas, el progreso y los PDF que generan |
| **Memoria** | Cerrar un PDF grande y ver en el Administrador de tareas que baja la memoria; después, abrir otro y colocar un sello o una firma guardada |
| **Sistema** | Instalar sobre la 0.2.0-beta-web, cambiar el idioma en Ajustes, «Abrir con», arrastrar PDF desde el Explorador, varias pestañas y reordenarlas, ventana pequeña |

Limitaciones conocidas:

- Imprimir ya no tiene orden inverso ni orientación automática por página (lo hace ahora el diálogo de Windows).
- El instalador no está firmado: Windows SmartScreen puede avisar al instalarlo («Más información» → «Ejecutar de todas formas»).

### Cómo avisar de un fallo

Abre un [issue](https://github.com/Mahynlo/pdf_manager/issues) con:

1. qué hiciste, qué esperabas y qué pasó (una captura ayuda);
2. la versión (se ve en **Ajustes**);
3. el registro de la app, `%USERPROFILE%\.pdf_manager\app.log` (o en **Ajustes → Ver Registro de Diagnóstico…**);
4. si se puede, el PDF que falla (o uno parecido sin datos privados).

Si es un problema de seguridad, no abras un issue: sigue la [política de seguridad](SECURITY.md).

## Instalación

Descarga el instalador `ExtraerPDFs_Web_Setup_<versión>.exe` de la página de
[Releases](https://github.com/Mahynlo/pdf_manager/releases). Añade «Abrir con» para los PDF y admite
arrastrar archivos a la ventana.

## Arquitectura

```
app/            aplicación: ventana (pywebview), arranque y servicios Python que llama la interfaz
app/ui/         interfaz en Svelte (compilada con Vite); el visor dibuja los PDF con EmbedPDF (PDFium)
src/pdf_core/   lógica de PDF sin interfaz (PDFium, OCR, censura, combinar, seguridad...)
installer/web/  ejecutable (PyInstaller) e instalador (Inno Setup)
docs/web/       documentación de la versión web
```

La interfaz llama a los servicios de Python con `call('servicio.metodo', ...)`. EmbedPDF es dueño
del documento abierto en el visor: dibuja las páginas y edita anotaciones, formularios, páginas y
censura en la ventana. Python lee y escribe los archivos y hace lo que EmbedPDF no puede (OCR, IA,
orientación del escaneo) y las herramientas de archivos (combinar, extraer y seguridad).

- **[Cómo funciona, paso a paso](docs/web/como-funciona.md)**: diagramas de cada flujo (arranque,
  abrir, guardar, OCR, censura, la versión de navegador…). El mejor sitio para empezar.
- [Arquitectura y reglas](docs/web/arquitectura.md) y el resto de la
  [documentación técnica](docs/web/README.md).

## Desarrollo

Requisitos: Windows, Python 3.10 o superior con [uv](https://docs.astral.sh/uv/), y Node.js con
pnpm (para compilar la interfaz).

```bash
git clone https://github.com/Mahynlo/pdf_manager.git
cd pdf_manager
uv sync
```

```bash
uv run python -m app.main            # arrancar (recompila la interfaz si cambió)
uv run python -m app.main --dev      # con el servidor de Vite: recarga al guardar
uv run python -m app.main --debug    # con herramientas de desarrollo (F12)
uv run pytest                        # pruebas
```

La primera vez, si falta `app/ui/node_modules`, se ejecuta `pnpm install` automáticamente. Más
detalles en [docs/web/svelte.md](docs/web/svelte.md).

## Compilación

```powershell
.\installer\web\build.ps1                  # ejecutable + instalador
.\installer\web\build.ps1 -SkipInstaller   # solo el ejecutable
```

El instalador necesita Inno Setup 6. En GitHub lo genera el workflow `build-web.yml` al subir una
etiqueta `v*-web` (por ejemplo `v0.2.0-beta-web`). Detalle en
[docs/web/instalador.md](docs/web/instalador.md).

## Versiones

Los cambios de cada versión están en [CHANGELOG.md](CHANGELOG.md). Su sección se genera a partir de
los commits (`uv run python installer/changelog.py add`) y es también el texto de la Release de GitHub.
Cómo publicar una versión y cómo escribir los commits: [docs/web/versiones.md](docs/web/versiones.md).

## Licencia

Copyright © 2026 Malcom Navarro. Software libre con licencia [Apache 2.0](LICENSE), sin garantía.
En resumen (lo que vale es el texto de la licencia):

- Puedes usar la app gratis, también en el trabajo, y estudiar, modificar y distribuir su código, incluso
  dentro de otros productos.
- Si distribuyes la app o una versión modificada, incluye la licencia, conserva los avisos de autoría y el
  archivo [NOTICE](NOTICE), e indica qué archivos cambiaste.
- La licencia no da permiso para usar el nombre ni el logotipo de la app como marca de otro producto.
- Los PDF que creas o editas con la app son tuyos: la licencia no les afecta.

Las bibliotecas, fuentes y modelos de otros proyectos conservan su propia licencia: sus textos están en
[THIRD_PARTY_LICENSES.txt](THIRD_PARTY_LICENSES.txt) y en **Ajustes → Licencias de terceros…**.
Esta licencia es la de la versión actual, no la de la versión Flet.

## Versión Flet

Se retiró de esta rama. Sigue disponible:

- **Instalador:** `v0.1.28`, la última versión de Flet, en
  [Releases](https://github.com/Mahynlo/pdf_manager/releases/tag/v0.1.28). Se puede instalar junto a
  la versión web, porque cada una tiene su propia carpeta e instalación.
- **Código tal como quedó en la 0.1.28:** rama [`Flet`](https://github.com/Mahynlo/pdf_manager/tree/Flet)
  (`git clone -b Flet https://github.com/Mahynlo/pdf_manager.git`).
