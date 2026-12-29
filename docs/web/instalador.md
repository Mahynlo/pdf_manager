# Ejecutable e instalador de la versión web

```
.\installer\web\build.ps1                       # ejecutable + instalador
.\installer\web\build.ps1 -SkipInstaller        # solo el ejecutable
.\installer\web\build.ps1 -Version 0.1.29-web   # otra versión que la de app\__init__.py
```

1. **pnpm** compila la interfaz (`app\ui` → `app\ui\dist`, ver [svelte.md](svelte.md)).
   - Hace falta tener Node.js y pnpm instalados; si falta pnpm, el script se detiene.
   - Después comprueba que `THIRD_PARTY_LICENSES.txt` está al día ([licencias.md](licencias.md)); si no, se detiene.
2. **PyInstaller** genera `dist\web\ExtraerPDFs\`, con `ExtraerPDFs.exe` y su carpeta `_internal`.
   - Se ejecuta con `uv run --with pyinstaller`, así no hace falta añadirlo a las dependencias del proyecto.
   - No usa archivo `.spec` (están en `.gitignore`): las opciones están en el propio script.
3. **Inno Setup 6** compila `installer\web\setup.iss` en `dist\ExtraerPDFs_Web_Setup_<versión>.exe`.
   - La versión es `APP_VERSION` de `app\__init__.py` (también se ve en Ajustes). Va aparte de
     `pyproject.toml`, que solo admite versiones PEP 440 (`0.1.29-web` no lo es).
   - Si Inno Setup no está instalado, el script indica el comando para compilarlo después.

`build\` y `dist\` están en `.gitignore`.

## Qué va dentro

| Recurso | Ruta en `_internal` | Lo usa |
|---|---|---|
| `app\ui\dist` | `app\ui\dist` | La ventana (`app.UI_DIST_DIR`) |
| `src\assets\ayuda`, `ayuda_img` | Las mismas | Pestaña Ayuda (`services/help.py`) |
| `src\assets\ocr_models` | `assets\ocr_models` | Modelos de OCR de PaddleOCR (`pdf_core/ocr/models.py` los busca dos carpetas por encima de su archivo). Los `.onnx` son un componente opcional del instalador |
| Módulos de `pdf_core` | Dentro del ejecutable | Todo el backend |
| `LICENSE`, `NOTICE`, `THIRD_PARTY_LICENSES.txt` | Junto al `.exe`, fuera de `_internal` | Quien quiera leerlas ([licencias.md](licencias.md)) |

Empaquetada, `app.PROJECT_ROOT` es la carpeta `_internal`, dentro de Archivos de programa, donde no se
puede escribir. Por eso lo que se escribe va siempre a la carpeta del usuario:
- preferencias, registro y datos de WebView2 en `~/.pdf_manager`;
- recientes, leyendas y perfiles en `~/.extraer_pdfs_*.json`;
- la carpeta de destino de «Extraer», que si no puede crear `storage\temp` usa «Documentos».

El ejecutable ocupa unos 158 MB. Lo que más pesa:
- los modelos de OCR (37 MB) y onnxruntime (32 MB);
- PDFium para Python (`pypdfium2`, unos 7 MB);
- la interfaz (5,6 MB), casi toda el motor PDFium del visor (`pdfium.wasm`, ver [embedpdf.md](embedpdf.md));
- NumPy con su OpenBLAS, que PyInstaller copia dos veces (en la raíz y en `numpy.libs`, 20 MB cada una):
  quitar el duplicado ahorraría otros 20 MB.

Antes ocupaba 420 MB: onnxtr arrastraba OpenCV (99 MB) y SciPy (~89 MB). El OCR ya no los usa
(ver [modulos-python.md](modulos-python.md)).

## Opciones del instalador

| Página | Opciones |
|---|---|
| Idioma (antes del asistente) | **Español** o **English**, propone el de Windows. Es el idioma del asistente y el de la app (`{app}\defaults.ini`) hasta que se elija otro en Configuración; ver [idiomas.md](idiomas.md) |
| Bienvenida | Imagen propia y qué hace la app; si la versión lleva `beta`, avisa de que es de pruebas |
| Componentes | **Completa** (por defecto: con los modelos de OCR, funciona sin internet), **Compacta** (sin ellos) o **Personalizada** |
| Tareas | Acceso directo en el escritorio (desmarcado) y «Abrir con» para los PDF (marcado) |

**Sin los modelos de OCR** (unos 38 MB menos) la app los descarga la primera vez que se usa el OCR, en el
visor o en Extraer (`pdf_core/ocr/models.py`, `services/ocr_models.py`):
- a `%USERPROFILE%\.pdf_manager\ocr_models`, porque en Archivos de programa no se puede escribir;
- de este repositorio y de la versión instalada: primero de su Release en GitHub (el workflow sube ahí
  los `.onnx` de `src/assets/ocr_models` junto al instalador) y, si no están, de esa carpeta en la
  etiqueta de la versión (`raw.githubusercontent.com`). Así cada versión tiene siempre sus modelos;
- comprobando la suma SHA-256 de cada archivo: tiene que ser el mismo que lleva el instalador (una
  prueba compara `MODELS` con `src/assets/ocr_models`);
- la ventana muestra el progreso en la barra de estado; sin conexión, avisa y el OCR se puede volver a
  intentar.

Los modelos se buscan primero junto a la app y después en la carpeta del usuario. Reinstalar sin el
componente borra los de una instalación completa anterior (`[InstallDelete]`); desinstalar no borra los
descargados, igual que las preferencias.

Las imágenes del asistente están en `installer/web/images/` (100 % y 200 % de escala). Se generan con
`uv run --no-project --with pillow python installer/web/make_images.py` a partir del logo y del rojo
de la marca; solo hay que regenerarlas si cambian.

## «Abrir con» e instancia única

El ejecutable recibe las rutas como argumentos.
Las lee `pdf_core.launch_args`, que también acepta la variable `EXTRAR_PDF_PATH` del launcher.

Si ya hay una ventana abierta, `app/single_instance.py` le pasa los PDF por una tubería con nombre del
usuario y la nueva instancia sale; la ventana abre los PDF y pasa al frente.

El instalador registra:
- el ProgID `ExtraerPdfs.Web.PdfFile`;
- la entrada `Applications\ExtraerPDFs.exe`;
- las capacidades de la app;
- y, si se marca la tarea, la entrada en «Abrir con» de `.pdf`. No cambia el programa predeterminado.

## En GitHub Actions

`.github/workflows/build-web.yml` hace lo mismo en un runner de Windows (con Inno Setup, que allí sí
se instala):
- **tag `vX.Y.Z-web`** (p. ej. `v0.1.30-beta-web`): compila, sube el instalador como artefacto y crea
  una Release (prerelease si la versión lleva `-beta`, ver [versiones.md](versiones.md#nombres-de-versión)). El tag tiene que coincidir con `APP_VERSION`, y `CHANGELOG.md`
  tiene que tener la sección de esa versión (son las notas de la Release): si no, falla antes de
  compilar. Ver [versiones.md](versiones.md);
- **Actions → Run workflow**: solo el artefacto, sin Release.

## Convivencia con la versión Flet

El instalador web tiene otro `AppId`, otra carpeta (`Extraer PDFs Web`) y otro ProgID, así las dos
versiones se pueden instalar a la vez. Flet ya no tendrá versiones nuevas (la 0.1.28 fue la última).

Para que la web reemplace una instalación de Flet hay dos opciones:
- usar en `installer\web\setup.iss` su `AppId` (`{A3F2C1D0-8B4E-4F9A-B6C2-1D3E5F7A9B0C}`), para que instalar la web actualice la instalación existente;
- desinstalar antes la versión Flet.

## Comprobado

- `build.ps1 -SkipInstaller` genera el ejecutable.
- El ejecutable arranca con un PDF como argumento y lo abre.
- Una segunda ejecución con otro PDF se lo pasa a la primera ventana y sale en menos de 1 s.
- Se cierra sin errores en el registro.
- El OCR y la corrección de orientación funcionan dentro del ejecutable (página de prueba: 165 palabras
  en 3,4 s; la página al revés se detecta y se gira 180°).
- El visor con EmbedPDF funciona igual que en desarrollo: carga `pdfium.wasm` desde el paquete, sin
  internet; tres PDF abiertos a la vez dibujan sus páginas; girar una página recarga el documento; cerrar
  la pestaña activa deja bien la siguiente. Sin errores de JavaScript.

Con el instalador de `v0.1.29-web` (generado por el workflow `build-web.yml`; en el equipo de
desarrollo no se instala Inno Setup):
- el instalador ocupa unos 72-74 MB y la aplicación instalada, 192 MB;
- «Abrir con» desde el Explorador y los modelos de OCR funcionan.
