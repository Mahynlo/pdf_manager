# Crear PDF con código

Pestaña **Crear PDF** (`app/ui/src/tools/create`, ruta `/crear` en el navegador): el usuario escribe el
documento como una definición de [pdfmake](https://pdfmake.github.io/docs/), o lo arma con el panel
**Diseño** sin escribir código, y lo ve mientras tanto.
«Abrir en el visor» lo abre como documento nuevo, sin archivo (`viewer.create`, el mismo de
[Imágenes a PDF](imagenes-pdf.md)): allí se guarda con «Guardar como».

Todo pasa en la ventana, igual en el escritorio y en el navegador: Python no interviene hasta abrirlo
en el visor, salvo para abrir y guardar el código como archivo (ver «El código como archivo»). La guía para el usuario es `src/assets/ayuda/06_CREAR PDF CON CODIGO.md`.

## Estado: beta

La herramienta está **en beta**: funciona y pasa las e2e (`tests/e2e/crear_pdf_*`), pero le falta uso
real. Lo marca `beta: true` en su entrada de [`shell/tools.ts`](../../app/ui/src/shell/tools.ts), que
pone la etiqueta «Beta» ([`BetaBadge.svelte`](../../app/ui/src/lib/components/BetaBadge.svelte), con
su explicación al pasar el ratón; textos en `t.shell.beta`) en la tarjeta de Inicio, en el menú de la
marca y en la cabecera de la herramienta. Para quitarla basta con borrar `beta: true`, y actualizar
esta sección, el README («Qué está en fase de pruebas») y la guía de Ayuda.

Antes de quitarla conviene probar con uso real:

- abrir y guardar el `.json5` con los diálogos de Windows (no se automatizan en las e2e);
- documentos largos (la vista previa muestra 30 páginas) e imágenes grandes;
- el panel Diseño con documentos escritos a mano (estructuras que el panel no conoce);
- la ventana estrecha y el móvil (versión web);
- el PDF resultante abierto en otro lector.

Pendiente de decidir o hacer: elegir un bloque haciendo clic en la vista previa, fuentes propias,
incrustar el código en el PDF para volver a editarlo.

## El código: JSON5, nunca JavaScript

pdfmake recibe un objeto de JavaScript, y algunas partes pueden ser funciones (el encabezado o el pie
según la página, `pageBreakBefore`, diseños de tabla). Aquí el código es **JSON5** (solo datos, con
comentarios, comillas simples y claves sin comillas) y **nunca se ejecuta**:

- la CSP de la app no deja `eval` ni `new Function`, y así sigue ([seguridad.md](seguridad.md));
- lo que en pdfmake necesitaría una función se escribe con marcas: `{page}` y `{pages}` en `header` o
  `footer` se convierten en la función que pone el número de página y el total
  (`definition.ts`, `perPage`).

Admitir JavaScript queda para más adelante; haría falta ejecutarlo aislado (un iframe con su propia
página y su propia CSP), no en la ventana.

## Cómo está hecho

```
editor (CodeMirror)  ──400 ms sin escribir──▶  Builder  ──▶  build.worker.ts (pdfmake)
                                                  │                   │
                         vista previa ◀── preview.ts (PDFium) ◀── PDF  │
                         error en su línea ◀───────────── problema ◀──┘
```

| Archivo | Qué hace |
|---|---|
| `Create.svelte` | La pestaña: barra (selector Código / Diseño, menú Archivo, plantillas, insertar imagen, referencia, abrir en el visor); en Código, el editor y la vista previa con un separador entre ellos; en Diseño, el panel (que lleva la vista previa en medio). En una ventana estrecha, pestañas Código / Diseño / Vista previa. Guarda el código en `localStorage` (`create-pdf-code`), su archivo (`create-pdf-file`) y la última vista (`create-pdf-view`). Si cambia mucho el ancho de la vista previa, redibuja las páginas |
| `editor.ts` | CodeMirror 6: números de línea, plegado, deshacer, buscar (`Ctrl+F`), llaves automáticas, sugerencias de las propiedades de pdfmake (con su explicación, del catálogo `t.create.keys`) y la marca del error. Las imágenes incrustadas (`data:image/…`) se ven como una etiqueta y el cursor las salta enteras |
| `json5.ts` | El lenguaje JSON5 para CodeMirror: un tokenizador (`StreamLanguage`) que colorea claves, textos, números y comentarios, sangra según las llaves abiertas y pliega cada `{` o `[`. El modo de JavaScript no sirve: toma el `{` del principio por un bloque y colorea mal las claves |
| `definition.ts` | Del código a la definición de pdfmake (`parseDefinition`): el error de sintaxis con línea y columna, una lista o un texto sueltos como contenido, las marcas de página y el rechazo de direcciones de internet. Sin dependencias de la ventana: lo prueba `tests/test_create_pdf.py` con Node |
| `build.worker.ts` | pdfmake en un worker: escribir no se traba con un documento largo. Registra las fuentes y prohíbe descargar nada (`setUrlAccessPolicy(() => false)`) |
| `builder.ts` | Pide el PDF al worker. Solo vale el último pedido; si uno tarda más de 30 s, para el worker y empieza otro |
| `preview.ts` | Dibuja las primeras 30 páginas con el motor PDFium de la app (`lib/engine.ts`, el mismo del visor) como imágenes WebP |
| `templates.ts` | El documento en blanco (`blank`) y las plantillas (primeros pasos, carta, factura, informe con índice), escritas como JSON5 legible (`toJson5`). Sus textos están en el catálogo de cada idioma (`t.create.templates`) |
| `Design.svelte` | El panel Diseño: la estructura (página y bloques), Añadir / Subir / Bajar / Duplicar / Eliminar, la vista previa en medio y las propiedades del elegido, en secciones plegables (`Section.svelte`). Ver «El panel Diseño» |
| `Splitter.svelte`, `layout.ts` | Los separadores que cambian el tamaño de los paneles (ratón, flechas del teclado; doble clic vuelve al de siempre) y lo que se recuerda: los tamaños (`create-pdf-sizes`) y las secciones plegadas (`create-pdf-sections`) |
| `source.ts` | Un lector de JSON5 propio que guarda la posición de cada valor en el texto (`parseSource`), y `toJson5` para escribir valores |
| `edits.ts` | Las ediciones pequeñas del código: poner o quitar una clave, insertar, quitar o cambiar de sitio un elemento de una lista. Devuelven los trozos que cambian (`Change`) |
| `blocks.ts` | El documento como bloques (`readDesign`: tipo de cada bloque, los de dentro de columnas y grupos, el bloque del cursor) y las operaciones del panel sobre ellos (celdas, filas, columnas, elementos de lista, bloques nuevos) |
| `image.ts` | «Insertar imagen»: la imagen como `{ image: 'data:…', width }`. pdfmake solo lee PNG y JPEG: las demás se convierten, y las de más de 2000 px se reducen. Un SVG va como `{ svg: '…' }` |

Mientras el código tiene un error, la vista previa se queda con el último PDF correcto, atenuada.

## El código como archivo

Menú **Archivo**: nuevo documento en blanco, abrir código, guardar código (`Ctrl+S`) y guardar como
(`Ctrl+Shift+S`). El código se guarda como `.json5` en UTF-8.

- **Python** (`app/backend/services/create.py`, servicio `create`): `open_code` y `save_code`, con los
  diálogos del Host (`pick_code`, `save_code`): los nativos en el escritorio y los de la ventana en
  el navegador (`pickCode` y `pickSave` en `lib/browser/files.ts`; sin selector de archivos, guardar
  descarga el archivo).
- **«Guardar» sin diálogo** solo escribe en un archivo elegido en un diálogo de esta sesión: la
  ventana no puede pedir escribir en una ruta cualquiera. Tras reiniciar, la primera vez vuelve a
  preguntar (sugiriendo la carpeta y el nombre de antes).
- **La marca de cambios** (`•` delante del nombre) compara el código con el guardado. Los finales
  de línea se igualan a `
` al abrir, como hace el editor: si no, un archivo de Windows (CRLF)
  siempre tendría cambios.
- **El borrador** sigue en `localStorage`. Si no cabe (unos 5 MB, con imágenes grandes), se queda el
  anterior y se avisa una vez, salvo que el código ya esté guardado en su archivo.

## El panel Diseño

El código sigue siendo el documento: el panel lo lee y lo cambia, nunca guarda nada aparte.

- **Distribución:**
  - ventana ancha (desde 1100 px): estructura | vista previa | propiedades, de 260 y 340 px por
    defecto; los separadores las cambian y la vista previa nunca baja de 280 px;
  - mediana (840–1099 px): la estructura encima de las propiedades a la izquierda (separador para
    el alto) y la vista previa a la derecha;
  - estrecha: pestañas; en Diseño, la estructura y, al tocar o añadir un bloque, sus propiedades a
    toda la pantalla, con «‹ Estructura» para volver.

  Las propiedades van en secciones plegables (Contenido, Apariencia, Espaciado; en la página,
  Documento, Hoja, Texto por defecto y Encabezado y pie). Empiezan abiertas; las plegadas se
  recuerdan para todos los bloques.

- **Leer:** `source.ts` lee el código con posiciones (la librería json5 no las da) y `blocks.ts`
  saca la página (las claves del objeto principal) y los bloques de `content`, con los de dentro de
  `columns` y `stack`. El tipo de cada bloque sale de sus claves (`text`, `image`, `table`, `ul`/`ol`…);
  lo que no se reconoce es un «bloque avanzado» que se edita en el código.
- **Escribir:** cada cambio es una edición pequeña (`edits.ts`) que el editor aplica como una
  transacción más (`CodeEditor.apply`): solo cambia el trozo de lo editado, los comentarios y el
  formato del resto quedan, y `Ctrl+Z` lo deshace. Un texto suelto (`'Hola'`) que recibe otra
  propiedad pasa a ser `{ text: 'Hola', … }`.
- **Números:** los campos numéricos son de texto (`inputmode="decimal"`) y aceptan coma o punto
  (`parseNumber`): el `type="number"` del navegador convertía «12,5» en 125 con el teclado en
  español. Lo que no es un número no cambia nada.
- **Bloques nuevos:** van debajo del elegido; un salto de página, fuera de columnas y grupos. Un
  encabezado o pie nuevo lleva el estilo de las plantillas (centrado y separado del borde: un texto
  suelto, pdfmake lo pega a la esquina de la hoja); sin texto, se quita.
- **Seguir al usuario:** al pasar de Código a Diseño se elige el bloque del cursor
  (`blockAtPosition`); al volver, el bloque elegido queda seleccionado en el código.
- **Cuándo espera:** con un error de sintaxis el panel no muestra nada que editar. Si el contenido no
  es una lista (una lista o un texto sueltos, o `content: 'texto'`), ofrece convertirlo
  (`wrapChanges`).

El árbol solo se lee mientras el panel está a la vista. Las funciones de `source.ts`, `edits.ts` y
`blocks.ts` no dependen de la ventana: las prueba `tests/test_create_design.py` con Node.
## Fuentes

Solo las que van dentro de la app, sin descargar nada:

- **Roboto** (la de pdfmake, `pdfmake/build/vfs_fonts`; licencia OFL-1.1), la predeterminada;
- **Helvetica**, **Times** y **Courier**: las estándar del PDF (`pdfmake/build/standard-fonts`), sin
  incrustar. Solo tienen los caracteres de Windows-1252 (acentos y ñ sí; otros alfabetos y emojis no).

Una fuente propia (un TTF del usuario) sería otra función.

## Imágenes y direcciones de internet

pdfmake descarga las imágenes, fuentes y adjuntos que se le dan por URL. Aquí no: `findUrl`
(`definition.ts`) rechaza antes una `image`, una entrada de `images` o de `files` con `http(s):`, y
el worker tiene además la política que lo prohíbe. Las imágenes van dentro del código.

## Peso

| | |
|---|---|
| Worker (pdfmake, PDFKit y las fuentes) | ~1,8 MB |
| Pestaña (CodeMirror, el panel Diseño y la pestaña) | ~443 KB (144 KB comprimido) |

Nada de esto se carga al arrancar: solo al abrir la pestaña.

## Dependencias

`pdfmake`, `json5` y los paquetes de CodeMirror (`@codemirror/*`, `@lezer/highlight`), todos MIT, en
`app/ui/package.json`. Las licencias están en Configuración → Acerca de (`tools/settings/licenses.ts`).

## Pruebas

- `tests/test_create_pdf.py` y `tests/test_create_design.py` (pytest, con Node): la definición, el
  lector de JSON5 con posiciones, las ediciones del panel, los bloques y los números.
- `tests/test_create_service.py`: abrir y guardar el código (escritorio y navegador).
- Recorridos e2e con Playwright, fuera de pytest y sin añadirlo como dependencia
  ([tests/e2e](../../tests/e2e/README.md)):
  - `crear_pdf_web.py`: el editor, los errores, las plantillas, las imágenes, el visor y el móvil;
  - `crear_pdf_diseno_web.py`: el panel Diseño y su distribución en los tres anchos (separadores,
    teclado, doble clic, tamaños y secciones recordados, móvil con lista y detalle);
  - `crear_pdf_usuario_web.py`: como una persona: un documento desde cero con cada control del
    panel, el PDF leído con PDFium (texto, metadatos, tamaño, fuente), las plantillas, abrir y
    guardar el código y el aviso de almacenamiento lleno;
  - `crear_pdf_escritorio.py`: WebView2 con la CSP real, sobre la app aislada.

## Pendiente

- Llevar el código dentro del PDF (un adjunto, `files` de pdfmake) para volver a editarlo sin el
  `.json5`. Sin decidir.
- Fuentes propias.
- JavaScript, aislado (ver arriba).
- Panel Diseño: elegir un bloque haciendo clic en la vista previa (pdfmake da la posición donde
  empieza cada bloque; falta ver si alcanza). Arrastrar libremente no encaja con pdfmake, que coloca
  el contenido en orden.
