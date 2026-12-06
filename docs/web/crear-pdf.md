# Crear PDF con código

Pestaña **Crear PDF** (`app/ui/src/tools/create`, ruta `/crear` en el navegador): el usuario escribe el
documento como una definición de [pdfmake](https://pdfmake.github.io/docs/) y lo ve mientras escribe.
«Abrir en el visor» lo abre como documento nuevo, sin archivo (`viewer.create`, el mismo de
[Imágenes a PDF](imagenes-pdf.md)): allí se guarda con «Guardar como».

Todo pasa en la ventana, igual en el escritorio y en el navegador: Python no interviene hasta abrirlo
en el visor. La guía para el usuario es `src/assets/ayuda/06_CREAR PDF CON CODIGO.md`.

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
| `Create.svelte` | La pestaña: barra (plantillas, insertar imagen, referencia, abrir en el visor), editor, error y vista previa; en una ventana estrecha, pestañas Código / Vista previa. Guarda el código en `localStorage` (`create-pdf-code`) |
| `editor.ts` | CodeMirror 6: números de línea, plegado, deshacer, buscar (`Ctrl+F`), llaves automáticas, sugerencias de las propiedades de pdfmake (con su explicación, del catálogo `t.create.keys`) y la marca del error. Las imágenes incrustadas (`data:image/…`) se ven como una etiqueta y el cursor las salta enteras |
| `json5.ts` | El lenguaje JSON5 para CodeMirror: un tokenizador (`StreamLanguage`) que colorea claves, textos, números y comentarios, sangra según las llaves abiertas y pliega cada `{` o `[`. El modo de JavaScript no sirve: toma el `{` del principio por un bloque y colorea mal las claves |
| `definition.ts` | Del código a la definición de pdfmake (`parseDefinition`): el error de sintaxis con línea y columna, una lista o un texto sueltos como contenido, las marcas de página y el rechazo de direcciones de internet. Sin dependencias de la ventana: lo prueba `tests/test_create_pdf.py` con Node |
| `build.worker.ts` | pdfmake en un worker: escribir no se traba con un documento largo. Registra las fuentes y prohíbe descargar nada (`setUrlAccessPolicy(() => false)`) |
| `builder.ts` | Pide el PDF al worker. Solo vale el último pedido; si uno tarda más de 30 s, para el worker y empieza otro |
| `preview.ts` | Dibuja las primeras 30 páginas con el motor PDFium de la app (`lib/engine.ts`, el mismo del visor) como imágenes WebP |
| `templates.ts` | Las plantillas (primeros pasos, carta, factura, informe con índice), escritas como JSON5 legible (`toJson5`). Sus textos están en el catálogo de cada idioma (`t.create.templates`) |
| `image.ts` | «Insertar imagen»: la imagen como `{ image: 'data:…', width }`. pdfmake solo lee PNG y JPEG: las demás se convierten, y las de más de 2000 px se reducen. Un SVG va como `{ svg: '…' }` |

Mientras el código tiene un error, la vista previa se queda con el último PDF correcto, atenuada.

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
| Pestaña (CodeMirror y la pestaña) | ~405 KB (130 KB comprimido) |

Nada de esto se carga al arrancar: solo al abrir la pestaña.

## Dependencias

`pdfmake`, `json5` y los paquetes de CodeMirror (`@codemirror/*`, `@lezer/highlight`), todos MIT, en
`app/ui/package.json`. Las licencias están en Configuración → Acerca de (`tools/settings/licenses.ts`).

## Pendiente

- Guardar y abrir el código como archivo (`.json5`), además de recordarlo en el equipo.
- Fuentes propias.
- JavaScript, aislado (ver arriba).
