"""Lo que descarga la versión web se guarda, no se vuelve a descargar y se administra en Ajustes.

Cuenta las peticiones reales a la web: la segunda visita y el segundo OCR no descargan nada, lo que
se elimina en Ajustes se vuelve a descargar al hacer falta, y un archivo que no es el esperado no se guarda.

    uv run --with playwright python tests/e2e/recursos_web.py [--url …] [--headed]
"""
from common import OUT, args, check, errors, finish, new_page
from playwright.sync_api import sync_playwright

ARGS = args(__doc__)
URL = ARGS.url.rstrip("/")
HEAVY = {"base": ("/pyodide/pyodide.asm.wasm", "/pyodide/python_stdlib.zip", ".whl", "/backend.zip"),
         "viewer": ("/assets/pdfium-",), "ocr": ("/ocr_models/", "/onnx/ort-wasm-simd-threaded.wasm")}
STORED = "() => caches.open('pdfm-resources').then((c) => c.keys()).then((k) => k.length)"


def pdf():
    """Una página con texto dibujado, para el OCR."""
    text = b"BT /F 28 Tf 60 700 Td (Factura numero 1) Tj ET"
    objects = [b"<</Type/Catalog/Pages 2 0 R>>", b"<</Type/Pages/Count 1/Kids[3 0 R]>>",
               b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]/Contents 4 0 R/Resources<</Font<</F 5 0 R>>>>>>",
               b"<</Length %d>>stream\n%s\nendstream" % (len(text), text),
               b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>"]
    data, offsets = bytearray(b"%PDF-1.4\n"), []
    for number, body in enumerate(objects, 1):
        offsets.append(len(data))
        data += b"%d 0 obj\n%s\nendobj\n" % (number, body)
    start = len(data)
    data += b"xref\n0 6\n0000000000 65535 f \n" + b"".join(b"%010d 00000 n \n" % o for o in offsets)
    data += b"trailer<</Size 6/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF" % start
    path = OUT / "recursos.pdf"
    path.write_bytes(data)
    return path


with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=not ARGS.headed)
    ctx, page = new_page(browser)
    asked: list[str] = []
    ctx.on("request", lambda r: r.url.endswith(".js") or asked.append(r.url))

    def heavy(group: str) -> int:
        return sum(any(part in url for part in HEAVY[group]) for url in asked)

    def visit(path: str) -> None:
        asked.clear()
        page.goto(URL + path)
        page.locator(".tabs, .tab").first.wait_for(timeout=90_000)

    def row(group: str):
        return page.locator(f".resource[data-group={group}]")

    def state(group: str, text: str) -> bool:
        try:
            page.locator(".resources").scroll_into_view_if_needed()
            row(group).locator(".resource__state", has_text=text).wait_for(timeout=30_000)
            return True
        except Exception:
            return False

    def ocr(notice: str = "") -> str:
        """Reconoce la página y da su texto; con `notice`, espera antes ese aviso (se va a los 8 s)."""
        if not page.locator(".ocr-panel .btn--success").is_visible():
            page.locator(".viewer-rail").get_by_role("tab", name="OCR").click()
        page.locator(".ocr-panel .btn--success").click()
        if notice:
            page.locator(".toast", has_text=notice).first.wait_for()
        page.wait_for_timeout(300)
        page.wait_for_function("() => !document.querySelector('.ocr-panel .btn--success').disabled", timeout=60_000)
        return page.locator(".ocr-panel").inner_text() + page.locator(".ocr-panel textarea").first.input_value()

    def open_pdf() -> None:
        page.locator(".tab", has_text="Inicio").first.click()
        with page.expect_file_chooser() as chooser:
            page.locator(".home-open__button").click()
        chooser.value.set_files(pdf())
        page.locator(".pdf-page img").first.wait_for()

    def to_settings() -> None:
        page.locator(".tab", has_text="Ajustes").first.click(timeout=5000)

    def remove(group: str) -> None:
        row(group).get_by_role("button", name="Eliminar").click()
        page.locator("dialog[open]").get_by_role("button", name="Eliminar").click()

    # ── Primera visita y siguiente ──
    visit("/ajustes")
    check("primera visita: descarga la base", heavy("base") == 7, heavy("base"))
    check("primera visita: ni el visor ni el OCR", heavy("viewer") + heavy("ocr") == 0)
    check("Ajustes: la base está guardada", state("base", "Guardado · 19 MB"), row("base").inner_text())
    check("Ajustes: el OCR no está", state("ocr", "Sin descargar · 50 MB"), row("ocr").inner_text())
    page.evaluate("() => caches.open('pdfm-resources').then((c) => c.put('/resources/viejo', new Response('x')))")
    visit("/ajustes")
    check("segunda visita: no descarga nada pesado", heavy("base") == 0, asked)
    page.wait_for_timeout(1000)
    check("se quita lo de una versión anterior", page.evaluate("() => caches.match('/resources/viejo').then((r) => !r)"))

    # ── Un archivo que no es el esperado ──
    ctx.route("**/ocr_models/*", lambda r: r.fulfill(body=b"otra cosa"))
    row("ocr").get_by_role("button", name="Descargar").click()
    page.locator(".toast", has_text="No se pudo descargar").wait_for()
    check("un archivo distinto no se guarda", state("ocr", "Incompleto · 12 MB de 50 MB"), row("ocr").inner_text())
    ctx.unroute("**/ocr_models/*")

    # ── Descargar antes de usarlo ──
    asked.clear()
    row("ocr").get_by_role("button", name="Descargar").click()
    check("descargar el OCR desde Ajustes", state("ocr", "Guardado · 50 MB"), row("ocr").inner_text())
    check("solo baja lo que faltaba", heavy("ocr") == 3, asked)
    row("base").scroll_into_view_if_needed()
    page.screenshot(path=OUT / "recursos_ajustes.png")
    asked.clear()
    open_pdf()
    check("el visor se descarga al abrir un PDF", heavy("viewer") == 1, asked)
    check("OCR con lo ya guardado", "Factura" in ocr())
    check("el OCR no descarga nada", heavy("ocr") == 0, asked)

    # ── Eliminar, sin conexión, y volver a usarlo ──
    to_settings()
    check("al volver a Ajustes, el visor está guardado", state("viewer", "Guardado · 5 MB"), row("viewer").inner_text())
    remove("ocr")
    check("eliminar el OCR", state("ocr", "Sin descargar"), row("ocr").inner_text())
    check("queda guardado lo demás", page.evaluate(STORED) == 9, page.evaluate(STORED))
    visit("/")
    open_pdf()
    check("el visor no se vuelve a descargar", heavy("viewer") == 0, asked)
    known = len(errors)
    ctx.route("**/onnx/*.wasm", lambda r: r.abort())
    ocr(notice="Comprueba la conexión")
    check("OCR sin conexión: lo dice", True)
    del errors[known:]  # los del corte, provocados aquí
    ctx.unroute("**/onnx/*.wasm")
    text = ocr(notice="Descargando los modelos de OCR (50 MB)")
    check("OCR al volver la conexión, avisando de la descarga", "Factura" in text, text[:300])
    visit("/ajustes")
    check("el OCR vuelve a estar guardado", state("ocr", "Guardado · 50 MB"), row("ocr").inner_text())

    # ── La base ──
    remove("base")
    check("eliminar la base", state("base", "Sin descargar"), row("base").inner_text())
    visit("/ajustes")
    check("sin la base, se descarga al entrar", heavy("base") == 7 and state("base", "Guardado"), heavy("base"))
    page.set_viewport_size({"width": 390, "height": 844})
    row("ocr").scroll_into_view_if_needed()
    page.screenshot(path=OUT / "recursos_movil.png")
    check("móvil: sin desborde horizontal", page.evaluate("() => document.documentElement.scrollWidth <= innerWidth"))
    ctx.close()

    # ── Un navegador que no deja guardar, en inglés ──
    ctx, page = new_page(browser, locale="en-US")
    ctx.add_init_script("caches.open = () => Promise.reject(new DOMException('no', 'SecurityError'))")
    page.goto(URL + "/ajustes")
    page.locator(".resources", has_text="does not allow storing files").wait_for(timeout=60_000)
    check("sin almacén: la app arranca y lo dice", True)
    browser.close()

finish()
