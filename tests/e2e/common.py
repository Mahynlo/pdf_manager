"""Lo que comparten las pruebas e2e: resultados, perfiles nuevos de Edge, imágenes de prueba.

Las pruebas e2e no forman parte de `uv run pytest` (sus archivos no empiezan por `test_`) y
Playwright no es una dependencia del proyecto: se ejecutan con `uv run --with playwright`.
Ver tests/e2e/README.md.
"""
import argparse
import struct
import sys
import tempfile
import zlib
from pathlib import Path

# En Windows, con la salida redirigida, Python escribe en cp1252 y falla con «→» o «×».
sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[2]
WEB_URL = "http://localhost:5174"  # `pnpm preview:web` (app/ui/vite.config.ts)

# Capturas e imágenes generadas: fuera del repo.
OUT = Path(tempfile.gettempdir()) / "pdf_manager_e2e"
OUT.mkdir(exist_ok=True)

results: list[bool] = []
errors: list[str] = []


def args(description: str) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--url", default=WEB_URL, help=f"dirección de la versión web (por defecto {WEB_URL})")
    parser.add_argument("--headed", action="store_true", help="mostrar la ventana de Edge")
    return parser.parse_args()


def check(name: str, ok, detail="") -> None:
    results.append(bool(ok))
    print(("OK  " if ok else "FAIL"), name, "" if ok else detail, flush=True)


def png(name: str, rgb: bytes, w=40, h=20) -> Path:
    """Un PNG de un color, generado aquí (nunca imágenes de la persona)."""
    raw = b"".join(b"\x00" + rgb * w for _ in range(h))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    path = OUT / name
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
    return path


def watch(page) -> None:
    """Junta los errores de JavaScript de la página."""
    page.on("console", lambda m: m.type == "error" and errors.append(m.text))
    page.on("pageerror", lambda e: errors.append(str(e)))


def new_page(browser, locale="es-ES", width=1440, height=900):
    """Un perfil nuevo (sin datos guardados) y sin los selectores de archivos del sistema, para que
    «Insertar imagen» use el <input type=file> que Playwright puede rellenar."""
    ctx = browser.new_context(locale=locale, viewport={"width": width, "height": height})
    ctx.add_init_script("delete window.showOpenFilePicker; delete window.showSaveFilePicker; delete window.showDirectoryPicker;")
    page = ctx.new_page()
    watch(page)
    return ctx, page


def code(page) -> str:
    """El texto del editor de «Crear PDF» (CodeMirror 6.44 guarda la vista en cmTile)."""
    return page.evaluate("() => document.querySelector('.cm-content').cmTile.view.state.doc.toString()")


def set_code(page, text: str) -> None:
    page.locator(".create__editor .cm-content").click()
    page.keyboard.press("Control+A")
    page.keyboard.press("Delete")
    page.keyboard.insert_text(text)


def finish() -> None:
    relevant = [e for e in errors if "favicon" not in e]
    check("sin errores en la consola", not relevant, "; ".join(relevant[:5]))
    print(f"{sum(results)}/{len(results)}  (capturas en {OUT})")
    sys.exit(0 if all(results) else 1)
