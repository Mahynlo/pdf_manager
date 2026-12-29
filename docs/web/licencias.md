# Licencias

La app se publica con licencia **Apache 2.0** ([`LICENSE`](../../LICENSE), [`NOTICE`](../../NOTICE)). Lo
que lleva de otros proyectos conserva la suya, y casi todas piden que su texto acompañe a la app al
distribuirla. Esos textos están en [`THIRD_PARTY_LICENSES.txt`](../../THIRD_PARTY_LICENSES.txt).

## Al añadir o actualizar una dependencia

```
uv run python installer/licenses.py           # vuelve a generar el archivo
uv run python installer/licenses.py --check   # comprueba que está al día
```

El archivo **se guarda en el repositorio**: la versión de navegador se compila en Netlify, donde no están
instalados los paquetes de Python. Si queda atrás, falla `tests/test_licenses.py`, y `build.ps1` se
detiene antes de generar el ejecutable.

- **Qué entra:** las dependencias de `pyproject.toml` y de `app/ui/package.json`, con las suyas (no las
  herramientas de compilación, `BUILD_ONLY`), y lo que no es un paquete (`OTHER`): Python, el SDK de
  WebView2, los modelos de PaddleOCR, Roboto, Emscripten y el arranque de PyInstaller.
- **Lo que añade PyInstaller** sin ser dependencia de la app (`setuptools`, `pygments`, `pytest`) también
  está. La prueba no lo detecta: al actualizar PyInstaller o las dependencias, mirar qué paquetes salen en
  `build/pyinstaller-web/ExtraerPDFs/PYZ-00.toc`.
- **De dónde sale el texto:** del paquete instalado. Si no lo trae, de
  [`installer/license_texts`](../../installer/license_texts), copiado de su repositorio oficial.
- **Si nadie publica el texto** (`STANDARD`: cinco paquetes pequeños de npm que solo declaran «MIT» o
  «ISC»), se pone el estándar con el nombre de su autor, y se dice.
- **Si falta alguno**, el script se detiene y dice cuál.
- **Licencias que no se admiten:** GPL y AGPL (lo comprueba la prueba). PyInstaller es GPL, pero con una
  excepción que permite distribuir su arranque con cualquier programa.

La lista corta de Ajustes (`tools/settings/licenses.ts`) se mantiene a mano.

## Dónde van

| Versión | `LICENSE`, `NOTICE` y `THIRD_PARTY_LICENSES.txt` |
|---|---|
| Interfaz (las dos versiones) | En la raíz de lo compilado ([`app/ui/legal.ts`](../../app/ui/legal.ts)). **Ajustes → Licencias de terceros… → Ver los textos completos** los lee de ahí |
| Escritorio | Además, junto a `ExtraerPDFs.exe` (`build.ps1`); el instalador copia toda la carpeta |
| Navegador | `/LICENSE`, `/NOTICE` y `/THIRD_PARTY_LICENSES.txt`; solo se descargan al pedirlos |

En el navegador, NumPy y PDFium para Python son otra compilación: los textos propios de esa van dentro de
sus wheels.

La versión Flet (0.1.28, rama `Flet`) va aparte: usaba PyMuPDF, que es AGPL.
