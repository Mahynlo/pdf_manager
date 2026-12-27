# Diseño: paleta, medidas, estilo e Inicio

Los colores están **todos** en [`app/ui/src/styles/tokens.css`](../../app/ui/src/styles/tokens.css), como
variables CSS, y el tema oscuro las redefine bajo `:root[data-theme="dark"]`. Los componentes usan solo
esos nombres: un color suelto (`#2563EB`) en un `.css` o `.svelte` no cambia con el tema. Excepción: lo
que imita el papel (la página blanca, el modo noche del visor) y los colores que elige el usuario
(resaltados, sellos, censura).

## Paleta

| Grupo | Tokens | Claro | Oscuro | Para qué |
|---|---|---|---|---|
| Neutros | `--bg-header`, `--bg-base`, `--bg-sidebar`, `--bg-card`, `--bg-subtle` | pizarra muy clara (`#EEF2F6` → `#FFFFFF`) | pizarra oscura (`#0B0F15` → `#19202A`) | fondos, de atrás hacia delante |
| Texto | `--text-primary`, `--text-secondary`, `--text-muted` | `#0F172A`, `#475569`, `#64748B` | `#F1F5F9`, `#CBD5E1`, `#94A3B8` | todos con contraste ≥ 4,5 sobre las tarjetas |
| Bordes | `--border-light`, `--border`, `--border-strong` | `#E2E8F0`, `#D5DCE5`, `#94A3B8` | `#263141`, `#334155`, `#52617A` | separadores, campos, bordes al pasar |
| Acento | `--accent` (+ `-hover`, `-pressed`, `-light`), `--bg-selected` | azul `#2563EB` | azul `#3B82F6` | botón principal, selección, foco, enlaces |
| Marca | `--brand`, `--brand-bg` | rojo `#D32F2F` | `#F87171` | el botón «Extraer PDFs» y los PDF de recientes |
| Estados | `--success`, `--warning`, `--danger`, `--gold` (+ `-bg`) | `#15803D`, `#D97706`, `#DC2626`, `#F59E0B` | tonos 400–500 | mensajes, botones de peligro, sellos |
| Herramientas | `--c-blue`, `--c-green`, `--c-amber`, `--c-orange`, `--c-teal`, `--c-violet`, `--c-slate` | tonos 600 | tonos 400 | el icono de cada herramienta |

El color de una herramienta se elige en [`shell/tools.ts`](../../app/ui/src/shell/tools.ts)
(`color: 'var(--c-blue)'`). Llega como `--c` a su tarjeta de Inicio y a su cabecera (`ToolHeader`): el
icono va en ese color sobre un fondo del mismo al 14–15 % (`color-mix`), así que vale para los dos temas
sin más.

Extraer azul, Combinar verde, OCR naranja, Imágenes a PDF verde azulado, Seguridad ámbar, Ayuda violeta y
Configuración gris: los mismos tonos que en las versiones anteriores, ajustados a la paleta.

### Colores de las anotaciones

No son de la interfaz: son los del PDF y no cambian con el tema. La paleta (14 colores en dos filas,
`t.viewer.annotations.presetColors`) y el estilo de cada herramienta están en
[`tools/viewer/annotations/styles.svelte.ts`](../../app/ui/src/tools/viewer/annotations/styles.svelte.ts).
Los paneles de estilo (`tools/viewer/style/`) sí usan los tokens; su vista previa del grosor y de la
letra va sobre blanco, como el papel.

## Medidas

En [`styles/base.css`](../../app/ui/src/styles/base.css):

* **Letra:** Segoe UI Variable (la de Windows), 13,5 px. Títulos de página 22–30 px en negrita, con
  el espaciado un poco cerrado. Los títulos de sección («Herramientas», «Archivos recientes», las
  leyendas de los grupos) van en 13–14 px seminegrita, sin mayúsculas.
* **Radios:** `--radius-sm` 6 px (etiquetas, teclas), `--radius` 8 px (filas de listas, botones
  pequeños, opciones de menú), 10 px (botones y campos), `--radius-lg` 12 px (botones grandes, avisos,
  menús, cajas), 14 px (iconos de herramienta), `--radius-xl` 16 px (tarjetas, diálogos, zonas grandes).
* **Sombras:** `--elev-1` en reposo, `--elev-2` al pasar por encima, `--elev-3` en lo que flota
  (menús, diálogos, avisos, paneles emergentes). `--shadow-1`/`--shadow-2` quedan solo por compatibilidad.
* **Rellenos «flat»:** `--fill` y `--fill-hover` (el color del texto al 6 % y al 10 %), el fondo de los
  botones sin variante, los campos y las cápsulas de pestañas.

## Estilo: HeroUI y React Aria

Toda la interfaz sigue el aspecto de [HeroUI](https://heroui.com) y las reglas de interacción de
[React Aria](https://react-aria.adobe.com), sin usar esas librerías (son de React): solo CSS propio y
Svelte. Los componentes comunes están en `components.css`; lo propio de cada pantalla, en su `.css`.

**Aspecto** (tokens en `tokens.css` y `base.css`):

* **Superficies sin borde:** la separación la da la sombra `--elev-1` (reposo), `--elev-2` (al pasar
  por encima) y `--elev-3` (lo que flota). Llevan un contorno de 1 px dentro de la sombra; en oscuro
  es un brillo interior, porque una sombra negra no se ve sobre fondo oscuro.
* **Esquinas amplias:** 16 px (`--radius-xl`) en tarjetas y zonas, 12–14 px en botones grandes e
  iconos.
* **Variantes «flat»:** etiquetas y fondos de icono con el color al 14–15 % y el texto del color, sin
  borde. Las etiquetas, en píldora.
* **Botón principal «shadow»:** una sombra del color del botón.
* **Teclas** (`.keycap`, `kbd` de la Ayuda): relieve con `--elev-1`, no con borde.
* **Títulos de sección** en 13–14 px seminegrita, sin mayúsculas.

**Componentes** (`components.css`):

| Componente | Cómo se ve |
|---|---|
| Botón (`.btn`) | «flat» gris (`--fill`), sin borde, 10 px de radio. `--primary` lleno con sombra del acento; `--success`/`--danger` llenos; `--ghost`/`--icon` sin fondo hasta pasar por encima |
| Campo (`.input`, `.select`, `.textarea`) | «flat» gris sin borde; al enfocar, fondo de tarjeta, borde y anillo del acento (en un campo el foco se ve siempre); inválido en rojo tenue |
| Casilla y opción (`.check`) | borde de 1,5 px, se llena del acento; al presionar encoge |
| Pestañas internas (`SubTabs`), grupos de opciones (`.segmented`), vistas de Crear PDF | cápsula gris con la elegida como tarjeta encima (`--elev-1`) |
| Tarjeta (`.card`), panel de pestañas | sin borde, 16 px, `--elev-1`. Dentro de algo que ya es tarjeta (panel del visor, diálogo) el panel de pestañas no lleva otra |
| Menú (`.menu`), panel emergente (`.popover`), barras flotantes del visor | sin borde, 12 px, `--elev-3`, entran con un leve zoom; la opción resaltada en `--fill-hover` |
| Diálogo (`.dialog`) | sin borde, 16 px, `--elev-3`, entra con un zoom de 0,95 a 1 y el fondo se oscurece con fundido |
| Aviso (`.toast`) | sin borde ni franja, 12 px, `--elev-3`; el tono va en el icono |
| Aviso dentro de una herramienta (`.banner`) | fondo del tono al 12 %, sin borde |

Las zonas de soltar y las vacías (`.empty`) mantienen el borde discontinuo: dice «suelta aquí». Las
barras fijas de la ventana (cabecera, barra del visor, paneles) siguen separadas por una línea fina
(`--border-light`), como en una app.

**Interacción:**

* **Presionar encoge** (`--press`, `scale(0.97)`), con transiciones de `--speed-surface` (0,25 s) y
  `--ease`. Sin movimiento con `prefers-reduced-motion`.
* **El foco solo se ve con teclado** (`:focus-visible`), nunca al hacer clic.
* **Lo de pasar el ratón** va en `@media (hover: hover)`: con el dedo no se queda nada marcado ni
  hace falta deshacerlo en `responsive.css`.
* **Listas** (como ListBox/GridList de React Aria): una sola parada del tabulador (la fila activa,
  `tabindex` 0 y las demás −1), flechas e Inicio/Fin para moverse, Intro o Espacio para abrir, Supr
  para quitar y la tecla de menú o Mayús+F10 para el menú contextual (bajo la fila). Los botones
  dentro de una fila son para el ratón y el dedo (`tabindex="-1"`); con teclado, sus atajos. Hoy:
  recientes de Inicio.
* **Pestañas** (como Tabs de React Aria, `SubTabs.svelte`): una sola parada del tabulador (la
  elegida), ← → para cambiar e Inicio/Fin para la primera y la última; cada pestaña apunta a su
  panel (`aria-controls`/`aria-labelledby`).
* **Lo nuevo** se escribe igual: hover en `@media (hover: hover)`, presionar con `--press`, superficies
  con `--elev-*` y rellenos con `--fill`, nunca un borde gris para separar.

## Cursores

* **Los del sistema** (`default`, `pointer`, `crosshair`, `move`, `*-resize` de bordes,
  `not-allowed`, `wait`) se usan tal cual: Windows los dibuja con el esquema y el tamaño de puntero
  que eligió la persona.
* **Los demás** van con los nuestros, de
  [`styles/cursors.css`](../../app/ui/src/styles/cursors.css): `var(--cursor-grab)`,
  `--cursor-grabbing`, `--cursor-copy`, `--cursor-zoom-in`, `--cursor-zoom-out`,
  `--cursor-col-resize` y `--cursor-row-resize`. Windows no trae esos cursores, y WebView2/Chromium
  dibuja los suyos, blancos y con un borde finísimo: sobre una página blanca se pierden. Los
  nuestros son SVG de 24 px al estilo de Windows (blancos con borde negro marcado), con la palabra
  de siempre como respaldo. Un cursor nuevo de esa lista se añade allí, no con la palabra suelta.
* **Texto («I»):** `--cursor-text`, negro con borde blanco. La de Windows invierte el color de lo
  que tiene debajo y sobre un gris medio desaparece. `cursors.css` la pone en los campos de texto,
  el editor de código y lo editable; en el visor, `viewer.css` en las herramientas de texto. A
  cambio no crece si se agranda el puntero de Windows. El texto que solo se lee y copia (Ayuda,
  mensajes) sigue con `auto`: la «I» del sistema sobre las letras y la flecha en el resto.
* **Por acción:** botones y enlaces `pointer`; lo deshabilitado `default`; en el visor, la mano
  (arrastrar la página), `--cursor-text` (seleccionar y marcar texto), `crosshair` (dibujar formas,
  campos, OCR, censura), `--cursor-copy` (colocar imagen, sello, firma o sello de texto) y la
  flecha (herramienta Puntero).

## Herramientas en beta

Una herramienta que todavía está en pruebas lleva `beta: true` en
[`shell/tools.ts`](../../app/ui/src/shell/tools.ts). Así sale la etiqueta «Beta»
([`BetaBadge.svelte`](../../app/ui/src/lib/components/BetaBadge.svelte), clase `.beta-badge`: píldora
en mayúsculas con los colores de aviso `--warning`/`--warning-bg`) en su tarjeta de Inicio, en el menú
de la marca y en su cabecera, con la explicación al pasar el ratón. Hoy: Crear PDF con código.

## Inicio

[`shell/Home.svelte`](../../app/ui/src/shell/Home.svelte) y el bloque «Inicio» de
[`styles/shell.css`](../../app/ui/src/styles/shell.css):

Con el estilo HeroUI (ver «Estilo»).

* **Recientes** a la izquierda (`RecentFiles.svelte`), con el tamaño y, en el escritorio, la carpeta
  (`documents.recent` da `size`). Es una lista con teclado (`role="listbox"`): flechas, Intro, Supr y
  menú contextual, como dice «Estilo».
* **Cabecera:** la etiqueta «Todo se procesa en tu equipo» (píldora «flat»), el título y una frase.
* **Abrir un documento:** zona con borde discontinuo y el botón **Abrir archivo** (`Ctrl+O`). Soltar
  archivos funciona en toda la ventana (`dropzone.ts`); la zona se resalta mientras se arrastra
  (`body.is-dropping`: borde y anillo del acento). Con pantalla táctil cambia el texto (no hay ni
  arrastrar ni `Ctrl`).
* **Herramientas:** cuadrícula de tarjetas sin borde (`repeat(auto-fill, minmax(240px, 1fr))`) con el
  icono, el título y una frase; al pasar por encima suben un poco y aparece una flecha, al presionar
  encogen.

En el móvil las tarjetas pasan a filas (icono a la izquierda), la zona de abrir pone el botón a todo el
ancho y los recientes van debajo. Con poca altura (móvil en horizontal) se quitan la etiqueta, la frase y
los formatos. Ver [responsive.md](responsive.md).

Lo que **no** se pone en Inicio: datos que la app no tiene o que no ayudan a decidir (versiones de
librerías, contadores, filtros para cinco herramientas).
