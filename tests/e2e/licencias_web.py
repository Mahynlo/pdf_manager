"""Los textos de las licencias se ven en Ajustes → Licencias de terceros, y van con la web.

    uv run --with playwright python tests/e2e/licencias_web.py [--url …] [--headed]
"""
from common import OUT, args, check, errors, finish, new_page
from playwright.sync_api import sync_playwright

ARGS = args(__doc__)
URL = ARGS.url.rstrip("/")

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=not ARGS.headed)
    for width, name in ((1440, "ancha"), (390, "móvil")):
        ctx, page = new_page(browser, width=width)
        page.goto(URL + "/ajustes")
        about = page.locator(".about")
        about.wait_for(timeout=90_000)
        about.scroll_into_view_if_needed()
        license_link = about.get_by_role("link", name="Apache 2.0")
        check(f"{name}: «Acerca de» dice la licencia de la app", license_link.is_visible())
        page.screenshot(path=OUT / f"licencias-acerca-{width}.png")

        page.get_by_role("button", name="Licencias de terceros").click()
        dialog = page.locator(".licenses-dialog")
        check(f"{name}: primero, la lista", dialog.get_by_role("link", name="EmbedPDF").is_visible())
        # Si no se pueden cargar, se avisa y sigue la lista.
        page.route("**/THIRD_PARTY_LICENSES.txt", lambda route: route.abort())
        dialog.get_by_role("button", name="Ver los textos completos").click()
        page.get_by_text("No se pudieron cargar los textos").wait_for(timeout=5_000)
        check(f"{name}: sin conexión avisa y deja la lista", dialog.locator("table").is_visible())
        page.unroute("**/THIRD_PARTY_LICENSES.txt")
        errors.clear()  # el fallo provocado

        dialog.get_by_role("button", name="Ver los textos completos").click()
        dialog.locator("pre").wait_for(timeout=15_000)
        text = dialog.locator("pre").inner_text()
        check(f"{name}: los textos completos", "@embedpdf/core" in text and "Mozilla Public License" in text, text[:200])
        page.screenshot(path=OUT / f"licencias-textos-{width}.png")
        box = dialog.bounding_box()
        check(f"{name}: el diálogo cabe en la pantalla", box["x"] >= 0 and box["x"] + box["width"] <= width, box)
        dialog.get_by_role("button", name="Volver a la lista").click()
        check(f"{name}: vuelve a la lista", dialog.locator("table").is_visible())
        ctx.close()

    ctx, page = new_page(browser)
    for file, start in (("LICENSE", "Apache License"), ("NOTICE", "Extraer PDFs"), ("THIRD_PARTY_LICENSES.txt", "LICENCIAS DE TERCEROS")):
        response = ctx.request.get(f"{URL}/{file}")
        check(f"la web sirve {file}", response.ok and start in response.text()[:300], response.text()[:80])
    browser.close()

finish()
