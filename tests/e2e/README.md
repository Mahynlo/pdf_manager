# Pruebas e2e

Recorren la app como una persona: hacen clic, escriben y miran el resultado en el editor, en la
vista previa y en el visor. Usan [Playwright](https://playwright.dev/python/) para Python con el
Edge del sistema.

**No son parte de `uv run pytest`.** Sus archivos no empiezan por `test_`, así que pytest no los
recoge. Necesitan la app en marcha y Edge, y harían lenta la batería normal.

**Playwright no es una dependencia del proyecto.** No está en `pyproject.toml` ni en `uv.lock`:
`uv run --with playwright` lo instala en un entorno temporal solo para esa ejecución. Tampoco hace
falta `playwright install`, porque se usa el Edge que ya trae Windows (`channel="msedge"`).

Las capturas y las imágenes de prueba se guardan en la carpeta temporal del sistema
(`%TEMP%\pdf_manager_e2e`), nunca en el repo. El script dice dónde al terminar.

## Versión web

Primero compila y sirve la versión web (desde `app/ui`, en otra terminal):

```powershell
pnpm build:web
pnpm preview:web      # http://localhost:5174
```

Después, desde la raíz del repo:

```powershell
uv run --with playwright python tests/e2e/crear_pdf_web.py
uv run --with playwright python tests/e2e/crear_pdf_diseno_web.py
uv run --with playwright python tests/e2e/crear_pdf_usuario_web.py
```

Opciones de los dos scripts:

- `--url http://localhost:XXXX` sirve si la versión web está en otro puerto.
- `--headed` muestra la ventana de Edge.

Cada recorrido abre un perfil de Edge nuevo, sin nada guardado. Además quita los selectores de
archivos del sistema para que «Insertar imagen» use un `<input type=file>`, que Playwright sí
puede rellenar.

| Script | Qué recorre |
|---|---|
| `crear_pdf_web.py` | «Crear PDF» con código: colores del editor, errores con línea y columna, imágenes de internet rechazadas, fuentes, sugerencias, plantillas, insertar imagen, abrir en el visor, recordar el código y el móvil en inglés |
| `crear_pdf_usuario_web.py` | Como una persona: un documento en blanco hecho solo con el panel Diseño tocando cada control, el PDF guardado desde el visor y leído con PDFium (texto, metadatos, tamaño de página, fuente, encabezado), cada plantilla editada, abrir y guardar el código (Ctrl+S, la marca de cambios, recargar, un archivo que no es texto) y el aviso de almacenamiento lleno |
| `crear_pdf_diseno_web.py` | El panel Diseño: estructura, editar textos (solo cambia ese trozo del código), negrita y color, añadir, mover, duplicar y eliminar bloques, lista, tabla, página, imagen, `Ctrl+Z`, el seguimiento entre cursor y bloque, comentarios intactos, error de sintaxis, «Convertir» y el móvil |

`memoria_web.py` comprueba que la memoria se devuelve y que todo sigue funcionando después: el motor PDFium
se renueva al cerrar un PDF grande, los sellos (estándar, de texto y propios) se siguen colocando, y los
modelos del OCR se sueltan sin uso y vuelven a cargarse.

```powershell
uv run --with playwright python tests/e2e/memoria_web.py
```

`recursos_web.py` cuenta las descargas reales: la segunda visita y el segundo OCR no descargan nada, lo que se
elimina en Ajustes se vuelve a descargar al hacer falta, un archivo que no es el esperado no se guarda, y
la app arranca aunque el navegador no deje guardar.

```powershell
uv run --with playwright python tests/e2e/recursos_web.py
```

`licencias_web.py` abre los textos de las licencias en Ajustes, en ancho y en móvil, y comprueba que la web los sirve.

```powershell
uv run --with playwright python tests/e2e/licencias_web.py
```

## Escritorio

Usa la app aislada para no tocar la tuya:

- el puerto 42011, en lugar del 42001;
- otra instancia única;
- los datos, los recientes, los ajustes y los sellos en una carpeta temporal.

Puedes tener tu app abierta mientras tanto.

```powershell
uv run python tests/e2e/lanzar_aislado.py        # deja la ventana abierta
uv run --with playwright python tests/e2e/crear_pdf_escritorio.py
```

Al terminar, cierra la ventana aislada.

`crear_pdf_escritorio.py` comprueba en WebView2, con la CSP real:

- el servicio `create` de Python está conectado (sin abrir sus diálogos nativos) y el menú Archivo;
- la plantilla del informe sale en 4 páginas;
- un cambio de título hecho en el panel Diseño llega al código;
- el PDF se abre en el visor.

## Lo que no cubren

- Los diálogos nativos de Windows (abrir, guardar, imprimir): se prueban a mano.
- Firefox y Safari.
