# Idiomas

La app está en **español** e **inglés**: la interfaz, los mensajes de Python y la Ayuda. El idioma
se elige al instalar y se cambia en **Configuración → Apariencia → Idioma**; el cambio se aplica la
próxima vez que se abre la app (o se recarga la página, en el navegador).

## Qué idioma se usa

Por orden, el primero que haya:

1. El elegido en Configuración (`language` en `~/.pdf_manager/settings.json`).
2. El del instalador: `{app}\defaults.ini`, sección `[app]`, clave `language` (solo en la app
   instalada; lo escribe `installer/web/setup.iss`, sección `[INI]`).
3. El del sistema: `navigator.language` (`es*` → español; cualquier otro → inglés).

`Settings.language` (`app/backend/settings.py`) resuelve 1 y 2; si no hay ninguno devuelve `None` y
la ventana usa el del sistema y lo guarda, para que Python y la ventana coincidan desde el primer
arranque.

## La interfaz (`app/ui/src/texts`)

- Un catálogo por idioma, `texts/es/` y `texts/en/`, con los mismos archivos y las mismas claves:
  cada archivo en inglés termina en `satisfies Texts['…']`, así que `pnpm check` falla si falta o
  sobra una clave.
- `texts/index.ts` elige el catálogo **al cargar la página**, antes de montar nada: lo guardado en
  `localStorage` (`language`) o, si no hay, el del sistema. Exporta `t` (el catálogo), `language` y
  `locale` (para `toLocaleString`, fechas y números).
- Como la ventana elige antes de preguntarle a Python, `main.ts` compara al arrancar con
  `app.settings().language`: si difieren (por ejemplo, el instalador dijo inglés en un Windows en
  español), guarda el de Python en `localStorage` y recarga una vez. Si `localStorage` no
  funciona, no recarga: sigue con el del sistema.
- Luego llama a `app.use_language` para que Python hable el mismo idioma que la ventana.
- Cambiar el idioma en Configuración lo guarda en los dos sitios (`app.set_preference` y
  `localStorage`) y avisa de que se aplicará al volver a abrir: cambiar el catálogo en caliente
  obligaría a que cada texto fuera reactivo.

Regla: **ningún texto visible escrito dentro de un componente**; siempre en los dos catálogos.

## Python (`src/pdf_core/i18n.py`)

- **El texto en español es la clave.** El código escribe los mensajes en español, como siempre, y
  `src/pdf_core/i18n_en.py` (`MESSAGES`) tiene su versión en inglés.
- `tr("Archivo {} de {}: {}", i, n, nombre)`: traduce la plantilla y luego rellena los `{}`. Se usa
  donde se arma un texto que llega a la ventana (registro de Extraer, etiquetas, avisos de la IA).
- `translate(mensaje)`: traduce un mensaje ya armado. Busca primero una entrada exacta y, si no,
  una plantilla que encaje (`"No se pudo leer {}: {}"`), y traduce también lo que va dentro de
  cada `{}` (así «No se pudo leer a.pdf: Contraseña incorrecta» queda entero en inglés).
- `Registry.dispatch` (`app/backend/rpc.py`) aplica `translate` a todos los `UserError` y errores
  inesperados: los servicios lanzan sus errores en español sin pensar en el idioma.
- Lo que no está en `MESSAGES` sale en español (nunca un error).
- Las respuestas de la IA: el prompt del agente pide responder en el idioma de la interfaz.

`tests/test_i18n.py` recorre el código con `ast` y falla si un `tr(...)` o un `UserError(...)` con
texto literal no tiene su entrada en `MESSAGES`, o si una traducción no tiene los mismos `{}`.

## La Ayuda

Las guías en inglés están en `src/assets/ayuda/en/`, **con los mismos nombres de archivo** que las
de español (así los enlaces `ayuda:…` funcionan igual). `HelpService` usa esa carpeta si el idioma
no es español y existe; las imágenes salen de `src/assets/ayuda_img/`, compartidas (son capturas
de la interfaz en español). Un test comprueba que las dos carpetas tienen las mismas guías.

## El instalador

`installer/web/setup.iss` tiene los idiomas `es` y `en` (`[Languages]`): Inno Setup pregunta cuál al
empezar, proponiendo el de Windows, y muestra el asistente en ese idioma (los textos propios están
en `[CustomMessages]`). El nombre del idioma es el código que escribe en `defaults.ini`. Al
desinstalar se borra `defaults.ini`; lo elegido en Configuración se queda en el perfil.

## Agregar un idioma

1. `app/ui/src/texts/<código>/` con todos los archivos (copiar `en/`), y añadirlo a `CATALOGS` y a
   `systemLanguage()` en `texts/index.ts` y a la lista del selector de Configuración.
2. `LANGUAGES` en `app/backend/settings.py`.
3. Un `i18n_<código>.py` y elegirlo en `pdf_core/i18n.py`.
4. `src/assets/ayuda/<código>/` con las guías.
5. El idioma en `[Languages]` y sus `[CustomMessages]` en `setup.iss`.

## Pendiente

- Las capturas de la Ayuda en inglés muestran la interfaz en español.
- Algunos errores internos de la ventana de escritorio (`lib/native.ts`) y las palabras clave de
  ejemplo de Extraer siguen en español.
