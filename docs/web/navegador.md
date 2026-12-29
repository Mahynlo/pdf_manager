# La app en un navegador

La misma app funciona en un navegador, sin instalar nada y sin servidor propio: es una página
estática. Los PDF no salen del equipo del usuario.

```powershell
cd app/ui
pnpm build:web     # compila a app/ui/dist-web/
pnpm preview:web   # la sirve en http://localhost:5174
pnpm dev:web       # o con recarga al guardar
```

## Cómo funciona

No hay una segunda implementación: corre el **mismo Python** (`app/backend` y `src/pdf_core`),
compilado a wasm con [Pyodide](https://pyodide.org), dentro de un Web Worker. Solo cambia lo que hay
detrás de [`api.ts`](../../app/ui/src/lib/api.ts).

```
ventana (Svelte, EmbedPDF)  ──llamadas──▶  worker: Pyodide
   lib/browser/client.ts    ◀──eventos───    lib/browser/worker.ts
        ▲                                    app/browser/main.py
        │ peticiones (diálogos, EmbedPDF)     app/backend, pdf_core
        └─────── memoria compartida ───────▶  (Python espera bloqueado)
```

| Pieza | Escritorio | Navegador |
|---|---|---|
| `Host` | `app/host.py` (`WebviewHost`) | `app/browser/host.py` (`BrowserHost`) |
| PDFium en Python | `pypdfium2` | `pypdfium2` (su wheel para Pyodide) |
| Motor de la ventana | EmbedPDF | EmbedPDF |
| Archivos | Rutas reales | Los tiene la ventana; las herramientas los copian al sistema de archivos virtual (`/files/…`) |
| Preferencias, leyendas, sellos y firmas | Perfil del usuario | IndexedDB (IDBFS en `/home/pyodide`) |
| Hilos | `threading` | `app/browser/background.py` |
| OCR | `onnxruntime` | `app/browser/onnx.py` sobre onnxruntime-web, con los mismos modelos |
| Datos grandes | `ByteServer` | URL `blob:` y `postMessage` |

### Python espera a la ventana

Los servicios son síncronos: `host.save_pdf()` devuelve la ruta elegida. En el navegador, Python
envía la petición y bloquea el worker con `Atomics.wait`; la ventana responde en memoria compartida
y lo despierta ([`protocol.ts`](../../app/ui/src/lib/browser/protocol.ts)). `postMessage` no sirve
para la respuesta, porque un worker bloqueado no recibe mensajes. Si la respuesta no cabe en el búfer
de 1 MB (el contenido de un PDF), el worker crea uno de su tamaño solo para ella y lo suelta al leerla.

La memoria compartida exige que la página esté aislada: el servidor tiene que enviar estas cabeceras
(`pnpm preview:web`, `pnpm dev:web` y [`netlify.toml`](../../netlify.toml) ya lo hacen):

```
Cross-Origin-Opener-Policy: same-origin
Cross-Origin-Embedder-Policy: require-corp
```

### Hilos

Pyodide no tiene hilos. Un hilo se guarda en una cola y se ejecuta justo después de responder a la
llamada que lo creó. Mientras dura, las demás llamadas esperan, salvo las de `INTERRUPTS`
(`extract.cancel`, `extract.answer_password`), que van por memoria compartida y se atienden en cada
evento que emite el trabajo. Si un trabajo nuevo tiene que poder interrumpirse, su método va en esa lista.

### Archivos

Los servicios siguen trabajando con rutas. La ventana da una ruta virtual (`/files/…`) a cada archivo
que elige el usuario, recuerda a qué archivo real corresponde y tiene su contenido
([`files.ts`](../../app/ui/src/lib/browser/files.ts)). Python lo pide cuando lo necesita:

- **Las herramientas** (unir, extraer, seguridad) lo copian a su sistema de archivos al elegirlo,
  porque `pdf_core` abre rutas. Tras cada llamada, `Files.changed` dice qué escribieron y la ventana
  lo entrega.
- **El visor** no guarda copia: abre el archivo desde la ventana, sin que pase por Python
  (`host.file_url` da una URL `blob:` del archivo), Python lo lee un momento al abrirlo
  (`host.read_file`) y lo que guarda vuelve a la ventana (`host.write_file`). Así cada PDF abierto
  está una sola vez en memoria, en EmbedPDF. Ver `app/backend/host.py` («Documentos del visor»).

Lo que se guarda llega al archivo real así:

| | Chrome, Edge | Firefox, Safari |
|---|---|---|
| Abrir | File System Access | Selector de archivos, o soltar |
| Guardar | Sobre el archivo real | Se descarga |
| Guardar como | Diálogo del sistema | Se descarga con el nombre sugerido |
| Carpeta de salida | Diálogo del sistema | Cada archivo se descarga |

### Direcciones

La dirección de la página sigue a la pestaña activa: `/inicio`, `/ayuda`, `/unir`, `/extraer`,
`/seguridad`, `/ajustes` y `/ver/<nombre del archivo>`; el título de la pestaña del navegador es el de
la activa, y atrás y adelante cambian de pestaña ([`router.ts`](../../app/ui/src/shell/router.ts)). En
el escritorio no se usa: la dirección no se ve.

- Abrir una dirección de herramienta abre esa herramienta.
- Un documento no se puede volver a abrir desde su dirección (al recargar, con un enlace o con atrás
  si ya se cerró): el navegador no deja leer un archivo que el usuario no haya vuelto a elegir. Se
  avisa y se queda en Inicio (o en la pestaña activa).
- Cerrar una pestaña sustituye su entrada del historial en vez de añadir otra.
- Por eso la web se compila desde la raíz (`base: '/'` en `vite.config.ts`) y **el servidor tiene que
  devolver `index.html` en cualquier dirección** (`pnpm preview:web` y `pnpm dev:web` ya lo hacen; en
  Netlify, la regla `[[redirects]]` de `netlify.toml`; Cloudflare Pages lo hace solo). Para servirla en una
  subcarpeta hay que cambiar `base`.

### Recursos descargados

Lo pesado se descarga una vez y queda guardado en el navegador (Cache Storage, almacén
`pdfm-resources`), separado de la caché normal. Lo hace
[`resources.ts`](../../app/ui/src/lib/browser/resources.ts), que usan los tres workers:

| Grupo | Qué | Tamaño | Cuándo se descarga |
|---|---|---|---|
| `base` | Pyodide, numpy, `pypdfium2`, markdown-it y `backend.zip` | 19 MB | Al entrar. Pyodide usa `fetch`, que en su worker es `fetchStored` |
| `viewer` | El wasm de PDFium de EmbedPDF | 5 MB | Al abrir el primer documento |
| `ocr` | onnxruntime-web y los tres modelos | 50 MB | La primera vez que se usa el OCR, los tres a la vez, con el mismo aviso que el escritorio (`ocr:download`) |

- **La lista** va en `backend.json` (`resources`, la hace `prepare.py`), con el tamaño y la suma
  SHA-256 de cada archivo. `backend.json` se pide siempre al servidor; lo demás, solo si su suma no
  está guardada. Así una versión nueva descarga solo lo que cambió, y un modelo que no cambia no se
  repite. Al arrancar se quita lo que ya no está en la lista (`prune`).
- **Se comprueba la suma** antes de guardar: un archivo cortado o distinto nunca llega a usarse.
- **Administrarlo:** Ajustes → «Recursos descargados» ([`Resources.svelte`](../../app/ui/src/tools/settings/Resources.svelte))
  dice qué hay y cuánto ocupa, y permite descargarlo antes de necesitarlo o eliminarlo. Eliminar no
  afecta a lo que ya está en memoria.
- **Conservarlo:** al descargar el OCR, o desde Ajustes, se pide `navigator.storage.persist()`. Si el
  navegador no lo concede, puede borrarlo cuando le falte espacio y se descarga de nuevo.
- **Sin almacén** (algunas ventanas privadas) la app funciona igual, descargando en cada visita.
- No es una app sin conexión: `index.html`, `backend.json` y los `.mjs` se siguen pidiendo a la web.
- Un recurso pesado nuevo se añade en `resources()` de `prepare.py` y se lee con `read(ruta)`.

### Pantalla de carga

Mientras arranca Python se ve [`Splash.svelte`](../../app/ui/src/shell/Splash.svelte): el logo y una
barra con los pasos reales del arranque (evento `boot:progress`). Sale con el último tema usado, que
se copia en `localStorage` porque el guardado lo tiene Python. Si el arranque falla, el error se
muestra ahí mismo.

## Lo que cambia frente al escritorio

- **Recientes:** en Chrome y Edge se recuerdan entre visitas: la ventana guarda el archivo real
  (`FileSystemFileHandle`) en IndexedDB con su ruta (`lib/browser/files.ts`, los 50 últimos) y, al abrir
  un reciente tras recargar, el navegador pide permiso para leerlo. En Firefox y Safari no hay archivo
  real: un reciente vale mientras la página sigue abierta. Python pregunta al host si un reciente
  existe (`host.file_size`), no a su disco. Inicio no muestra la carpeta (la ruta es interna).
- **Abrir carpeta y mostrar el archivo:** no hacen nada.
- **«Abrir con» y barra de título:** no existen.
- **Asistente IA:** solo el modo básico, porque los clientes de los proveedores no están en Pyodide.
- **Durante una extracción** las demás herramientas esperan a que termine.
- **Memoria:** un worker de wasm tiene un límite de unos 2-4 GB. Un PDF abierto en el visor está solo en EmbedPDF; los de las herramientas, en Python.

## Gotchas

- Un `null` de JavaScript llega a Python como `JsNull`, no como `None`, y es verdadero para `is not None`.
- IDBFS no guarda enlaces simbólicos: uno en `/home/pyodide` rompe el arranque siguiente.
- `/home/pyodide` se copia a IndexedDB 1 s después de la última llamada (`persistSoon`, `worker.ts`);
  cada llamada reinicia esa espera. Las que cambian preferencias (`PERSIST_NOW`) se guardan al
  momento: si no, recargar justo después de elegir el idioma las perdía.
- Los temporizadores de Python no se disparan (`background.py`, `NoTimer`): lo que haya que soltar tras
  un rato sin uso lo hace la ventana, como los modelos del OCR (`client.ts`, `runModel`).
- onnxruntime-web crea sus hilos cargando su propio script. Si Vite lo empaqueta, cada hilo arranca
  `onnx-worker` y el OCR se cuelga, **solo en producción**. Por eso `onnx/` va copiado aparte
  (`wasmPaths`). Vite sigue emitiendo una copia de su `.wasm` en `assets/`, que nadie pide.
- `app/backend` no puede importar `js` ni `pyodide`: lo propio del navegador va en `app/browser`.

## Compilación

[`installer/browser/prepare.py`](../../installer/browser/prepare.py) deja en `app/ui/public-web/`
(fuera de git) lo que carga la página. Baja los wheels con su suma comprobada, usa la versión de
`pypdfium2` de `uv.lock` y empaqueta el backend en `backend.zip`. Después de cambiar Python hay que
volver a ejecutarlo: `pnpm build:web` y `pnpm dev:web` ya lo hacen.

Pyodide, numpy y los demás se sirven desde la propia web, sin CDN en tiempo de uso.

La primera visita baja unos 16 MB comprimidos, contando el visor, y el OCR, otros 35 MB la primera vez que se usa. Después salen de lo guardado (ver «Recursos descargados»).

## Publicar en Netlify

Se publica en [Netlify](https://www.netlify.com), que deja poner las cabeceras COOP y COEP (GitHub
Pages no). Toda la configuración está en [`netlify.toml`](../../netlify.toml), en la raíz del repositorio:

| Qué | Cómo |
|---|---|
| Compilar | Desde `app/ui`: `prepare.py` (solo usa la biblioteca estándar, así que no hace falta uv) y `vite build --mode browser`. Es lo mismo que `pnpm build:web` |
| Publicar | La carpeta `app/ui/dist-web` |
| Herramientas | Node 24 y pnpm 11.22.0 (`NODE_VERSION`, `PNPM_VERSION`); Netlify ejecuta `pnpm install` con `pnpm-lock.yaml` |
| Rutas | `/*` → `/index.html` (200): `/ver/…`, `/ajustes`… cargan la app (`shell/router.ts`). Solo se aplica si no existe un archivo con ese nombre |
| Cabeceras | COOP/COEP, `nosniff`, `no-referrer`, `frame-ancestors 'none'` y `X-Frame-Options: DENY`; `assets/` en caché para siempre (llevan un hash en el nombre) |

### Conectarla la primera vez

1. En Netlify: **Add new project → Import an existing project → GitHub** y elegir el repositorio.
2. Netlify lee `netlify.toml`: no hay que escribir nada en los campos de compilación.
3. En **Project configuration → Build & deploy → Branches**, la rama de producción (`main`). Cada pull
   request recibe además su propia dirección de prueba (*deploy preview*).
4. **Deploy**. La primera compilación tarda unos minutos (baja Pyodide, numpy y pypdfium2).

### Comprobarla

- En la consola del navegador, `crossOriginIsolated` tiene que dar `true`; si da `false`, no llegan las
  cabeceras y Python no arranca.
- Abrir un PDF, buscar, el OCR, Combinar y Proteger, y recargar en una ruta (`/ajustes`).
- En local, lo mismo que en Netlify: `pnpm build:web && pnpm preview:web` (puerto 5174).

## Pendiente

- **Probar en Firefox y Safari**, que no se han probado, e imprimir en un navegador real.
- **Funcionar sin conexión** (PWA).
- Al vaciar o quitar recientes, la ventana no olvida enseguida el archivo recordado (sale de los 50 últimos).
