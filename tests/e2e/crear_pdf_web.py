"""E2E de «Crear PDF» en la versión web: editor, errores, plantillas, imágenes, visor y móvil.

    uv run --with playwright python tests/e2e/crear_pdf_web.py

Necesita la versión web servida (`pnpm build:web` y `pnpm preview:web` en app/ui).
"""
from playwright.sync_api import sync_playwright

from common import OUT, args, check, finish, new_page, png, set_code

opts = args(__doc__)
URL = opts.url


def go(page, path="/"):
    page.goto(URL + path)
    page.locator(".tool-page:visible, .home-card:visible, .create:visible").first.wait_for(timeout=120_000)
    page.wait_for_timeout(500)


def pages_shown(page, n, timeout=30_000):
    page.wait_for_function(f"() => document.querySelectorAll('.create__page').length === {n}", timeout=timeout)


def template(page, name):
    page.get_by_role("button", name="Plantillas").click()
    page.get_by_text(name, exact=True).click()


with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=not opts.headed)

    ctx, page = new_page(b)
    go(page)
    card = page.locator(".home-card", has_text="Crear PDF con código")
    check("Inicio: tarjeta", card.count() == 1)
    card.click()
    page.locator(".create .cm-editor").wait_for(timeout=60_000)
    check("dirección /crear", page.url.endswith("/crear"), page.url)
    pages_shown(page, 1, 60_000)
    check("plantilla de bienvenida: 1 página", page.locator(".create__preview-status").inner_text().strip() == "1 página")
    page.screenshot(path=OUT / "crear-bienvenida.png")
    keys = page.locator(".cm-x-key").all_inner_texts()
    check("claves coloreadas", all(k in keys for k in ("info", "content", "text", "pageSize")), keys[:8])
    check("textos coloreados", page.locator(".cm-x-string").count() > 5)

    # Error de sintaxis: marcado con línea y columna; la vista previa se queda con la anterior.
    set_code(page, "{\n  content: [ 'Hola'\n  pageSize: 'A4',\n}")
    page.locator(".create__problem").wait_for(timeout=10_000)
    msg = page.locator(".create__problem-text").inner_text()
    check("error de sintaxis con línea, traducido", msg.startswith("Línea 3, columna 3: no se esperaba «p»"), msg)
    check("marca en el editor", page.locator(".cm-lintRange-error, .cm-lint-marker-error").count() >= 1)
    check("vista previa anterior atenuada", page.locator(".create__pages.is-stale").count() == 1)
    page.get_by_role("button", name="Ir al error").click()

    # Corregido, con número de página en el pie y dos páginas.
    set_code(page, "{ footer: { text: 'Pág. {page} de {pages}', alignment: 'center' },\n"
                   "  content: ['Hola', { text: 'Segunda', pageBreak: 'before' }] }")
    pages_shown(page, 2)
    check("sin error al corregir", page.locator(".create__problem").count() == 0)
    check("2 páginas", "2 páginas" in page.locator(".create__preview-status").inner_text())

    # Una imagen de internet: no se descarga.
    set_code(page, "{ content: [{ image: 'https://example.com/a.png' }] }")
    page.locator(".create__problem").wait_for(timeout=10_000)
    check("imagen de internet rechazada", "no se descargan" in page.locator(".create__problem-text").inner_text())

    # Fuente desconocida: error de pdfmake.
    set_code(page, "{ content: ['x'], defaultStyle: { font: 'Arial' } }")
    page.wait_for_function("() => document.querySelector('.create__problem-text')?.textContent.includes('pdfmake')", timeout=15_000)
    check("error de pdfmake", "pdfmake no pudo" in page.locator(".create__problem-text").inner_text(),
          page.locator(".create__problem-text").inner_text())

    # Las cuatro fuentes.
    set_code(page, "{ content: [{ text: 'Roboto ñ', font: 'Roboto' }, { text: 'Helvetica ñ', font: 'Helvetica' },"
                   " { text: 'Times ñ', font: 'Times' }, { text: 'Courier ñ', font: 'Courier', bold: true }] }")
    pages_shown(page, 1)
    page.wait_for_timeout(500)
    check("las cuatro fuentes", page.locator(".create__problem").count() == 0)

    # Sugerencias de propiedades.
    set_code(page, "{ ")
    page.keyboard.type("pageOr")
    page.locator(".cm-tooltip-autocomplete").wait_for(timeout=5000)
    check("sugiere pageOrientation", "pageOrientation" in page.locator(".cm-tooltip-autocomplete").inner_text())
    page.keyboard.press("Escape")

    # Plantillas.
    template(page, "Factura")
    pages_shown(page, 1)
    page.wait_for_timeout(800)
    check("plantilla factura sin error", page.locator(".create__problem").count() == 0)
    template(page, "Informe con índice")
    pages_shown(page, 4)
    check("plantilla informe: 4 páginas con índice", page.locator(".create__problem").count() == 0)
    template(page, "Carta")
    pages_shown(page, 1)
    page.wait_for_timeout(600)
    check("plantilla carta sin error", page.locator(".create__problem").count() == 0)
    template(page, "Factura")
    page.wait_for_timeout(600)

    # Insertar imagen: queda como etiqueta y sale en el PDF.
    red = png("rojo.png", b"\xd3\x2f\x2f")
    page.locator(".create__editor .cm-content").click()
    page.keyboard.press("Control+End")
    with page.expect_file_chooser() as chooser:
        page.get_by_role("button", name="Insertar imagen").click()
    chooser.value.set_files(str(red))
    page.locator(".cm-x-image").wait_for(timeout=10_000)
    check("imagen como etiqueta", "imagen" in page.locator(".cm-x-image").first.inner_text())
    set_code(page, "{ content: [ 'Logo:' ] }")
    page.keyboard.press("Control+End")
    for _ in range(3):
        page.keyboard.press("ArrowLeft")
    page.keyboard.insert_text(", ")
    with page.expect_file_chooser() as chooser:
        page.get_by_role("button", name="Insertar imagen").click()
    chooser.value.set_files(str(red))
    page.locator(".cm-x-image").wait_for(timeout=10_000)
    page.wait_for_timeout(1500)
    check("imagen en el PDF sin error", page.locator(".create__problem").count() == 0,
          page.locator(".create__problem-text").all_inner_texts())

    # Abrir en el visor: documento nuevo con el título.
    template(page, "Factura")
    page.wait_for_timeout(800)
    page.get_by_role("button", name="Abrir en el visor").click()
    page.wait_for_function("() => document.querySelectorAll('.pdf-page').length > 0", timeout=60_000)
    tabs = page.locator(".tab").all_inner_texts()
    check("abierto en el visor", any("FACTURA" in x for x in tabs), tabs)

    # El código se recuerda al recargar.
    go(page, "/crear")
    page.locator(".create .cm-editor").wait_for(timeout=60_000)
    page.wait_for_timeout(500)
    check("código recordado", "FACTURA" in page.locator(".cm-content").inner_text().upper())
    ctx.close()

    # Móvil en inglés: pestañas.
    ctx, page = new_page(b, "en-US", width=360)
    go(page, "/crear")
    page.locator(".create .cm-editor").wait_for(timeout=60_000)
    check("en: título", page.get_by_text("Create PDF", exact=True).count() >= 1)
    check("móvil: vista previa oculta", not page.locator(".create__preview").is_visible())
    page.get_by_role("tab", name="Preview").click()
    page.wait_for_function("() => document.querySelectorAll('.create__page').length >= 1", timeout=60_000)
    check("móvil: vista previa", page.locator(".create__page").first.is_visible())
    over = page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")
    check("móvil: sin desborde horizontal", not over)
    page.screenshot(path=OUT / "crear-movil.png")
    ctx.close()
    b.close()

finish()
