# Rendimiento

Qué tan rápida es la app y cuánta memoria usa, medido con pruebas, y qué se podría mejorar. Lo ya
aplicado está en [Mejoras aplicadas](#mejoras-aplicadas-2026-12-27); el resto son candidatas, y cada una se
probará midiendo antes y después. Los resultados de más abajo son de antes de las mejoras. Medido el 2026-12-10 con la 0.2.0-beta-web instalada; los
experimentos del OCR y de `OPENBLAS_NUM_THREADS` son del 2026-12-12.

**Revisión del 2026-12-12:** se volvió a medir la parte de Python (imports, apertura de páginas, OCR y
orientación). Los números se reproducen, pero cambiaron cuatro conclusiones:
- OpenBLAS reserva memoria, pero no ocupa RAM (punto 1).
- La reserva del OCR deja de crecer en la segunda página (punto 8).
- La orientación que usa la app es rápida (punto 8).
- Con un hilo de OpenBLAS el OCR no se vuelve más lento (punto 1).

La parte del visor y de WebView2 todavía no se ha vuelto a medir.

## Mejoras aplicadas (2026-12-27)

| Mejora | Dónde | Punto |
|---|---|---|
| El motor PDFium se renueva al cerrar los documentos: otro worker, y el anterior devuelve toda su memoria | [`pdf-engine/index.ts`](../../app/ui/src/lib/pdf-engine/index.ts) `renew` | 2 |
| En el escritorio, tras renovarlo, WebView2 pasa 3 s al nivel bajo de memoria para soltar sus cachés | [`host.py`](../../app/host.py) `release_memory` | 3 |
| En el navegador, cada respuesta grande a Python usa un búfer propio, que se suelta al leerla | [`browser/protocol.ts`](../../app/ui/src/lib/browser/protocol.ts) `TOO_BIG` | 2 |
| En el navegador, los modelos del OCR se sueltan a los 12 s sin uso (antes, nunca) | [`browser/client.ts`](../../app/ui/src/lib/browser/client.ts) `runModel` | 8 |
| `OPENBLAS_NUM_THREADS=2` | [`main.py`](../../app/main.py) | 1 |
| Con menos de 4 GB de RAM libres, el OCR no usa la reserva de onnxruntime | [`ocr/paddle.py`](../../src/pdf_core/ocr/paddle.py) `_session` | 8 |

El motor solo se renueva con más de 64 MB ocupados, 2 s después del último cierre y si no queda ningún
documento ni página guardada para deshacer. **Con otra pestaña abierta no se renueva.** Las bibliotecas
de sellos, que siguen abiertas, pasan al motor nuevo con el mismo id.

Medido antes y después en el mismo equipo, con un escaneado sintético de 125 MB. Es la suma de los
procesos, en MB, **privada / RAM** (dos ciclos de abrir y cerrar):

| Momento | Antes | Después |
|---|---|---|
| Escritorio, tras cerrar el PDF | 1092–1133 / 968–994 | 887–923 / **425–437** |
| Navegador (Edge), con el PDF abierto | 1128–1142 / 1299–1318 | 1013–1024 / 1171–1195 |
| Navegador, tras cerrar el PDF | 1054–1107 / 1283–1312 | **745–762** / 969–993 |
| Navegador, 16 s después de un OCR | 1176 / 1348 | **615** / 866 |
| Python al importar `app.main` (`OPENBLAS_NUM_THREADS` 8 y 2) | 287 / 46 | **94** / 45 |

- **Abrir en el navegador** tarda lo mismo. En el escritorio el segundo abrir tardó 1,2 s en vez de 0,8
  (una medida de cada).
- **Las filas del escritorio no incluyen lo de OpenBLAS:** el lanzador de las pruebas importa `numpy`
  antes que `app.main`.
- **`performance.measureUserAgentSpecificMemory()` no sirve** para comparar esto: no contó la memoria
  del wasm de PDFium. Hay que mirar los procesos.
- **Sin medir:** el OCR sin la reserva en un equipo que de verdad tenga poca RAM (los números del punto 8
  son de forzarlo).

**Lo que queda en el navegador:** el montón de Pyodide no se encoge. Crece porque Python lee el PDF entero
al abrirlo en el visor, y las herramientas dejan una copia de cada archivo en `/files`.

## Resumen

- **El uso normal va bien:**
  - un PDF se ve en 1–1,5 s;
  - el desplazamiento va a 100–118 cuadros por segundo;
  - el zoom tarda menos de 0,1 s;
  - la búsqueda da el primer resultado en 0,2–0,3 s.
- **Lo mejorable es la memoria:**
  - unos 520–600 MB solo en Inicio;
  - más de 1,6 GB con un escaneado de 125 MB abierto;
  - y una parte no se devuelve al cerrarlo.
- **Ganancia fácil, pero menor de lo que parecía:** `numpy` reserva 267 MB al importarse (los búferes
  de OpenBLAS, uno por hilo). Con `OPENBLAS_NUM_THREADS=2`, la memoria privada en Inicio baja de 545 a
  370 MB y el OCR va igual de rápido. Pero esos búferes casi no ocupan RAM: el working set no cambia, y
  tampoco lo que muestra el Administrador de tareas. Lo que se gana es memoria comprometida (*commit*)
  ([punto 1](#1-numpy-reserva-267-mb-al-importarse)).
- **El OCR es lo que más memoria usa:**
  - llega a 2,4–3,5 GB de memoria privada mientras trabaja, de los que 1,7 GB o más están en RAM;
  - el pico llega en la primera o segunda página, y después no crece;
  - al soltar los modelos, a los 12 s, vuelve a unos 180 MB;
  - sin la reserva de memoria propia de onnxruntime el pico baja a 0,9–1,2 GB, pero cada página tarda
    un 16–18 % más ([punto 8](#8-el-ocr-llega-a-35-gb-mientras-trabaja)).
- **Al minimizar** la memoria que muestra el Administrador de tareas baja casi a cero. Una parte se libera
  de verdad (unos 300 MB con un escaneado abierto) y el resto solo sale de la RAM (ver
  [Al minimizar la ventana](#3-al-minimizar-la-ventana)).

## Cómo se midió

Hay dos partes, porque ninguna sirve para medirlo todo:

| Parte | Qué es | Qué mide |
|---|---|---|
| **Instalada** | El `ExtraerPDFs.exe` instalado, con `USERPROFILE` en una carpeta temporal | Arranque, memoria y CPU de sus procesos, memoria con cada PDF, minimizar |
| **Fuente** | [`tests/e2e/lanzar_aislado.py`](../../tests/e2e/lanzar_aislado.py) (mismo código, puerto 42011, datos temporales) con Playwright por CDP | Tiempos de dibujo, desplazamiento, zoom, búsqueda, memoria al abrir y cerrar |

- **Por qué dos partes:** con `USERPROFILE` cambiado, WebView2 recibe `--remote-debugging-port` pero
  no abre el puerto. Así que a la instalada no se le puede medir lo que pasa dentro de la página. Sin
  cambiar `USERPROFILE` tocaría los recientes, los ajustes y las claves reales.
- **Aislamiento:** ninguna de las dos lee ni escribe los datos reales. El script compara la fecha de
  los archivos de `~` y `~/.pdf_manager` antes y después: no se tocó ninguno.
- **Arranque de la instalada:** se lanza con `--debug` para que el registro marque cuándo cargó la
  página (`loaded event fired`). La ventana de DevTools que abre `--debug` se cierra antes de medir la
  memoria.
- **Abrir los PDF:** las rutas se envían por la tubería de la instancia única (como «Abrir con»), con
  `SingleInstance(nombre)._send([ruta])`. Así no se suma el arranque de un segundo `.exe`.
- **Memoria:** se suman los procesos de la instancia, sacados de `Win32_Process`:
  - el `ExtraerPDFs.exe`, o el `python.exe` del lanzador;
  - los `msedgewebview2.exe` cuyo `--user-data-dir` está en la carpeta temporal.

  Se mide la **memoria privada** (`PrivatePageCount`: lo que el proceso ha comprometido, aunque no esté
  en RAM) y el **working set** (lo que está en RAM ahora).
- **No son lo mismo:** una reserva que nunca se escribe cuenta en la memoria privada pero no ocupa RAM.
  Por ejemplo, los búferes de OpenBLAS (punto 1). Para saber si una mejora libera RAM hay que mirar el
  working set; la memoria privada dice cuánto pesa en el límite de memoria comprometida de Windows (RAM
  más archivo de paginación).
- **Medidas dentro de la página:**
  - una página está «lista» cuando su `img` está completa;
  - el desplazamiento son 4 s a 3000 px/s con `requestAnimationFrame`, contando los cuadros y los de
    más de 50 ms;
  - el zoom se hace con `Ctrl+=` ×3 y `Ctrl+0`;
  - la búsqueda se da por terminada cuando el contador lleva 1,5 s sin cambiar.
- **PDF de prueba, todos sintéticos** y generados en una carpeta temporal:

  | PDF | Contenido | Tamaño |
  |---|---|---|
  | Texto, 20 páginas | 55 líneas por página | 0,5 MB |
  | Texto «normal», 500 páginas | Una fuente compartida, un flujo comprimido por página: como lo escribe un procesador de textos | 0,7 MB |
  | Texto «pesado», 500 páginas | Cada línea es un objeto con su propia fuente: 27 KB de contenido por página | 13,7 MB |
  | Escaneado, 20 páginas | Imágenes de 1240×1754 sin comprimir | 125 MB |

- **Límites:** es un solo equipo (8 núcleos lógicos, Windows 11, WebView2 158). En la parte «fuente»
  Playwright está conectado, y eso añade algo de CPU. Los números son orientativos: sirven para
  comparar antes y después de un cambio en la misma máquina.
- **Ruido en los tiempos del OCR:** la misma configuración dio 7,5 s por página en una tanda y 9 s en
  otra (±20 %). Una diferencia menor que eso necesita varias tandas para darla por buena.

## Resultados

### Arranque y reposo (instalada)

| Medida | Valor |
|---|---|
| Arranque hasta que cargó la página | 4,3 s la primera vez (perfil de WebView2 nuevo), 3,7 s las siguientes |
| Importar `app.main` (Python, en frío) | 1,4 s, de los que `numpy`+`pypdfium2` son unos 0,4 s y `webview` (su servidor HTTP) 0,4 s |
| CPU en reposo en Inicio | 3 % de un núcleo |
| Memoria privada en Inicio | 524–597 MB: Python 335, WebView2 190–260 |

### El visor (fuente)

| Medida | Texto 20 p | Texto 500 p («normal») | Escaneado 20 p (125 MB) |
|---|---|---|---|
| Hasta que sale la pestaña | 0,44 s | 0,41 s | 0,18 s |
| Hasta ver la primera página | 1,07 s | 0,99 s | 1,44 s |
| Desplazamiento rápido | 118 fps, peor cuadro 17 ms | 116 fps, peor 17 ms | 97 fps, peor 67 ms, 3 cuadros > 50 ms |
| Saltar al final | 0,23 s | 0,19 s | 0,62 s |
| Cada paso de zoom | 0,06–0,08 s | 0,06–0,07 s | 0,06–0,09 s |
| Buscar «factura»: primer resultado | 0,21 s | 0,24 s | 0,33 s |
| Buscar «factura»: completa | 0,39 s (958) | 6,1 s (25.056) | 0,34 s (20) |

Con el PDF «pesado» de 500 páginas:
- la pestaña tardó **11 s** en salir;
- la búsqueda completa tardó **46 s** (23.950 resultados);
- la memoria de WebView2 subió 860 MB durante la búsqueda.

### Memoria al abrir y cerrar (fuente)

Memoria privada total (Python + WebView2), con los PDF abiertos uno tras otro:

| Momento | Total | WebView2 |
|---|---|---|
| Inicio | 641 MB | 305 MB |
| + texto 20 p | 810 MB | 473 MB |
| + texto 500 p | 984 MB | 645 MB |
| + escaneado 125 MB | 1640 MB | 1302 MB |
| Cerrados los tres | 1404 MB | 1066 MB |
| Abrir y cerrar el escaneado (3 veces) | 1620 → 1554 → 1303 MB | 1282 → 1216 → 965 MB |

Al repetir no crece, así que **no es una fuga**: es el máximo que llegó a usar, que no se devuelve.

## Lo encontrado y las posibles mejoras

Ordenadas por la relación entre lo que se gana y lo que cuesta.

### 1. `numpy` reserva 267 MB al importarse

**Medido:** memoria privada que añade cada import (`import app.main` deja 291 MB):

| Import | Añade |
|---|---|
| `numpy` | **267 MB** |
| `pypdfium2` | 6 MB |
| `markdown_it` | 3 MB |
| `webview` | 5 MB |
| servicios de la app | 3 MB |

**Causa:** el `numpy` de PyPI trae OpenBLAS, que al cargarse reserva un búfer por cada hilo, y por
defecto lanza uno por núcleo lógico:

| `OPENBLAS_NUM_THREADS` | `numpy` añade (privada) | Working set tras importar |
|---|---|---|
| sin límite (8 hilos) | 267 MB | 26 MB |
| 4 | 138 MB | 26 MB |
| 2 | 74 MB | 26 MB |
| 1 | 42 MB | 26 MB |

**Esa reserva casi no ocupa RAM.** Los búferes se comprometen, pero no se escriben. Incluso después de
usar BLAS (5 productos de matrices de 1500×1500 y 50 productos matriz × vector como los del
asistente), el working set queda en 65 MB sin límite y en 63 MB con 2 hilos. Se reprodujo el
2026-12-12.

**Mejora posible:** `os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")` al principio de
[`app/main.py`](../../app/main.py), antes de cualquier import de `numpy`. Con `setdefault`, quien
necesite otro valor lo puede poner en el entorno.

**Experimento (2026-12-12):** la variable se pasó al lanzar la app; no se cambió el código.

- **App instalada, en Inicio** (memoria privada):

  | `OPENBLAS_NUM_THREADS` | Python | WebView2 | Total |
  |---|---|---|---|
  | sin límite | 336 MB | 209 MB | 545 MB |
  | 2 | **143 MB** | 228 MB | **370 MB** |
  | 1 | 110 MB | 203 MB | 313 MB |

- **OCR** (`OCRProcessor.process_page` con las 4 primeras páginas de «Texto, 20 páginas» pasadas a
  imagen a 200 ppp, unas 660 palabras por página, modelos de la instalación):

  | `OPENBLAS_NUM_THREADS` | Segundos por página (2.ª a 4.ª, varias tandas) | Palabras |
  |---|---|---|
  | sin límite | 10,3–11,6 | 660 |
  | 4 | 10,8–11,3 | 660 |
  | 2 | 10,4–10,9 | 660 |
  | 1 | 11,5–12,5 (≈ 8 % más lento) | 660 |

  Con 2 hilos no hay diferencia, y el reconocimiento da el mismo texto.

  **Revisión del 2026-12-12:** al repetirlo (otras páginas sintéticas: 495 palabras por página, 7,5–9 s
  cada una), 1 hilo tardó 7,5 s por página y sin límite 7,6 s. El 8 % de arriba queda dentro del ruido
  (±20 % entre tandas): no hay pruebas de que un hilo sea más lento.

**Recomendación:** 2 hilos, pero con prioridad baja.
- **Ganancia:** unos 175 MB de memoria privada por instancia (545 → 370 MB en Inicio: Python baja
  193 MB y WebView2 sube 19). **Casi nada de RAM**, así que no cambia lo que muestra el Administrador de
  tareas.
- **Cuándo importa:** cuando el sistema anda cerca de su límite de memoria comprometida: poca RAM,
  archivo de paginación pequeño o varias instancias abiertas.
- **Riesgo:** no se ve ninguno en el OCR.
- **Falta medir el asistente:** el producto matriz × vector de
  [`agent/rag.py`](../../src/pdf_core/agent/rag.py) es pequeño y no debería notarse.
- **En el navegador no aplica:** Pyodide no usa OpenBLAS.

### 2. La memoria de un PDF grande no se devuelve al cerrarlo

**Medido:** tras abrir y cerrar el escaneado de 125 MB, WebView2 se queda unos 750 MB por encima de
Inicio. No crece al repetir.

**Causa probable:**
- El motor del visor (PDFium en WebAssembly, de EmbedPDF) guarda el archivo y lo que dibuja en su
  memoria lineal. La memoria de WebAssembly solo puede crecer: no se devuelve al sistema al cerrar el
  documento.
- Además, Chromium guarda cachés (imágenes decodificadas, superficies de la GPU) que solo suelta si
  hay presión de memoria o la ventana se oculta (ver el punto 3).
- En la versión de navegador se vio lo mismo en una medición del 2026-11-15:
  - abrir un PDF de 110 MB dejó la memoria en 279 MB, y en 265 MB después de cerrarlo;
  - estable en 3 ciclos;
  - el montón de Pyodide y el búfer compartido de respuestas crecen y no se encogen.

**Mejoras posibles (por investigar):**
- **Que el motor no guarde una copia entera del archivo:** que lea por partes, con la carga por rangos
  de PDFium, si EmbedPDF lo permite.
- **Reiniciar el worker del motor** cuando no queda ningún documento abierto, para devolver toda su
  memoria. Cuesta volver a cargar el wasm la próxima vez.
- **Pedir a WebView2 que suelte sus cachés** sin minimizar (punto 3).

### 3. Al minimizar la ventana

Comprobado con la instalada y el escaneado de 125 MB abierto. Los ciclos 1 y 2 son dos veces
seguidas minimizar y restaurar la misma ventana:

| Momento | WebView2: working set | WebView2: privada |
|---|---|---|
| Inicio | 345 MB | 248 MB |
| PDF abierto | 939 MB | 817 MB |
| Minimizada 2 s | 308 MB | 792 MB |
| Minimizada 30 s | **20 MB** | **510 MB** |
| Restaurada 12 s | 145 MB | 514 MB |
| Ciclo 2: minimizada 30 s | 15 MB | 510 MB |
| Ciclo 2: restaurada 12 s | 93 MB | 518 MB |

Python no cambia: 336 MB de memoria privada y 122 MB de working set.

**Qué significa:**
- **El Administrador de tareas engaña aquí.** Su columna «Memoria» es la memoria privada que está en
  RAM, que es casi el working set. Al minimizar, Windows y WebView2 sacan de la RAM casi todo (de 939
  a 20 MB). Eso no es liberar: lo que se usa vuelve al restaurar.
- **Pero una parte sí se libera:** la memoria privada de WebView2 baja de 817 a 510 MB a los 30 s, y
  sigue en unos 515 MB después de restaurar. Son cachés que Chromium suelta cuando la ventana está
  oculta: imágenes decodificadas, superficies de la GPU, cachés de dibujo.
- **Lo que queda** (510 MB frente a 248 en Inicio) es lo que de verdad retiene el documento: el
  archivo y el estado del motor (punto 2).

**Mejora posible:** soltar esas cachés sin que haya que minimizar.
- **Cómo:** WebView2 tiene `CoreWebView2.MemoryUsageTargetLevel = Low`, que suelta memoria igual que
  al ocultarse, y `TrySuspendAsync()`, que solo vale con la ventana oculta.
- **Cuándo usarlo:** al cerrar un documento grande o al perder el foco un rato. Al minimizar ya lo
  hace solo.
- **Por comprobar:**
  - si la versión del SDK de WebView2 que trae pywebview tiene esa propiedad;
  - cómo llegar a ella desde Python (`window.native`, WinForms + pythonnet);
  - cuánto tarda luego en volver a dibujar.

### 4. Las páginas muy cargadas tardan al abrir

**Medido:** cuánto tarda Python en tener el tamaño y el giro de todas las páginas:
- 0,7 ms por página con el PDF «normal» (500 páginas: 0,35 s);
- 20 ms por página con el «pesado» (500 páginas: 10 s, casi todo el retraso de la pestaña).

**Repetido el 2026-12-12** con otros sintéticos (el pesado con unos 52 KB de contenido por página).
Lo medido es exactamente lo que hace `ViewerService.open`: `uid`, `rotation` y `_file_layout`.
- **Normal:** 0,2 ms por página.
- **Pesado:** 13–14 ms por página.
- **`FPDF_GetPageSizeByIndexF` con las mismas 500 páginas:** 7 ms con el normal y 31–39 ms con el
  pesado, entre 170 y 300 veces más rápido.

**Causa:**
- `ViewerService.open` pide a cada página su `uid` y su `rotation` (y `_file_layout` su tamaño).
- `Document._page_meta` ([`pdf.py`](../../src/pdf_core/pdf.py)) hace `FPDF_LoadPage` para leerlos.
- Esa llamada de PDFium analiza **todo** el contenido de la página.

**Mejora posible:**
- Leer el tamaño con `FPDF_GetPageSizeByIndexF`, que no carga la página.
- Para el giro, solo cargar la página si de verdad hace falta, o leerlo después, sin bloquear la
  apertura.

**A quién afecta:** a documentos con mucho contenido vectorial (planos, mapas, gráficos exportados).
Prioridad baja: con PDF normales no se nota.

### 5. La búsqueda con muchos resultados

**Medido:**
- primer resultado siempre en 0,2–0,3 s;
- completa: 6 s con 25.000 resultados en un PDF normal, 46 s con el pesado;
- con el pesado, WebView2 sube 860 MB mientras busca.

**Por investigar:**
- cuánto es el motor buscando y cuánto la lista de resultados (miles de elementos en el DOM: se podría
  dibujar solo la parte visible);
- si hace falta guardar todos los resultados a la vez.

**Prioridad:** media-baja. Una palabra con 25.000 apariciones es un caso extremo.

### 6. Arranque

**Medido:** 3,7–4,3 s hasta que carga la página; importar `app.main` en frío son 1,4 s.

**Por investigar:**
- retrasar los imports que no hacen falta para enseñar Inicio (`markdown_it`, los servicios del
  asistente, `numpy`);
- qué parte es el arranque de WebView2, que no depende de la app.

**Prioridad:** baja. Ya es razonable.

### 7. CPU en reposo

**Medido:** 3 % de un núcleo con la app quieta en Inicio.

**Por investigar:** qué despierta los procesos (temporizadores de la interfaz, el servidor HTTP de
pywebview, WebView2). Importa en portátiles, por la batería.

### 8. El OCR llega a 3,5 GB mientras trabaja

**Medido** con la misma prueba de OCR del punto 1 y `OPENBLAS_NUM_THREADS=2`. «Al terminar» es justo
después de la última página; «tras soltar los modelos» es lo que hace la app 12 s después del último
OCR (`OCR_RELEASE_SECONDS`, en [`services/ocr.py`](../../app/backend/services/ocr.py) y en Extraer):

| Opciones de onnxruntime | Segundos por página | Pico | Al terminar | Tras soltar los modelos |
|---|---|---|---|---|
| Por defecto | 10,4–10,9 | **3,5 GB** | 3,4 GB | 179 MB |
| `enable_mem_pattern = False` | 11,6–12,2 | 3,0 GB | 2,9 GB | — |
| `enable_cpu_mem_arena = False` | 12,7–12,9 (≈ 18 % más lento) | **1,2 GB** | 219 MB | 183 MB |
| Las dos | 13,1–14,2 | 1,2 GB | 221 MB | — |

Los valores de la tabla son memoria privada.

**Repetido el 2026-12-12:**
- **Páginas:** otras páginas sintéticas, con 495 palabras cada una.
- **Memoria:** privada y working set; picos sacados de `PeakPagefileUsage` y `PeakWorkingSetSize`.
- **Hilos:** `OPENBLAS_NUM_THREADS=2`.

| Opciones de onnxruntime | Segundos por página (dos tandas) | Pico privada | Pico en RAM | Al terminar (privada) | Tras soltar |
|---|---|---|---|---|---|
| Por defecto | 7,5 / 9,0 | 2,4 GB | 1,7 GB | 2,3 GB | 176 MB |
| `enable_mem_pattern = False` | 8,0 | 1,9 GB | 1,3 GB | 1,8 GB | 173 MB |
| `enable_cpu_mem_arena = False` | 8,7 / 9,9 (≈ 16 % más lento) | 0,9 GB | 0,8 GB | 211 MB | 177 MB |
| Las dos | 10,2 | 0,9 GB | 0,8 GB | 212 MB | 177 MB |

- El pico es menor que el de arriba (2,4 frente a 3,5 GB) porque estas páginas tienen menos texto.
- La proporción se mantiene: quitar la reserva deja el pico en algo más de un tercio.

**Cómo crece, página a página** (por defecto, 6 páginas iguales):
- tras la 1.ª: 1,8 GB de memoria privada;
- tras la 2.ª: 2,4 GB;
- de la 3.ª a la 6.ª: igual, 2,4 GB.

Sin la reserva queda en unos 230 MB entre página y página, con picos de unos 0,9 GB mientras procesa
cada una.

**Causa:** las sesiones de onnxruntime
([`ocr/paddle.py`](../../src/pdf_core/ocr/paddle.py), `_session`) usan su reserva de memoria
propia («arena»).
- La reserva crece con las entradas de tamaños distintos (cada lote de líneas tiene otro ancho), y
  dentro de una página ya hay muchos.
- Por eso llega a su máximo en la primera o segunda página y después no crece.
- No devuelve nada hasta que se cierra la sesión. La app las cierra a los 12 s sin usar el OCR, y
  entonces sí se devuelve todo.
- **El problema es el pico:** en un lote de muchas páginas (Extraer con OCR, OCR de todo el documento)
  se queda arriba todo el rato. Una buena parte está en RAM (1,7 GB de 2,4), así que en un equipo con
  8 GB puede hacer que Windows empiece a paginar.

**Mejoras posibles:**
- **Desactivar la reserva** (`options.enable_cpu_mem_arena = False`): el pico baja a algo más de un
  tercio, pero cada página tarda un 16–18 % más.
- **Hacerlo solo en equipos con poca memoria libre** (decidirlo al crear la sesión con
  `GlobalMemoryStatusEx`): no se pierde velocidad donde sobra memoria.
- **Cerrar la sesión cada N páginas no sirve:** el pico se alcanza en las dos primeras páginas. Solo
  ayudaría cerrándola en cada página, y eso cuesta recargar los modelos cada vez.
- **Por investigar:** otras opciones de la reserva, como hacerla crecer solo lo que se pide
  (`arena_extend_strategy = kSameAsRequested`), que podrían dar un punto intermedio.
  - Pasada como opción del proveedor CPU, no cambió nada (mismo pico, 2,4 GB).
  - Puede que esa vía no la aplique. Falta probarla con `OrtArenaCfg` antes de descartarla.

**Orientación:**
- **Lo que se midió primero:** `OCRProcessor.detect_orientation` tardó 21–30 s (repetido: unos 20 s).
  Pero ese método no lo llama nadie, igual que `score_orientation_multi`: es código sin usar. Ejecuta
  el OCR completo 4 veces, una por cada giro (`score_orientation`).
- **Lo que usa la app:**
  - `OCRService.orientation` → `image_correction`;
  - primero la varianza de perfiles (13–45 ms) y después el clasificador PP-LCNet (0,02–0,1 s);
  - total: **0,04–0,07 s** por página, tanto con la página derecha como girada 90°.
- **Cuándo es lento:** solo si el clasificador dice «0°» con confianza menor que 0,90
  (`_CLASSIFIER_SURE`); entonces hace el OCR en los 4 giros, unos 20 s. Con las páginas de prueba la
  confianza fue 0,92, así que no pasó.
- **Por investigar:** cuántas veces se llega a ese caso con escaneos reales.
- Si la página tiene texto, la orientación sale del sentido del texto y no se llama al OCR.

**Prioridad:** media-alta. Es el mayor consumo de memoria de toda la app, y una buena parte está en
RAM, aunque solo mientras se hace el OCR.

## Próximas pruebas

Son bastantes, así que se irán haciendo poco a poco. Van ordenadas por lo que más aportan.

**Hechas**

- [x] Probar `OPENBLAS_NUM_THREADS` y medir el OCR antes y después (punto 1: mejor 2 hilos).
- [x] Medir la memoria del OCR (punto 8: 3,5 GB de pico por la reserva de onnxruntime).
- [x] Repetir la parte de Python y separar memoria privada de working set (2026-12-12: OpenBLAS no ocupa
  RAM; la reserva del OCR deja de crecer en la 2.ª página; la orientación lenta era un método sin usar).
- [x] Ver por qué detectar la orientación tardaba más que reconocer el texto (punto 8: hacía el OCR en
  los 4 giros, y la app no usa ese camino salvo que el clasificador dude).

**Para completar el diagnóstico** (conviene hacerlas antes de aplicar mejoras)

- [ ] Medir tiempo y memoria de las operaciones pesadas, que todavía no se han medido: guardar,
  comprimir, unir, dividir, censurar, exportar páginas como imágenes y Extraer.
- [ ] Medir con PDF reales grandes (con imágenes, formularios y anotaciones), además de los
  sintéticos. Nunca PDF personales.
- [ ] Repetir con varias pestañas abiertas a la vez y durante más tiempo (una hora de uso), para ver si
  la memoria sigue creciendo (punto 2).

**Para decidir cada mejora** (se hacen al aplicarla, midiendo antes y después)

- [ ] Volver a medir la parte del visor y de WebView2 (arranque, desplazamiento, zoom, búsqueda,
  memoria al abrir y cerrar, minimizar), separando memoria privada y working set.
- [ ] OCR: probar `arena_extend_strategy` con `OrtArenaCfg`, para no perder el 16–18 % de velocidad de
  quitar la reserva (punto 8).
- [ ] OCR: con escaneos reales, ver cuántas veces el clasificador de orientación duda y se pasa al OCR
  en los 4 giros (unos 20 s).
- [ ] WebView2: ver de qué está hecha su memoria con un documento abierto: el motor wasm, el DOM y
  las imágenes de las páginas (`performance.measureUserAgentSpecificMemory()` o una instantánea de
  memoria de las DevTools).
- [x] WebView2: `MemoryUsageTargetLevel = Low` al cerrar los documentos (aplicado, punto 3).
- [ ] Navegador: que Python lea el PDF por partes al abrirlo, sin copiarlo entero a su montón (punto 2).
- [ ] Navegador: borrar de `/files` las copias que ya no usa ninguna herramienta (punto 2).
- [ ] Medir el asistente (`agent/rag.py`) con `OPENBLAS_NUM_THREADS=2` (punto 1).

**Aparte**

- [ ] Medir la versión de navegador con el mismo método (cómo arrancarla: [navegador.md](navegador.md)).
- [ ] Probar en un equipo más modesto (8 GB de memoria, disco lento) o simularlo limitando la
  memoria: el pico del OCR pesaría mucho más.

## Cómo repetirlo

Los scripts de esta medición viven fuera del repo y Playwright no es una dependencia: se ejecuta con
`uv run --with playwright`. Para repetirla:

1. **Cerrar la app** (la instancia única y la tubería son las mismas que las de la instalada).
2. **Generar los PDF sintéticos** en una carpeta temporal, con [`tests/pdfkit.py`](../../tests/pdfkit.py)
   o escribiendo el PDF a mano. Nunca usar PDF personales.
3. **Instalada:**
   - lanzar `ExtraerPDFs.exe --debug` con `USERPROFILE` y `HOME` en una carpeta temporal;
   - esperar a `loaded event fired` en `<carpeta>/.pdf_manager/app.log`;
   - abrir los PDF con `SingleInstance("extraer_pdfs_web")._send([ruta])`;
   - leer la memoria con
     `Get-CimInstance Win32_Process` (`PrivatePageCount`, `WorkingSetSize`).
   - Para minimizar: `ShowWindow(hwnd, SW_MINIMIZE)` sobre su ventana principal.
4. **Fuente:**
   - lanzar `uv run python tests/e2e/lanzar_aislado.py --debug`;
   - conectar Playwright a `http://127.0.0.1:9333` y tomar la página de `127.0.0.1:42011`;
   - abrir los PDF con `SingleInstance("extraer_pdfs_e2e")._send([ruta])`.
   - Las pestañas se cierran con su botón (`.tab.is-active .tab__close`). `Ctrl+W` en el visor es
     «ajustar al ancho».
5. **OCR, sin ventana:**
   - poner `models.BUNDLED_DIR` en `assets/ocr_models` de la instalación (solo lectura) y
     `models.USER_DIR` en una carpeta temporal, para no usar ni descargar en la carpeta real;
   - pasar páginas a imagen con `render(...).to_numpy()` (el proyecto no tiene Pillow);
   - medir `OCRProcessor.process_page(doc, n, force_ocr=True)` y la memoria del proceso
     (`K32GetProcessMemoryInfo`: `PrivateUsage` y `PeakPagefileUsage` para la privada,
     `WorkingSetSize` y `PeakWorkingSetSize` para la RAM). En ctypes hay que declarar `restype` y
     `argtypes` con `HANDLE`, o devuelve ceros;
   - la orientación se mide con `image_correction(small, probe)`, que es lo que usa la app, no con
     `detect_orientation`;
   - cada variante en un proceso aparte, porque `OPENBLAS_NUM_THREADS` se lee al importar `numpy`.
   - Las opciones de onnxruntime se probaron sustituyendo `ort.SessionOptions` desde el script, sin
     cambiar el código.
6. **Comprobar al final** que no cambió ningún archivo de `~/.extraer_pdfs_*.json` ni de
   `~/.pdf_manager`.
