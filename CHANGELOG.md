# Changelog

## [0.2.0-beta.2-web] - 2026-12-28

Segunda versión de pruebas de la **0.2.0**: la app devuelve la memoria al cerrar documentos, la
interfaz estrena estilo, girar páginas tiene su propio menú y el navegador guarda lo que descarga. Es la
primera con licencia **Apache 2.0**. **La última versión estable sigue siendo la 0.1.28** (Flet). Qué
conviene probar y cómo avisar de un fallo: ver el [README](README.md#qué-está-en-fase-de-pruebas).

Publicada el 27 de diciembre y vuelta a publicar el 28 con la licencia, los textos de terceros y los
recursos descargados del navegador. Si instalaste la del 27, descárgala de nuevo.

### Added
- **Menú «Girar»** en la barra del visor: girar 90° o 180° esta página, voltear todas y corregir la orientación del escaneo. Antes estaba en el menú ⋮.
- **Teclado**: los archivos recientes se recorren con las flechas, se abren con Intro y se quitan con Supr; las pestañas internas de las herramientas se cambian con ← →.
- **Recursos descargados** (navegador): Python, el motor del visor y los modelos de OCR se guardan y no se vuelven a descargar en cada visita. En **Ajustes → Recursos descargados** se ve cuánto ocupan y se pueden descargar por adelantado o eliminar.
- **Licencia Apache 2.0** para la app. En **Ajustes → Licencias de terceros…** se pueden leer los textos completos de las licencias de lo que incluye; también van en la carpeta de instalación.

### Changed
- **Estilo nuevo** en toda la app, en tema claro y oscuro: superficies sin borde, sombras suaves, esquinas más amplias y botones y campos con relleno.
- El botón de miniaturas está ahora al principio de la barra del visor.
- En pantallas táctiles, los efectos de pasar el ratón ya no se quedan marcados.

### Performance
- **Al cerrar un PDF grande se libera la memoria del visor.** Con un escaneado de 125 MB, la RAM después de cerrarlo baja de unos 980 a unos 430 MB en escritorio, y de unos 1300 a unos 980 MB en el navegador. Con otro documento abierto en otra pestaña no se libera hasta cerrarlos todos.
- **OCR en el navegador**: los modelos se liberan tras 12 segundos sin uso y se vuelven a cargar cuando hacen falta.
- **Archivos grandes en el navegador**: al abrirlos ya no queda reservada memoria del tamaño del archivo.
- **OCR en equipos con poca RAM**: con menos de 4 GB libres usa menos memoria, a cambio de ir algo más lento.

### Security
- **Política de seguridad** ([SECURITY.md](https://github.com/Mahynlo/pdf_manager/blob/main/SECURITY.md)): qué versiones reciben correcciones y cómo avisar en privado de una vulnerabilidad.
- Vite actualizado a 8.3.8 (aviso GHSA-p4f5-76q4-ffq7). Solo se usa para compilar; no va dentro de la app.

### Documentation
- Capturas nuevas en el README, análisis de rendimiento y memoria (`docs/web/rendimiento.md`) y guía de estilo (`docs/web/diseno.md`).
- Cómo se generan los textos de las licencias de terceros (`docs/web/licencias.md`).

## [0.2.0-beta-web] - 2026-12-08

Primera versión de pruebas de la **0.2.0**. La app cambió tanto desde la 0.1.28 (otra interfaz, otro
motor de PDF, versión para navegador y herramientas nuevas) que deja la serie 0.1. **La última
versión estable sigue siendo la 0.1.28** (Flet). Qué conviene probar y cómo avisar de un fallo: ver
el [README](README.md#qué-está-en-fase-de-pruebas).

### Added
- **Crear PDF con código (beta)**: escribe un documento como código de pdfmake (JSON5) o ármalo con el panel **Diseño** sin escribir código, con la vista previa al lado. Trae plantillas, imágenes, tablas, listas, columnas, índice y QR; el código se abre y se guarda como `.json5` y el resultado se abre en el visor. Los paneles se redimensionan y en el móvil el panel Diseño pasa a lista y detalle. Está en beta: lleva la etiqueta «Beta» en la app.
- **Formularios**: rellenar los campos de un PDF, crear campos nuevos (texto, casillas, opciones, listas) y cambiar sus propiedades, con su propia barra y panel; exportar e importar los datos.
- **Idiomas**: español e inglés en toda la app, la Ayuda y el instalador (en **Ajustes → Apariencia → Idioma**).
- **Ajustes nuevos**: tema según el sistema, zoom, modo de vista y miniaturas al abrir un documento, y la sección «Acerca de» con las licencias de terceros.
- **Imágenes**: exportar páginas como imágenes, e insertar y ajustar páginas de imagen en un PDF abierto desde «Imágenes a PDF».
- **Anotaciones**: barra de anotaciones con estilo (color, grosor, relleno) y crear un sello propio a partir de las anotaciones seleccionadas.
- **Menús del visor**: «Páginas», «Exportar» y «Vista» en la barra superior y como submenús en el menú principal (más cómodo en el móvil); menú contextual con clic derecho y texto que se puede seleccionar y copiar.

### Changed
- **Cursores** propios para arrastrar, colocar, ampliar, redimensionar y seleccionar texto, visibles sobre la página blanca (los de WebView2 eran blancos y se perdían).
- Iconos en lugar de emojis en toda la interfaz, y mejoras en el diálogo de imágenes, el panel de formularios y la ventana estrecha.

### Security
- `ws` actualizado a 8.23.1 (aviso GHSA-37g9-w4hg-h9qr). Solo lo usa Pyodide fuera del navegador; no iba dentro de la app.

### Documentation
- Guías de Ayuda nuevas (Formularios, Crear PDF con código) y en inglés; README reorganizado; `docs/web/crear-pdf.md` y la sección de cursores en `docs/web/diseno.md`.

## [0.1.30-beta.2-web] - 2026-11-20

### Added
- Agregar configuración de auditoría para ignorar avisos de seguridad específicos en pnpm
- Agregar configuración de Netlify para la publicación de la app web y cabeceras de seguridad
- Mejorar la lógica de lectura de texto OCR en EmbedPDF y actualizar la documentación correspondiente
- Mejorar la gestión de archivos recientes en el navegador y actualizar la documentación correspondiente
- Implementar descarga de modelos OCR y actualizar la lógica de servicios relacionados
- Mejorar la descarga de modelos OCR desde GitHub y actualizar la lógica de verificación

## [0.1.30-beta-web] - 2026-11-17

Segunda versión de pruebas de la versión web. **La última versión estable sigue siendo la 0.1.28**
(Flet). Esta sirve para probar con uso real los cambios grandes de abajo antes de una versión
estable; qué conviene probar y cómo avisar de un fallo: ver el
[README](README.md#-qué-está-en-fase-de-pruebas).

### Added
- **Sellos y firmas** en el visor: sellos estándar, sellos de texto editables, sellos propios (imágenes guardadas) y firmas dibujadas, que se pueden guardar o usar solo en la sesión.
- **Asistente IA con proveedores**: Gemini u OpenAI con su clave de API, o una IA local (Ollama, LM Studio…) con su dirección y modelo. Lee todo el documento (no solo las primeras páginas) y el panel es un chat con acciones rápidas (resumen, datos clave, datos sensibles).
- **Pestañas reordenables**: se arrastran con el ratón o con el dedo; Ctrl+Mayús+RePág/AvPág las mueve con el teclado.
- **Diseño adaptable**: la ventana se adapta a anchos pequeños (desde 420 px) y a pantallas grandes; los controles que no caben pasan a menús.
- **Versión para navegador** (Pyodide): el mismo código en una página web. Todavía no está publicada.

### Changed
- **Un solo motor de PDF**: todo usa PDFium (`pypdfium2` en Python y EmbedPDF en la ventana); se retiró PyMuPDF (licencia AGPL).
- **El visor es dueño del documento**: girar, mover, insertar, duplicar y eliminar páginas, guardar, imprimir y el texto del OCR se hacen en el visor sin recargar el PDF. Más rápido y con menos memoria en documentos grandes.
- **Imprimir** usa el diálogo de impresión de Windows (WebView2): vista previa, impresora, copias, doble cara, en vectorial. Ya no hay orden inverso ni orientación automática por página.
- **Censura**: las marcas también borran el texto reconocido por OCR.
- La interfaz pasó a TypeScript y todos sus textos están en un catálogo (`app/ui/src/texts/es`).

### Security
- Política de seguridad de contenido (CSP), la ventana no navega fuera de la app y los enlaces externos pasan por un único filtro.
- Las claves de API se guardan cifradas con DPAPI de Windows (las que estaban en texto plano se migran solas) y nunca salen en los mensajes de error.
- La instancia única ya no usa `pickle` y el servidor interno de bytes solo responde a su propia dirección.

### Documentation
- Arquitectura con diagramas (`docs/web/arquitectura.md`, `docs/web/como-funciona.md`), seguridad (`docs/web/seguridad.md`), versión de navegador y diseño adaptable.

## [0.1.29-web] - 2026-10-30

Primera versión web, en pruebas. Sustituye a la versión Flet, cuya última versión es la 0.1.28
(rama `Flet`). Qué está todavía en pruebas: ver el [README](README.md#-qué-está-en-fase-de-pruebas).

### Changed
- **Nueva interfaz web**: Svelte dentro de una ventana de escritorio (pywebview + WebView2), con el backend en Python (`app/`). Ver [docs/web](docs/web/README.md).
- **Instalador propio** (`ExtraerPDFs_Web_Setup_<versión>.exe`), que puede convivir con el de la versión Flet.
- Más escalas de zoom, mejoras visuales en los botones de cerrar pestaña y pantalla de inicio (*splash*).

### Documentation
- Documentación de la versión web (`docs/web/`), capturas y GIF de muestra en el README.

## [0.1.28] - 2026-06-23

Última versión con Flet.

### Changed
- Los archivos de ayuda se leen también en la app instalada (producción).
- Limpieza de librerías que ya no se usaban.

### Documentation
- Manuales de usuario de la pestaña «Ayuda».

## [0.1.27-Parte_1] - 2026-06-20

### Added
- **Pestaña de ayuda («Ayuda»)**: nueva pestaña cerrable accesible desde el menú ☰ → «Ayuda». Contiene cuatro secciones: *Primeros pasos* (abrir, navegar, zoom, guardar), *Herramientas disponibles* (anotaciones, extracción, combinar, seguridad, agente IA, búsqueda, censura), *Guardado de cambios* (Ctrl+S, Guardar como, advertencia al cerrar) y *Preguntas frecuentes* (PDFs protegidos, dónde se guardan las anotaciones, OCR sin conexión, agente IA, múltiples pestañas, desinstalación). Implementada en `src/help_tab.py` como `HelpTab`, siguiendo el mismo patrón que `settings_tab.py`.
- **Indicador de cambios sin guardar (●)**: cuando un PDF tiene anotaciones o ediciones no guardadas, la etiqueta de su pestaña muestra un punto `●` delante del nombre del archivo (ej. `● informe.pdf`). El punto desaparece automáticamente al guardar con Ctrl+S o «Guardar como». Implementado en `PDFViewerTab.get_tab_info()` y actualizado de forma ligera mediante `DocumentManagerUI.refresh_viewer_labels()` (sin reconstruir el árbol de controles completo).
- **Snackbar de confirmación al guardar**: tras guardar correctamente (Ctrl+S o Guardar como), aparece un snackbar verde con icono ✓ y el mensaje de confirmación. Los errores siguen usando el snackbar estándar sin color.
- **Sanitización de PDFs al abrir (`_sanitize_doc`)**: al cargar un PDF, el visor detecta y corrige automáticamente flujos con compresión raw-deflate no estándar (habituales en PDFs creados con Word, escáneres Dahua, Canon y similares) reescribiéndolos como zlib/deflate estándar. Esto evita los errores `zlib error: incorrect header check`, `FT_New_Memory_Face` y `jpeg: premature end of data` que causaban páginas en blanco tras anotar y guardar. La sanitización es **transparente**: el archivo en disco no cambia hasta que el usuario guarda explícitamente; solo la copia en memoria queda normalizada.
  - PDFs ≤ 30 MB → sanitización síncrona al abrir (imperceptible para el usuario).
  - PDFs de 30–300 MB → sanitización en hilo de fondo (`_start_bg_sanitize`); el visor es usable inmediatamente y `self.doc` se reemplaza bajo `_doc_lock` cuando termina.
  - PDFs > 300 MB → sanitización omitida (el coste de reescribir supera el beneficio en documentos tan grandes).
  - PDFs con firmas digitales (`doc.get_sigflags() >= 1`) → sanitización omitida para no invalidar las firmas.
  - Si la sanitización falla por cualquier motivo, se usa el documento original sin cambios.
- **Guardado con documento temporal (temp-doc)**: el proceso de guardado (Ctrl+S y Guardar como) usa ahora una copia temporal en memoria para la fase de recolección de basura (`garbage=4, deflate=True, clean=True`), en lugar de aplicarla directamente sobre `self.doc`. Esto evita que los efectos secundarios de `tobytes(garbage≥1)` (modificación de xrefs y streams en el documento en memoria) corrompan el estado interno del visor y provoquen páginas en blanco en renders posteriores.

### Changed
- **`DocumentManagerUI.rebuild()` propaga la etiqueta al `ft.Text` ya construido**: al actualizar la etiqueta de una pestaña existente (por ejemplo, al añadir o quitar el `●`), ahora se actualiza también el control `ft.Text` dentro del `ft.Container` del botón de pestaña ya montado, no solo el campo interno `entry.label`.
- **`_update_prevent_close()` usa `refresh_viewer_labels()` en lugar de `_rebuild_tabs()`**: la actualización del indicador `●` se hace mediante la nueva llamada ligera, evitando el `page.update()` extra que `_rebuild_tabs()` genera y que interrumpía el ciclo de reemplazo de imagen del render (causa del parpadeo/página en blanco que se observaba antes).

### Fixed
- **Páginas en blanco tras anotar y guardar en PDFs no estándar**: los PDFs creados con Microsoft Word, hardware Dahua y otros generadores usan raw-deflate sin encabezado zlib. MuPDF los renderiza correctamente la primera vez (caché interna), pero al invalidar la caché tras una anotación el re-render fallaba silenciosamente. La sanitización al abrir convierte todos los streams al formato estándar, eliminando el problema de raíz.
- **Páginas en blanco tras guardar en el mismo archivo (Ctrl+S) con PDFs no estándar**: `tobytes(garbage=4)` llamado directamente sobre `self.doc` modificaba la estructura interna del documento en memoria, dejándolo en estado inconsistente para renders posteriores. El enfoque de documento temporal aísla estos efectos secundarios.

## [0.1.26-Parte_2] - 2026-06-20

### Added
- **Búsqueda de texto completo (Ctrl+F)**: nuevo panel lateral «Buscar» que permite buscar texto en todo el documento con resaltado visual de coincidencias. La búsqueda es de **palabras completas** («util» no encuentra «utilidad») y admite frases de varias palabras («utilidad mayor»). Las cajas de resaltado se ajustan al glifo exacto mediante `search_for`, igual que la censura, lo que da recuadros precisos incluso en documentos escaneados con OCR. Incluye navegación anterior/siguiente, contador de coincidencias, lista de páginas con resultados y botón para enviar el término directamente al panel de censura.
- **Búsqueda en modo página única y doble**: al navegar a una coincidencia en vistas no continuas, el visor cambia a la página correcta usando `_scroll_to_page()` en lugar del offset de scroll continuo.
- **Overlays de búsqueda integrados en el ciclo de vida de slots**: los recuadros de búsqueda se reaplican automáticamente cuando un slot materializa (`_reapply_search_page`) y se limpian al desinflar, igual que los overlays de OCR y censura. La lista `_search_overlays` sigue el mismo patrón de virtualización lazy que el resto de overlays por página.

### Changed
- **Censura ignora mayúsculas/minúsculas por defecto**: el botón «Aa» del panel de censura arranca desactivado; ya no es necesario desactivarlo manualmente para buscar sin distinguir mayúsculas.
- **Atajo Ctrl+F abre el panel de búsqueda**: el atajo que antes ajustaba la página al ancho de la ventana («Ajustar a la página») fue reasignado a abrir el buscador. La acción de ajustar sigue disponible en el menú de zoom.

### Fixed
- **Cierre de pestaña más rápido**: `viewer.close()` ahora quita los dos file pickers del overlay en un solo `page.update()` en lugar de dos llamadas consecutivas, eliminando un round-trip innecesario a Flutter (~100-200 ms por pestaña cerrada).
- **Cierre de la aplicación más rápido**: `_do_close_app()` incrementa `_render_gen` en todos los tabs abiertos antes de llamar a `window.destroy()`, señalando a los workers de render que aborten para que el proceso Python termine más rápido tras cerrar la ventana.

### Tests
- **`tests/test_search.py`** (25 casos): cubre `_search_worker` (resultados correctos, cancelación por token), navegación circular, construcción de overlays, limpieza de estado y transferencia del término a censura.
- **`tests/test_lazy_slots.py`**: se añade `_search_overlays` a la tupla `_PAGE_LISTS` para garantizar que el nuevo overlay sigue el mismo invariante de virtualización que los demás.

## [0.1.26-Parte_1] - 2026-06-20

### Added
- **Voltear 180° (página actual y todas las páginas)**: dos nuevas opciones en el menú de página — «Voltear 180° (esta página)» y «Voltear 180° (todas las páginas)» — que complementan los botones de 90° existentes. Útiles como corrección manual rápida cuando el documento completo está invertido.
- **Corrección de orientación para PDFs con texto nativo**: el botón «Corregir orientación del escaneo» ahora también corrige documentos PDF digitales (no solo escaneos) cuyo contenido aparece invertido. La detección usa posiciones de bloques de texto proyectadas al espacio de pantalla (aplicando `/Rotate` manualmente), sin necesidad de modelo OCR: si ≥ 65 % de los bloques de texto caen en la mitad inferior de la pantalla la página se marca como invertida y se aplica una corrección de 180°. Cubre tanto páginas con `/Rotate 180` y contenido normal como páginas con contenido almacenado invertido en el stream.

### Changed
- **La detección automática de orientación ya no se ejecuta al abrir un PDF**: para evitar correcciones no solicitadas, `_auto_detect_orientation` dejó de llamarse en el constructor del visor. La corrección de orientación solo ocurre cuando el usuario presiona explícitamente «Corregir orientación del escaneo».
- **Eliminada la restricción que impedía corregir documentos con `/Rotate` previo**: el antiguo guard `any(page.rotation != 0)` hacía que `_auto_detect_orientation` y `_fix_orientation` saltaran el documento completo si alguna página ya tenía una rotación no nula, impidiendo corregir PDFs que venían con `/Rotate 180` incorrecto de fábrica.

## [0.1.25] - 2026-06-19

### Added
- **Barra de scroll vertical personalizada con auto-ocultado para zoom alto**: cuando el zoom hace que la página sea más ancha que el viewport, la barra de scroll vertical nativa quedaba dibujada en el borde derecho del contenido (fuera de pantalla), de modo que solo era accesible tras desplazarse horizontalmente hasta el final de la hoja. Ahora, al desbordar, se oculta la barra nativa y se muestra una **barra vertical personalizada (`_vbar`) anclada al borde derecho del viewport**, siempre visible y arrastrable desde cualquier punto. Imita a la nativa: thumb fino semitransparente, **auto-ocultado** tras inactividad (aparece al hacer scroll o al pasar el cursor y se desvanece con animación de opacidad) y **color más intenso** en hover/arrastre.

### Changed
- **Anclaje de las barras de scroll al viewport**: el scroll horizontal pasa a ser el contenedor exterior (`viewer_hscroll`, acotado al viewport por `expand=True`) y el vertical el interior, de modo que la **barra horizontal nativa queda anclada al fondo del viewport** (antes solo era accesible al final del documento). Se alterna automáticamente entre la barra vertical nativa (cuando la página cabe) y la personalizada (cuando desborda), sin mostrar nunca ambas a la vez.

### Tests
- **Regresión de barras de scroll** (`tests/test_scrollbar.py`, 15 casos): alternado nativa/personalizada según desbordamiento, geometría proporcional del thumb, arrastre (incluido clamp y guard de realimentación durante `scroll_to`), sincronización con el scroll real, auto-ocultado (con hover/arrastre que lo impiden) y estados de color.

## [0.1.24] - 2026-06-18

### Added
- **Visor responsivo al tamaño de la ventana**: al redimensionar la ventana de la aplicación, el visor recalcula automáticamente el ancho disponible — el scrollbar horizontal aparece cuando la página (al zoom actual) es más ancha que la ventana, y desaparece cuando cabe. El ajuste se aplica también al recuperar el foco sobre una pestaña que estuvo inactiva mientras la ventana fue redimensionada. Implementado suscribiendo `page_ref.on_resized` (`_on_window_resized`) al tomar el foco y desinscribiendo al perderlo o cerrar la pestaña.

### Fixed
- **`ValueError: document closed` al cambiar de modo de vista en documentos grandes**: race condition (TOCTOU) entre los hilos de timer/render y `close()` — `len(self.doc)` lanzaba excepción si el documento se cerraba entre la comprobación `_is_closed` y la llamada real. Se añadieron guardas `_is_closed` en la entrada de los métodos que corren en hilos de fondo y `try/except (ValueError, AttributeError)` en cada acceso a `len(self.doc)` en `_evict_outside_window`, `_update_nav_state`, `_prune_text_caches`, `_prune_render_cache`, `_prefetch_neighbors_preview` y `_prefetch_adjacent_pages`.
- **Parpadeo al cambiar entre modo de vista continua y página única/doble**: el orden de `update()` y `scroll_to()` estaba invertido, de modo que Flutter mostraba todas las filas visibles en offset 0 antes de ocultar las no activas. Ahora `update()` (que oculta las filas) se envía antes que `scroll_to()`. Además, la transición usa `duration=0` (instantánea) al cambiar de modo para evitar la animación de 250 ms desde el inicio del documento hasta la página destino.
- **Parpadeo al hacer zoom en modo de página única en documentos grandes**: `viewer_scroll.update()` enviaba ~2·N mutaciones de control para todos los placeholders de un PDF de N páginas, causando que Flutter renderizara estados intermedios visibles. Ahora se actualiza únicamente el slot visible de forma dirigida, y el flush completo de los placeholders ocultos se difiere 50 ms mediante un timer (`_flush_placeholder_dims`), eliminando el parpadeo perceptible.
- **El panel lateral (OCR/censura) no actualizaba el ancho del visor al abrirse/cerrarse**: `_toggle_sidebar` no llamaba a `_update_scroll_column_width`, dejando la columna de scroll con el ancho anterior hasta el siguiente cambio de zoom o navegación.
- **Variantes negrita/cursiva de anotaciones FreeText con acentos y ñ mal codificados**: las fuentes derivadas (ej. `Helvetica-Bold`) se creaban sin el diccionario `/Encoding WinAnsiEncoding`, haciendo que los caracteres especiales del español no se renderizaran correctamente en anotaciones FreeText con estilo negrita o cursiva. Ahora se parchea explícitamente el encoding al generar cada variante de fuente.

## [0.1.23] - 2026-06-17

### Added
- **Navegación por rueda del ratón en los modos de página única y doble**: al estar en vista de una/dos páginas (no continua), la rueda del ratón cambia de página en lugar de hacer scroll dentro de ella, con **pre-renderizado de las páginas adyacentes** para que el cambio sea instantáneo (sin esperar al render). Incluye una **confirmación al cambiar de página** para evitar saltos accidentales durante el desplazamiento.
- **Reordenamiento de páginas en la vista previa de Combinar PDFs**: se pueden **arrastrar las páginas** para reordenarlas en la previsualización, con opción de **restaurar el orden original**. El estado del orden vive en el modelo de `pdf_merge` y se refleja en la cuadrícula de previsualización.

### Changed
- **Vista previa de Combinar PDFs más fluida (carga perezosa de miniaturas)**: las miniaturas de la cuadrícula de previsualización se generan **de forma perezosa** (solo las visibles) y se **limita el número de páginas mostradas**, evitando congelamientos y consumo de memoria al previsualizar PDFs grandes.
- **Optimización de `EntryCard` y `PreviewGrid`**: se reescribieron ambos widgets para **reducir el parpadeo** durante la selección y el reordenamiento de páginas, reutilizando controles en vez de recrearlos.
- **Entorno de compilación actualizado a `windows-2022`**: el workflow de CI (`.github/workflows/build.yml`) pasa a `windows-2022` para mantener compatibilidad con **Flutter 3.29.2**.

### Fixed
- **Se garantiza la extensión `.pdf` al guardar desde el visor**: si el usuario escribe un nombre de archivo sin extensión (o con otra), al guardar se añade/normaliza automáticamente a `.pdf`.
- **Reconstrucción de propiedades de texto de anotaciones FreeText tras reabrir el documento**: al volver a abrir un PDF, las anotaciones FreeText recuperan sus propiedades de texto (fuente, tamaño, color, alineación) reconstruyéndolas desde la apariencia almacenada, de modo que vuelven a ser editables con su estilo correcto. Cubierto con pruebas en `tests/test_annotations.py`.

## [0.1.21] - 2026-06-11

### Added
- **Deduplicación OCR en PDFs híbridos**: se descartan coincidencias OCR solapadas que estén cubiertas por texto nativo en `_find_term_matches`.
- **Pruebas unitarias**: se añadieron tests que verifican el comportamiento de deduplicación de las detecciones OCR en PDFs híbridos.
- **Selección de texto mejorada**: mejoras para manejar páginas OCR, asegurando límites de palabras y saltos de línea correctos al reconstruir el texto seleccionado.
- **Optimización de overlays durante arrastre**: el sistema omite reconstruir las superposiciones mientras se arrastra si la selección no ha cambiado, reduciendo parpadeos y trabajo innecesario.

## [0.1.22] - 2026-06-14

### Added
- **Anotación de texto (insertar texto en el PDF)**: nueva herramienta «Insertar texto» en la barra de anotaciones que crea anotaciones **FreeText** de PyMuPDF — texto real (no imagen), seleccionable y editable. Se crea **arrastrando** una caja o con un **clic** (caja por defecto), lo que abre un editor con: contenido multilínea, **fuente** (Helvetica/Times/Courier con variantes negrita/cursiva — fuentes base PDF, sin incrustar archivos, con soporte de acentos y ñ), **tamaño**, **alineación** y **color** del texto. Se integra con todo el sistema de anotaciones existente: **deshacer/rehacer**, **mover/redimensionar/escalar/rotar**, **recolorear** (el color se aplica al texto) y **eliminar**. Para editar un texto ya creado: **doble clic** sobre él con el cursor, o el botón «Editar texto» (lápiz) del menú de selección. Funciona también en páginas rotadas.
- **Fuentes adicionales para el texto (FreeText)**: el editor ofrece ahora las **12 variantes** de las tres familias base PDF — Helvetica, Times y Courier (monoespaciada), cada una en **regular, negrita, cursiva y negrita-cursiva** (`FREETEXT_FONTS`). Siguen siendo fuentes base estándar (sin incrustar archivos, con soporte de acentos y ñ).
- **Leyendas de texto (plantillas reutilizables)**: nuevo botón en la barra de anotaciones que abre un **menú de inserción rápida** con tus textos pre-escritos para insertarlos como anotación FreeText con un clic, sin volver a teclearlos ni reconfigurarlos. Cada leyenda guarda su **estilo completo** (fuente, tamaño, color, alineación, borde) además del texto, así se inserta ya formateada y se puede modificar al colocarla. El menú rápido muestra las **más usadas** (ordenadas por nº de inserciones y, como desempate, por uso más reciente). Un gestor permite **crear, editar, buscar y eliminar** leyendas. Persisten entre sesiones en `~/.extraer_pdfs_legends.json` (mismo patrón singleton + JSON que los perfiles de censura).
- **Duplicar anotación**: copia una anotación seleccionada desplazada respecto al original, conservando **estilo, texto (FreeText) y rotación** (`duplicate_annot`). Reutiliza el mismo serializado de deshacer/rehacer (`_snapshot_annot` + `_translate_snapshot` + `_recreate_annot`), por lo que la copia entra en el historial como una acción más.

### Changed
- **Empaquetado más liviano (optimización del instalador, sin cambios de funcionalidad)**: se redujo el tamaño del bundle de Flet con cambios solo de configuración. (1) Se **eliminó `pywin32`** de las dependencias (~17 MB): no se importaba en ningún sitio — el único uso de Win32 (`GetCommandLineW` en `main._win32_cmdline_args`) va por `ctypes` y la impresión es sin pywin32. (2) Se **excluyen del bundle `flet_desktop` (~95 MB) y `flet_web` (~12 MB)**: el primero solo se usa en modo dev (`flet run`) — en la app empaquetada el Python corre embebido en el runner de Flutter (`is_embedded()=True`) y nunca se importa; el segundo solo lo usa el servidor web, no la app desktop. (3) Se activó la **compilación a `.pyc`** del código de la app y de los paquetes (`[tool.flet.compile]`), eliminando los `.py` fuente del bundle, y se **purgan `*.pyi` y suites de `tests/`** (`[tool.flet.cleanup]`). Las extensiones nativas y los datos de modelos OCR no se tocan.

## [0.1.20] - 2026-06-10

### Added
- **Modo oscuro en toda la aplicación**: el interruptor de **Configuración → Modo oscuro** (que cambia `page.theme_mode`) ahora repinta **toda** la UI, no solo Ajustes. Se migraron los colores fijos (hex) a **tokens de tema de Material** (`onSurface`, `onSurfaceVariant`, `surface`, `surfaceVariant`, `outlineVariant`, `outline`, `primary`/`primaryContainer`, `error`) en: Inicio, Seguridad, Combinar PDFs (+ widgets), Extraer (+ strings de log del engine), la **barra de pestañas** y el **visor completo** (`_viewer_defs`, `viewer`, y los mixins de render/OCR/censura/perfiles/impresión/agente). Los fondos pastel con identidad de color pasaron a tintes translúcidos (`ft.Colors.with_opacity`) del acento, y los mensajes de error/éxito a rojo/verde con fondo translúcido. **Se conservan deliberadamente** los colores que NO son "chrome": los colores reales escritos al PDF (anotaciones, paleta y relleno de censura), los overlays dibujados sobre la imagen de la página (selección, tiradores, *ghost*, tinta, cajas OCR), el "papel" blanco de la página y el **modo noche** del visor (independiente del tema de la app).
- **Botón «+» en la barra de pestañas para abrir un PDF en una pestaña nueva**: como en un editor. Tiene comportamiento **híbrido** según el espacio: mientras las pestañas caben sin scroll, el «+» aparece como una mini-pestaña **pegada a la derecha de la última**; cuando hay tantas que la barra hace scroll, se oculta esa variante y aparece un «+» **fijo** al final de la barra, para poder abrir otro PDF sin recorrer toda la fila. Ambas variantes llaman al selector de archivos (misma acción que «Abrir PDF»).

### Changed
- **Barra superior eliminada: marca y acciones integradas en la barra de pestañas**: se quitó el *navbar* azul marino propio. Ahora el nombre/ícono de la app («Extraer PDFs») quedan **fijos a la izquierda de las pestañas**, junto a un botón de **menú «☰»** desplegable que agrupa las acciones que antes estaban en la barra superior (Abrir PDF, Extraer texto, Combinar PDFs, Seguridad y Configuración). `DocumentManagerUI` expone `set_leading()` para inyectar ese widget desde `main`, donde viven los callbacks. Resultado: una sola barra, más limpia, y todo se maneja desde ahí.
- **Tab de Seguridad responsivo y con scroll**: el contenido de la pestaña de Seguridad (Desbloquear/Proteger) se adapta al tamaño de la ventana — las dos columnas se **apilan** en pantallas estrechas (`ft.ResponsiveRow`) y el panel hace **scroll vertical** cuando la ventana es baja, de modo que la sección de **permisos** ya no queda cortada e inalcanzable.
- **Agente IA oculto temporalmente (en pulido)**: se añadió un *feature flag* `AGENT_ENABLED` (en `_viewer_defs.py`, hoy `False`) que oculta la **pestaña «Agente IA»** del panel lateral y el **botón del agente** en la barra de herramientas, de modo que no hay forma de invocarlo desde la UI mientras se perfecciona. El código del agente queda **intacto**: reactivarlo es poner el flag en `True`. Motivo principal: el agente envía contenido del PDF a un LLM externo (Gemini/OpenAI), algo a revisar con cuidado en una app que también censura datos sensibles. (Ya era opt-in —requería API key— y no era la vista por defecto.)
- **Censura — búsqueda siempre por palabra completa**: un término coincide **solo como palabra entera** — buscar «la» ya **no** coincide dentro de «tabla» o «regla». Es el comportamiento esperable al censurar términos concretos y elimina de raíz la explosión de coincidencias con palabras comunes. PyMuPDF no tiene un flag nativo de palabra completa (`search_for` siempre hace matching de subcadena), así que se implementa matcheando contra los **tokens** de `get_text("words")` por igualdad (con paridad en la búsqueda OCR vía límites `\b`). Se siguen pudiendo buscar **frases** (matchea palabras consecutivas en orden, tolerando la puntuación). No es configurable: la búsqueda por subcadena se eliminó. Verificado: en «la tabla de la casa regla», la subcadena daba 4 coincidencias y la palabra completa da 2.
- **Censura — búsqueda insensible a acentos**: los términos se comparan plegando tildes y diéresis a la vocal base, así que «COMITÉ» coincide con «COMITE» y «Pública» con «Publica» (es habitual escribirlos sin acento). La **ñ/Ñ se preserva** a propósito: es una letra propia del español, no una «n con tilde», así que «año» ≠ «ano». Aplica tanto al texto nativo del PDF como a la búsqueda sobre OCR (tabla de plegado 1:1, así las posiciones de caracteres en OCR no se desfasan).

### Fixed
- **«Abrir con» mostraba el ícono genérico de Windows en vez del de la app**: el handler de «Abrir con» es `launcher.exe` (puente IPC), que se compilaba desde `launcher.c` **sin recurso de ícono**, así que Windows no tenía ícono embebido que mostrar y caía en el genérico. Se añadió `launcher/launcher.rc` (`1 ICON "app.ico"`) y un `launcher/app.ico` multi-resolución (16–256 px) generado desde `src/assets/icon.png`; `build.ps1` y el workflow de CI ahora compilan el recurso con **windres** y lo enlazan al `launcher.exe`. Si `windres` no estuviera disponible, el launcher se compila sin ícono (no se aborta el build por algo cosmético). Nota: tras instalar la nueva versión, Windows puede tardar en refrescar su caché de íconos.
- **Censura — congelamiento al buscar palabras muy comunes («de», «la», «las»…)**: la búsqueda se trababa por dos motivos, ya corregidos. (1) `_find_term_matches` llamaba a `page.get_textbox(r)` (código nativo) **por cada coincidencia** para una etiqueta que **nunca se usa** (ni `_apply_redaction` ni la vista previa la leen) — con una palabra común eran miles de llamadas desperdiciadas; ahora se guarda el término directamente. (2) Se añadió un **cortacircuitos** (`_REDACT_MAX_MATCHES = 1000`): al alcanzar el tope se corta el barrido y, en la ruta interactiva, se avisa al usuario que refine el término (las rutas de lote cortan en silencio). Combinado con la búsqueda por palabra completa (siempre activa), buscar conectores comunes deja de saturar el hilo de UI.

### Changed
- **Visor — optimizaciones de eficiencia en caminos calientes (sin cambio de comportamiento)**: cuatro mejoras que reducen el *coste*, no la salida (verificadas con tests en verde y equivalencia exacta de resultados). El trabajo pesado ya corre en C nativo dentro de PyMuPDF/onnxruntime; estas optimizaciones atacan el pegamento Python a su alrededor (ver `docs/visor-pdf.md` §12). (1) **`_get_page_words`**: el bucle Python que arma los miles de caracteres del `rawdict` ahora corre **fuera del `_doc_lock`** (la extracción nativa sigue dentro) — antes seleccionar texto en una página densa retenía el mismo lock que usan los workers de render y **bloqueaba el render de las páginas vecinas**. (2) **`_sort_words_column_aware`**: las claves del orden de lectura column-aware se **precomputan una vez por palabra** en vez de recomputar la multiplicación de matriz 2–3 veces por palabra en el `key` del sort → +24 % en páginas normales y **+211 %** en páginas rotadas, con salida byte-idéntica. (3) **`_point_has_text`** (cursor de hover): el barrido **O(W) lineal** sobre todas las palabras de la página en *cada* movimiento del ratón se reemplaza por un **índice de bandas en Y O(k)** (cada palabra indexada en todas las bandas que abarca → prueba exacta) → de **~16 ms a ~0.24 ms por hover (66.8×)** en una página de 2635 palabras, con 0 discrepancias. (4) **Búsqueda de censura**: cargar un perfil con N términos (o el lote del agente IA) re-extraía el texto de **todas** las páginas **por cada término** (`N × P` `get_text`); ahora un **caché de texto local al lote** (efímero, sin riesgo de quedar obsoleto) extrae cada página **una sola vez** (`P`) → cargar un perfil de 20 términos sobre 60 páginas baja de **~5.3 s a ~0.3 s (18.7×)**. Con `text_cache=None` (añadir un término a mano) el comportamiento es idéntico al anterior.

## [0.1.19] - 2026-06-09

### Added
- **Mover una anotación de una página a otra arrastrando**: con la herramienta de cursor, al arrastrar una anotación seleccionada (cuadrado, círculo, línea, flecha, tinta) más allá de los límites de su página, ahora **cambia de página** y se suelta en la de destino, en la posición del cursor. El arrastre de "mover" pasó a ser **absoluto** (offset puntero→caja) en vez de incremental, para que el salto de coordenadas al cruzar de página no descuadre la posición; el *ghost* de la forma se previsualiza en la página destino mientras se arrastra. La escritura al documento ocurre **una sola vez al soltar**: la anotación se recrea en destino (vía snapshot/recreate, `move_annot_to_page`) y solo entonces se borra del origen, de modo que un fallo no la pierde. Redimensionar (tiradores) sigue acotado a la página de origen.

### Changed
- **Vista previa de impresión tipo visor con scroll**: el panel de vista previa del diálogo de impresión pasa de una lista compacta (miniatura pequeña + texto "Página/Orden") a una **columna scrollable de "hojas" grandes centradas**, como un visor por el que se desplaza página a página. Cada hoja usa `CONTAIN` sobre fondo blanco papel → la página se ve **completa y con su proporción real** (antes `COVER` recortaba el contenido y deformaba las páginas apaisadas), con sombra de papel y un rótulo "Página N" debajo. Se quitó la etiqueta "Orden" (redundante: las páginas siempre van en orden ascendente). El diálogo es algo más grande y la caché de miniaturas de impresión (antes sin acotar) **se libera al cerrar** para no dejar PNG en RAM tras imprimir un PDF grande.
- **Combinar PDF: miniaturas más eficientes (menos aperturas de PDF y sin bloquear la UI)**: (1) el renderizado de miniaturas ahora es **por lotes** — `render_thumbnails_batch` abre el PDF **una sola vez** para todas las páginas pendientes, en vez de reabrir y reparsear el documento por cada página (antes, mostrar las miniaturas de un PDF de N páginas hacía N `fitz.open`). (2) Las celdas de la lista de chips y de la cuadrícula de previsualización pasan a **solo-cache** (`peek`, nunca renderizan al construirse): el render lo hace el worker en segundo plano (`warm_many`) y al terminar refresca, así que reconstruir la UI ya no dispara renders síncronos en el hilo de Flet (que reabrían el PDF por página y lo congelaban con muchas páginas). El visor a pantalla completa (lightbox) mantiene el render bajo demanda de una página.
- **Previsualización de dibujo de formas más fiel y fluida**: al dibujar un **círculo/elipse** o un **rectángulo**, la previsualización en vivo ahora muestra el **contorno de la forma real** (elipse inscrita / contorno del rectángulo) en el canvas de la página, en lugar de un `Container` rectangular relleno — antes un círculo se veía como un cuadrado hasta soltar el ratón. El contorno coincide con el resultado final (las formas se crean solo con trazo, sin relleno) y usa el color de trazo de la herramienta. Unifica la previsualización con la de línea/flecha/tinta. Además, el **trazo a mano alzada (tinta)** descarta micro-movimientos (< 2 px en pantalla) antes de añadir cada punto, reduciendo la reserialización del canvas por frame para un trazo más fluido (el trazo final ya se simplifica con RDP, así que no hay pérdida perceptible).
- **Tiradores de punto medio en la caja de selección**: además de las 4 esquinas (que redimensionan ambos ejes), la caja muestra ahora un tirador en el **punto medio de cada lado** que redimensiona **un solo eje** — estirar solo arriba/abajo (más alto/bajo) o solo izquierda/derecha (más ancho de un lado u otro), sin alterar la dimensión perpendicular. Aplica a todas las formas redimensionables (cuadrado, círculo, línea, flecha, tinta); las anotaciones de marcado de texto siguen sin tiradores. La detección prioriza las esquinas sobre los puntos medios en cajas muy pequeñas.
- **La caja de selección representa la forma y ya no "pierde" la figura al moverla**: al seleccionar un **círculo** o **rectángulo**, el overlay dibuja ahora un *ghost* con el **contorno real** de la figura (elipse/rectángulo, en su color de trazo) dentro de la caja, y el marco rectangular de tiradores se atenúa (1 px claro) para que la forma sea el elemento dominante (antes la caja era un cuadrado aun para un círculo). Como el *ghost* se redibuja en cada refresco del overlay, **sigue a la figura al mover/redimensionar** — antes, durante el arrastre se ocultaba la anotación real y solo se desplazaba la caja vacía, dando la sensación de que la figura desaparecía. Coste mínimo: una sola forma de canvas por refresco. (Línea/flecha/tinta conservan el marco rectangular por ahora.)

### Fixed
- **"Abrir con" abría una ventana en blanco (de verdad esta vez)**: el arreglo de 0.1.16 (`GetCommandLineW`) solo funciona en desarrollo. En el **exe empaquetado** por `flet build windows`, pasar CUALQUIER argumento (ni la ruta posicional ni `--dart-entrypoint-args`) impide que el runner de Flutter arranque el backend de Python: queda una ventana de Flutter en blanco y el workaround de `GetCommandLineW` nunca llega a ejecutarse. Verificado por el log diagnóstico: con argumento, Python no escribe ni la línea `LAUNCH`. Lo que sí funciona es lanzar el exe **sin argumentos** con la ruta en la variable de entorno `EXTRAR_PDF_PATH`. Solución: un pequeño **`launcher.exe`** nativo (C/Win32, `launcher/launcher.c`) al que ahora apunta el registro de "Abrir con". El launcher recibe la ruta sin problema (es un exe normal) y (1) la reenvía a la instancia abierta por el socket IPC `127.0.0.1:57423` —mismo protocolo `u32`+JSON UTF-8, sin parpadeo de ventana— o (2) si no hay instancia, lanza `extraer_pdfs.exe` con `EXTRAR_PDF_PATH`. El instalador ahora compila el launcher (`build.ps1`), lo registra como handler del ProgID, le pone `FriendlyAppName`/`SupportedTypes` y oculta el exe crudo de "Abrir con" (`NoOpenWith`) para que nadie elija la variante que se queda en blanco.

## [0.1.18] - 2026-06-09

### Added
- **Rehacer anotaciones (Ctrl+Y / Ctrl+Shift+Z)**: complementa a Deshacer. Al deshacer una anotación, `AnnotationManager` guarda una instantánea de su geometría y estilo (`_snapshot_annot`) en una pila de rehacer; rehacer la recrea con `_recreate_annot`. La pila se invalida al crear una anotación nueva (`_push_history` la limpia), igual que un editor de texto. Nuevo botón **Rehacer** en la barra junto a Deshacer. Soporta resaltado/subrayado/tachado/garabato (quads), rectángulo/elipse (rect), línea (con extremos) y tinta (trazos).
- **Rotar 90° a la izquierda (antihoraria)**: `_rotate` acepta ahora un `delta` (±90) y `_rotate_ccw` rota en sentido antihorario. Ambas direcciones están en el menú «Más opciones».
- **Eliminar anotación seleccionada con la tecla Supr (Delete)**: además del menú contextual.

### Changed
- **Barra de herramientas del visor reorganizada**: el menú «Más opciones» (⋮) pasa a la izquierda y agrupa las acciones poco frecuentes (guardar, imprimir, rotar en ambos sentidos, corregir orientación, insertar/duplicar/eliminar/mover página, cerrar pestaña). Los modos de vista (continuo/simple/doble) quedan en un grupo segmentado al centro. El botón del panel lateral se mueve al extremo derecho. La barra de anotaciones pega el menú de color junto a las herramientas en vez de empujarlo al borde.

## [0.1.17] - 2026-06-08

### Fixed
- **Censura y cajas OCR transpuestas en páginas rotadas (`/Rotate` 90/180/270, típico en escaneos)**: la imagen se mostraba derecha, pero al aplicar la censura el recuadro aparecía girado 90° (p. ej. una barra vertical a la izquierda en vez de horizontal arriba). Causa: las detecciones OCR y la vista previa viven en espacio de **pantalla** (el render respeta `/Rotate`), mientras que `add_redact_annot` escribe en espacio **sin rotar**. Ahora la censura se des-rota con `page.derotation_matrix` al aplicarse, y los resultados de texto nativo (`search_for`) se llevan a espacio de pantalla al recolectarse, de modo que vista previa y resultado coinciden en las 4 orientaciones.
- **OCR no cubría toda la página rotada**: `get_image_info().bbox` (sin rotar) se intersectaba con `page.rect` (rotado), recortando la región a un cuadrado y dejando sin OCR la parte inferior. Ahora el bbox se transforma a espacio de pantalla antes del recorte.
- **Selección de texto desalineada en páginas rotadas**: los caracteres nativos (`rawdict`) y los bloques (triple-toque) se mezclaban con las detecciones OCR en espacios distintos. Ahora todo se unifica en espacio de pantalla (overlay, hit-test contra el clic, orden de lectura) y el markup resultante se des-rota al escribirse.
- **Herramientas de dibujo y edición de anotaciones transpuestas en páginas rotadas**: dibujar (resaltado/rect/círculo/línea/flecha/tinta), seleccionar, mover y redimensionar quedaban girados. Se centralizó la conversión en la frontera de `AnnotationManager` (helpers `_to_page_rect`/`_to_screen_rect`/`_to_page_delta`): las entradas de pantalla se des-rotan antes de las APIs de PyMuPDF y la geometría devuelta para el overlay se rota a pantalla. El caso `rotation == 0` no cambia (las matrices son la identidad).
- **El botón «Rotar 90°» giraba la hoja pero no el contenido**: la ruta rápida de re-maquetado reutiliza los controles y no limpiaba la caché de render, así que tras rotar se volvía a mostrar el PNG cacheado SIN rotar dentro del contenedor ya girado (la hoja cambiaba de dimensiones pero el contenido se veía igual/aplastado). Ahora `_rotate` invalida la caché de render de la página y descarta sus cachés de texto/OCR (coordenadas obsoletas); el contenido se rota visualmente y, si había OCR, se limpia para re-ejecutarlo en la nueva orientación.
- **Selección de texto «en bandas» raras en páginas rotadas**: el barrido de selección asume renglones horizontales; en una página rotada el texto puede verse vertical en pantalla y se agrupaban caracteres de distintas columnas en bandas. Ahora el **orden de lectura, el barrido y la agrupación de líneas** se calculan en el marco donde el texto es horizontal y el resaltado se dibuja transformado a pantalla (los rects almacenados siguen en pantalla). El marco depende de la **fuente**: el texto **nativo** es horizontal en el espacio SIN rotar (p. ej. una hoja nativa que el usuario rotó 90°), mientras que las detecciones **OCR** son horizontales en pantalla (el OCR corre sobre la imagen ya derecha, p. ej. un escaneo con `/Rotate 270` que se ve recto). `_reading_frames(pn)` elige el marco según si la página tiene OCR; identidad si `rotation == 0`.
- **Resaltar/Subrayar/Tachar producían bandas / subrayado en el borde equivocado en escaneos rotados con OCR**: (1) el markup fusionaba los rects por renglón (`_line_merged_rects`) *después* de des-rotar, pero en ese espacio el texto OCR queda de lado → la fusión agrupaba mal → bandas. (2) además se pasaban **rects** des-rotados a `add_*_annot`, perdiendo la orientación del texto, así que el subrayado/tachado caía en el borde equivocado (líneas verticales al lado del texto). Ahora la fusión se hace en el marco de lectura correcto (pantalla para OCR, sin rotar para nativo) y se pasan **quads orientados** (`rect.quad * matriz`, que conservan las 4 esquinas) al espacio sin rotar de la página → el subrayado queda debajo del texto y el tachado por el medio (`_text_sel_apply` + `apply_text_tool(rects_are_final=True)`).

- **Texto OCR copiado salía sin espacios entre palabras**: la selección parte cada detección OCR en caracteres, dejando huecos de 0 px dentro de la palabra; pero las cajas de palabras OCR adyacentes se tocan o solapan (hueco ~0), así que el heurístico que infiere espacios por hueco no las separaba → al copiar salía todo junto. Ahora cada carácter lleva una marca `word_start` (primer carácter de cada detección) y la reconstrucción inserta el espacio en esa frontera. El texto nativo no la usa: sus huecos son reales y se infieren como antes.

### Added
- **Corrección automática de orientación para escaneos sin `/Rotate`**: nuevo botón en el visor («Corregir orientación del escaneo») que detecta cuántos grados está girado el contenido — usando los modelos OCR ya incluidos, sin descargas — y aplica `page.set_rotation` a todas las páginas para que se muestren derechas. No se guarda hasta que el usuario guarde el PDF.

## [0.1.16] - 2026-06-02

### Changed
- **Liberación del modelo OCR por inactividad en el extractor**: la pestaña de extracción ahora descarga el modelo OCR (varios cientos de MB de RAM) ~12 s después de terminar una búsqueda, replicando el patrón de timer del visor. Antes el modelo quedaba cargado en memoria durante toda la sesión una vez usado. El timer se cancela al iniciar/reanudar una extracción (para no descargar el modelo a mitad del trabajo) y se reprograma al finalizar; la siguiente extracción recarga el modelo de forma perezosa.
- **"Abrir con" abría ventana en blanco en Windows**: Flet 0.28 resetea `sys.argv` a `['']` en los builds empaquetados, perdiendo la ruta del PDF que Windows pasa al proceso. Ahora en Windows se lee la línea de comandos real del proceso vía `GetCommandLineW`/`CommandLineToArgvW` (Win32), que conserva el argumento intacto a nivel del SO. El comando de registro vuelve al formato estándar `"extraer_pdfs.exe" "%1"` (sin launcher externo). El flujo funciona tanto si la app ya está corriendo (instancia secundaria reenvía por IPC) como si no (instancia primaria abre el PDF directamente).

### Fixed
- **`ZeroDivisionError: division by zero` durante el OCR del extractor**: algunos PDFs reportan *bounding boxes* de imágenes que caen (total o parcialmente) fuera del área de la página; al recortarlas, PyMuPDF generaba un *pixmap* de 0 px en una dimensión y OnnxTR fallaba al calcular la relación de aspecto (`h / w`). Ahora las regiones se recortan al área de la página y se descartan las imágenes degeneradas (0 px) antes de la inferencia.
- **Registro de cierre de ventana en el log de diagnóstico**: se añade la línea `CLOSE | window closed by user` al cerrar la aplicación.
- **Logs de diagnóstico ampliados**: se registran casos que antes fallaban en silencio: contraseña requerida o incorrecta al abrir un PDF, errores genéricos de apertura (PDF corrupto, permisos, etc.), errores de comunicación IPC entre instancias, resultado del reenvío IPC desde la instancia secundaria, y fallos al traer la ventana al frente.

## [0.1.15] - 2026-05-31

### Changed
- **Visor escalable a documentos de cientos de páginas (virtualización del árbol de controles)**: cada página arranca como un *placeholder* liviano y su árbol pesado de controles (imagen, overlays de selección/anotación/OCR/censura, menús y `GestureDetector`) se construye bajo demanda al entrar en la ventana visible y se libera al alejarse. Antes se construían ~50 controles × N páginas al abrir el PDF (~40.000 para 800 páginas) → la carga se congelaba y la RAM se disparaba. Ahora abrir un PDF de 800 páginas es fluido y la RAM queda acotada a una ventana.
- **Selección de texto y arrastre de anotaciones fluidos en PDFs grandes**: la conversión de coordenadas viewport↔página (`_get_global_y` / `_get_page_and_local_y`) pasó de un barrido lineal O(N) por evento de arrastre a O(1)/O(log N) usando los offsets acumulados ya cacheados. Antes, seleccionar texto en la página 700 de 800 se sentía lento.
- **Scroll rápido sin hojas en blanco**: durante un *fling* rápido ahora se renderiza una vista previa de baja resolución (LOD) en vez de dejar la página en blanco; al detenerse se sube a calidad completa con *swap* sin parpadeo. El retardo de render tras detener el scroll bajó de 0.2 s a 0.1 s.
- **Atajos de zoom al estilo visor**: el zoom se activa con **Ctrl + `+`/`=` (acercar), `-` (alejar) y `0` (100%)** — una vez por pulsación, sin repetirse mientras se mantiene la tecla. Las teclas `+`/`-` a secas ya no hacen zoom (evita disparos accidentales). Nota: el zoom con **Ctrl+rueda** no es soportable de forma fiable en esta versión de Flet (el evento de scroll no incluye el modificador Ctrl y mantener solo Ctrl no emite evento de teclado), por lo que la rueda siempre hace scroll.

### Fixed
- **El visor perdía la página al cambiar de pestaña**: al volver a un PDF (desde otra pestaña, inicio, etc.) el scroll saltaba al inicio en vez de mantener la hoja en la que estabas. Ahora `on_focus` restaura la posición exacta de scroll.
- **`AttributeError: 'NoneType'` en selección de texto / panel OCR**: caminos de la GUI que recorrían las listas por página no toleraban los *slots* no construidos (placeholders) introducidos por la virtualización.
- **Ctrl+A / Ctrl+Z disparaban el zoom**: tras un atajo Ctrl+letra, un scroll inmediato con la rueda hacía zoom por error (Flet no emite *keyup*, así que el estado de Ctrl quedaba "pegado" durante ~1 s). Ahora cualquier atajo Ctrl+letra desarma el zoom-rueda explícitamente.

## [0.1.13] - 2026-05-21

### Changed
- **Módulo de agente IA refactorizado**: `_redact_agent_mixin.py` (~2100 líneas) se dividió en tres módulos independientes: `_redact_mixin.py` (búsqueda, términos, vista previa y aplicación de censura), `_profiles_mixin.py` (diálogos de gestión de perfiles de censura) y `_agent_mixin.py` (panel de chat y acciones rápidas del agente IA).

## [0.1.12] - 2026-05-21

### Added
- **Atajos de teclado completos en el visor**: Ctrl+Z (deshacer), Ctrl+A (seleccionar todo el texto), Ctrl+S (guardar), Ctrl+P (imprimir), Ctrl+C (copiar selección), Ctrl+O (abrir archivo), Ctrl+Inicio/Fin (ir a primera/última página), Escape (deseleccionar), Inicio/Fin, flechas, Re Pág/Av Pág, `+`/`-` (zoom), `W` (ajustar ancho), `F` (ajustar página).

### Changed
- **Vista previa de impresión rediseñada**: Las páginas ahora se muestran como una lista vertical desplazable (estilo filmstrip) con miniatura a la izquierda e información de página a la derecha, en lugar de una cuadrícula envuelta.
- **Apertura de archivos recientes más rápida**: Los módulos `pdf_viewer` y `pdf_security` se pre-cargan en segundo plano al iniciar la app, eliminando el retardo en el primer clic.

### Fixed
- **Doble apertura de archivos recientes**: Se agregó un guard `_opening_now` que previene abrir el mismo PDF dos veces si el usuario hace clic rápidamente o doble clic.
- **Ctrl+Scroll no se desactiva**: El modo zoom con Ctrl+Scroll ya no queda "pegado" después de soltar Ctrl. Ahora expira automáticamente en 1 segundo, restaurando el scroll normal sin necesidad de presionar otra tecla.

## [0.1.11] - 2026-05-20

### Changed
- **Manejo de instancia única en Windows mejorado**: La ventana se oculta antes de que Flutter la muestre al usuario, eliminando el parpadeo de ventana huérfana cuando la app ya está en ejecución.
- **IPC y conexión TCP optimizados**: Mejoras en el manejo de rutas iniciales y la conexión TCP en Windows para mayor fiabilidad al abrir PDFs con "Abrir con".

### Fixed
- Error de tipo en la firma de `_close_viewer_tab`.

## [0.1.10] - 2026-05-19

### Fixed
- Correcciones en el manejo de "Abrir con" y empaquetado en Windows.
- Mejoras en la compatibilidad de rutas y en la inicialización del IPC al usar `flet build`.

## [0.1.9] - 2026-05-19

### Changed
- **Eliminación de dependencias críticas**: Se removieron por completo los módulos de `pywin32` para solucionar conflictos en el empaquetado con `flet build windows` y garantizar la compatibilidad multiplataforma en Linux y macOS.
- **Rediseño de Instancia Única (IPC)**: Se migró la lógica en `main.py` hacia una solución nativa basada en sockets TCP locales combinados con un archivo de bloqueo (*lockfile*).
- **Módulo de Impresión Portátil**: Se reestructuró la lógica de impresión utilizando utilidades nativas de cada sistema operativo (PowerShell en Windows, y CUPS en Linux y macOS) en lugar de llamadas a la API de Windows.

## [0.1.8] - 2026-05-18

### Changed
- Se actualizaron los imports de pywin32 a nivel explícito para garantizar que flet build los detecte correctamente.
- Se movieron imports de win32print, win32ui, win32con desde imports dinámicos a explícitos en _print_mixin.py.

## [0.1.8] - 2026-05-18

### Changed
- Se publicó una nueva versión de release con la configuración de build ya alineada.

## [0.1.7] - 2026-05-18

### Changed
- Se agregó `pywin32` al bundle de Windows para que la detección de impresoras e IPC funcionen en producción.
- Se alineó la versión del instalador y del paquete con el release 0.1.7.

## [0.1.6] - 2026-05-18

### Added
- Notificaciones visuales de estado y errores para operaciones de impresión en el visor.
- Guardado explícito desde la app para impresoras PDF virtuales (por ejemplo "Microsoft Print to PDF").

### Changed
- Flujo de impresión mejorado: la app usa `FilePicker` para impresoras interactivas y evita bloquear la UI.
- Integración de impresión en Windows más robusta (soporte GDI directo cuando está disponible).

### Fixed
- Correcciones en el manejo del `FilePicker` para que los diálogos se muestren correctamente.

## [0.1.5] - 2026-05-15

### Added
- Apertura de PDFs desde el sistema operativo con soporte para "Abrir con" y reenvío a la ventana ya abierta.
- Comportamiento de instancia única para evitar que se abra otra ventana al lanzar un PDF cuando la app ya está en ejecución.
 - Mejoras en la selección de texto y en las herramientas de anotación: subrayado y tachado más precisos y fiables.

- Reanudación de extracción con PDFs protegidos en secuencias de múltiples archivos.

### Changed
 - Mejoras visuales en el visor: renderizado y estilos de anotaciones actualizados para mayor legibilidad.
- La extracción y la combinación de PDFs respetan mejor los documentos protegidos y mantienen la navegación en pestañas existentes.
- El instalador Inno Setup registra la asociación de `.pdf` para que la app aparezca como opción en "Abrir con".

### Fixed
- Corrección del flujo al abrir PDFs protegidos desde la integración del sistema operativo.
- Ajustes para continuar la extracción cuando hay más de un PDF protegido en el lote.

## [0.1.4] - 2026-05-14

### Changed
- Ajustes en seguridad de PDFs: ahora se utiliza `doc.save(..., encryption=...)` para crear PDFs protegidos, mejor compatibilidad con PyMuPDF.
- La pestaña `Seguridad` muestra los permisos reales del documento después de desbloquear.
- `remove_protection` ahora genera una copia sin cifrado de forma segura.

### Fixed
- Correcciones menores en la gestión de visibilidad de la UI para mostrar información de seguridad.

