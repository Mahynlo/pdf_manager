"""E2E de «Crear PDF» en la app de escritorio (WebView2, con la CSP real).

Se conecta por CDP (puerto 9333) a la app aislada de lanzar_aislado.py, que hay que arrancar antes:

    uv run python tests/e2e/lanzar_aislado.py
    uv run --with playwright python tests/e2e/crear_pdf_escritorio.py
"""
import time

from playwright.sync_api import sync_playwright

from common import OUT, check, code, finish, watch

with sync_playwright() as p:
    for _ in range(60):
        try:
            browser = p.chromium.connect_over_cdp("http://127.0.0.1:9333")
            break
        except Exception:
            time.sleep(1)
    else:
        raise SystemExit("No hay app aislada en el puerto CDP 9333: arranca antes tests/e2e/lanzar_aislado.py")
    page = None
    for _ in range(60):
        pages = [pg for c in browser.contexts for pg in c.pages if pg.url.startswith("http://127.0.0.1:42011")]
        if pages:
            page = pages[0]
            break
        time.sleep(1)
    if page is None:
        raise SystemExit("No hay ventana en el puerto 42011 (¿es la app aislada?)")
    watch(page)
    page.locator(".tab", has_text="Inicio").first.wait_for(timeout=120_000)
    page.locator(".tab", has_text="Inicio").first.click()  # por si la app aislada viene de otra prueba
    page.locator(".home-card").first.wait_for(timeout=120_000)
    csp = page.evaluate("document.querySelector('meta[http-equiv=\"Content-Security-Policy\"]')?.content || ''")
    check("CSP sin unsafe-eval", "script-src 'self' 'wasm-unsafe-eval'" in csp, csp[:80])
    page.locator(".home-card", has_text="Crear PDF con código").click()
    page.locator(".create__views .segmented__item", has_text="Código").click(timeout=60_000)  # recuerda la última vista
    page.locator(".create .cm-editor").wait_for(timeout=60_000)
    # El servicio «create» está en el escritorio: un código que no es texto se rechaza antes del
    # diálogo nativo (que no se puede automatizar: se prueba a mano).
    reply = page.evaluate("() => window.pywebview.api.call('create.save_code', [123, 'x'])")
    check("servicio create: rechaza sin abrir diálogos", reply.get("ok") is False and reply["error"]["code"] == "bad_code", reply)
    page.locator(".create__bar button", has_text="Archivo").click()
    labels = [x.strip() for x in page.locator(".menu__item").all_inner_texts()]
    check("menú Archivo", labels == ["Nuevo documento en blanco", "Abrir código…", "Guardar código (Ctrl+S)", "Guardar código como… (Ctrl+Shift+S)"], labels)
    page.keyboard.press("Escape")
    page.wait_for_function("() => document.querySelectorAll('.create__page').length >= 1", timeout=60_000)
    check("vista previa en el escritorio", page.locator(".create__page").count() >= 1)
    page.get_by_role("button", name="Plantillas").click()
    page.get_by_text("Informe con índice", exact=True).click()
    page.wait_for_function("() => document.querySelectorAll('.create__page').length === 4", timeout=60_000)
    check("informe: 4 páginas", True)
    page.locator(".create__views .segmented__item", has_text="Diseño").click()
    page.locator(".design__item").first.wait_for(timeout=10_000)
    names = page.locator(".design__item").all_inner_texts()
    check("diseño: estructura del informe", len(names) == 9, names)
    page.get_by_role("option", name="Página y documento").click()
    page.locator(".design__props .field", has_text="Título del PDF").locator("input").fill("Informe trimestral 2")
    page.wait_for_timeout(1500)
    check("diseño: el título cambia en el código", "Informe trimestral 2" in code(page))
    page.screenshot(path=OUT / "escritorio-diseno.png")
    page.get_by_role("button", name="Abrir en el visor").click()
    page.wait_for_function("() => document.querySelectorAll('.pdf-page').length > 0", timeout=60_000)
    page.wait_for_timeout(2000)
    tabs = page.locator(".tab").all_inner_texts()
    check("abierto en el visor", any("Informe trimestral" in x for x in tabs), tabs)
    browser.close()

finish()
