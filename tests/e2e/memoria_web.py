"""La versión web devuelve la memoria al cerrar un PDF grande y lo que queda sigue funcionando.

- El motor PDFium se renueva (otro worker) y las bibliotecas de sellos pasan al nuevo: los sellos
  estándar, los de texto y los propios se siguen colocando.
- El worker de los modelos del OCR se cierra a los 12 s sin uso y vuelve a arrancar.

    uv run --with playwright python tests/e2e/memoria_web.py [--url …] [--headed]
"""
from common import OUT, args, check, finish, new_page, png
from playwright.sync_api import sync_playwright

ARGS = args(__doc__)
ENGINE, MODELS = "/worker-", "onnx-worker"


def scan(name: str, pages: int, width: int, height: int):
    """Un PDF escaneado sintético: una imagen RGB sin comprimir por página y una línea de texto."""
    objects = [b"<</Type/Catalog/Pages 2 0 R>>",
               b"<</Type/Pages/Count %d/Kids[%s]>>" % (pages, b" ".join(b"%d 0 R" % (4 + 3 * i) for i in range(pages))),
               b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>"]
    image = b"\xe8\xec\xf0" * (width * height)
    for i in range(pages):
        text = b"q 595 0 0 842 0 0 cm /I Do Q BT /F 28 Tf 60 700 Td (Factura numero %d) Tj ET" % (i + 1)
        objects += [
            b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]/Contents %d 0 R"
            b"/Resources<</Font<</F 3 0 R>>/XObject<</I %d 0 R>>>>>>" % (5 + 3 * i, 6 + 3 * i),
            b"<</Length %d>>stream\n%s\nendstream" % (len(text), text),
            b"<</Type/XObject/Subtype/Image/Width %d/Height %d/ColorSpace/DeviceRGB/BitsPerComponent 8/Length %d>>"
            b"stream\n%s\nendstream" % (width, height, len(image), image)]
    data, offsets = bytearray(b"%PDF-1.4\n"), []
    for number, body in enumerate(objects, 1):
        offsets.append(len(data))
        data += b"%d 0 obj\n%s\nendobj\n" % (number, body)
    start = len(data)
    data += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1) + b"".join(b"%010d 00000 n \n" % o for o in offsets)
    data += b"trailer<</Size %d/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF" % (len(objects) + 1, start)
    path = OUT / name
    path.write_bytes(data)
    return path


with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=not ARGS.headed)
    ctx, page = new_page(browser)
    created: list[str] = []
    page.on("worker", lambda w: created.append(w.url))

    def alive(kind: str) -> int:
        return sum(kind in w.url for w in page.workers)

    def started(kind: str) -> int:
        return sum(kind in url for url in created)

    def open_pdf(path) -> None:
        with page.expect_file_chooser() as chooser:
            page.locator(".home-open__button").click()
        chooser.value.set_files(path)
        page.wait_for_function("() => { const i = document.querySelector('.pdf-page img'); return i?.complete && i.naturalWidth; }")

    def close_pdf() -> None:
        page.locator(".tab.is-active .tab__close").click()
        discard = page.get_by_role("button", name="Cerrar sin guardar")
        page.wait_for_timeout(500)
        if discard.count():
            discard.click()
        page.locator(".home-open__button").wait_for()

    def panel(name: str) -> None:
        page.locator(".viewer-rail").get_by_role("tab", name=name).click()

    def place(title: str, y: int) -> bool:
        """Coloca el sello `title` y dice si apareció una anotación más."""
        layer = "() => document.querySelectorAll('#annotation-layer > *').length"
        before = page.evaluate(layer)
        page.locator(f".stamp-tile__button[title='{title}']").first.click()
        page.wait_for_timeout(500)
        box = page.locator(".pdf-page").first.bounding_box()
        page.mouse.move(box["x"] + 200, box["y"] + y)
        page.mouse.click(box["x"] + 200, box["y"] + y)
        page.wait_for_timeout(700)
        return page.evaluate(layer) > before

    def broken_thumbs() -> int:
        return page.evaluate("() => [...document.querySelectorAll('.stamp-tile__button')].filter((b) => !b.querySelector('img')?.naturalWidth).length")

    big, small = scan("grande.pdf", 12, 1240, 1754), scan("pequeno.pdf", 1, 620, 877)
    page.goto(ARGS.url)
    page.locator(".home-open__button").wait_for(timeout=90_000)
    page.wait_for_timeout(500)

    # ── Motor ──
    open_pdf(big)
    panel("Sellos y firmas")
    page.locator(".stamp-tile").first.wait_for(timeout=30_000)
    with page.expect_file_chooser() as chooser:
        page.locator(".stamps-tab__actions button").first.click()  # «Desde imagen»
    chooser.value.set_files(png("propio.png", b"\x20\x60\xc0"))
    page.locator(".ask-text .btn--primary").click()  # el nombre sugerido
    page.locator(".stamp-tile__remove").first.wait_for(state="attached")
    custom = page.locator(".stamp-tile", has=page.locator(".stamp-tile__remove")).first.locator(".stamp-tile__button").get_attribute("title")
    before = started(ENGINE)
    close_pdf()
    page.wait_for_timeout(5000)
    check("al cerrar el PDF grande se renueva el motor", started(ENGINE) == before + 1, created)

    open_pdf(small)
    panel("Sellos y firmas")
    page.locator(".stamp-tile").first.wait_for()
    check("miniaturas de los sellos", broken_thumbs() == 0, broken_thumbs())
    titles = page.locator(".stamp-tile__button").evaluate_all("(all) => all.map((b) => b.title)")
    for kind, title, y in [("estándar", titles[0], 250), ("de texto", "CONFIDENCIAL", 420), ("propio", custom, 600)]:
        check(f"sello {kind} tras renovar el motor", place(title, y), title)
    page.screenshot(path=OUT / "memoria_sellos.png")

    # ── OCR ──
    panel("OCR")
    for turn in ("primera vez", "tras soltar los modelos"):
        page.locator(".ocr-panel .btn--success").click()
        page.wait_for_timeout(300)
        page.wait_for_function("() => !document.querySelector('.ocr-panel .btn--success').disabled", timeout=60_000)
        text = page.locator(".ocr-panel").inner_text() + page.locator(".ocr-panel textarea").first.input_value()
        check(f"OCR, {turn}", "Factura" in text, text[:300])
        check(f"modelos cargados, {turn}", alive(MODELS) >= 1)
        for _ in range(20):  # 12 s, y lo que tarde el navegador en cerrar sus hilos
            page.wait_for_timeout(1000)
            if not alive(MODELS):
                break
        check(f"modelos sueltos sin uso, {turn}", alive(MODELS) == 0, [w.url for w in page.workers])
    before = started(ENGINE)
    close_pdf()
    page.wait_for_timeout(3500)
    check("con poca memoria ocupada no se renueva", started(ENGINE) == before)
    browser.close()

finish()
