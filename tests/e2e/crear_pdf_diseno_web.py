"""E2E del panel Diseño de «Crear PDF» en la versión web.

    uv run --with playwright python tests/e2e/crear_pdf_diseno_web.py

Necesita la versión web servida (`pnpm build:web` y `pnpm preview:web` en app/ui).
"""
from playwright.sync_api import sync_playwright

from common import OUT, args, check, code, finish, new_page, png, set_code

opts = args(__doc__)
URL = opts.url


def view(page, name):
    page.locator(".create__views .segmented__item", has_text=name).click()
    page.wait_for_timeout(150)


def items(page):
    return [t.replace("\n", " ").strip() for t in page.locator(".design__item").all_inner_texts()]


def pick(page, index):
    page.locator(".design__item").nth(index).click()
    page.wait_for_timeout(100)


def settle(page):
    page.wait_for_timeout(700)
    page.wait_for_function("() => !document.querySelector('.create__preview-status')?.textContent.includes('Actualizando')", timeout=30_000)


def selection(page):
    return page.evaluate("() => { const v = document.querySelector('.cm-content').cmTile.view;"
                         " const r = v.state.selection.main; return v.state.sliceDoc(r.from, r.to); }")


with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=not opts.headed)
    ctx, page = new_page(b)
    page.goto(URL + "/crear")
    page.locator(".create .cm-editor").wait_for(timeout=120_000)
    page.wait_for_function("() => document.querySelectorAll('.create__page').length === 1", timeout=60_000)

    view(page, "Diseño")
    check("el editor se oculta y sale el panel", page.locator(".design").is_visible() and not page.locator(".create__editor").is_visible())
    names = items(page)
    check("estructura de la bienvenida (página + 9 bloques)", len(names) == 10 and names[0] == "Página y documento", names)
    check("título reconocido", names[1].startswith("Título") and "Mi primer documento" in names[1], names[1])
    check("columnas con sus dos bloques dentro", any(n.startswith("Columnas") for n in names) and names[-1].startswith("Párrafo"), names[-3:])
    page.screenshot(path=OUT / "diseno-bienvenida.png")

    # Editar el texto del título: solo cambia ese texto en el código.
    before = code(page)
    pick(page, 1)
    page.locator(".design__props textarea").fill("Hola desde el diseño")
    settle(page)
    after = code(page)
    i = before.index("text: 'Mi primer documento'")
    expected = before[:i] + before[i:].replace("Mi primer documento", "Hola desde el diseño", 1)
    check("el texto cambia en el código (solo ese)", after == expected, [l for l in after.splitlines() if "diseño" in l or "primer" in l])
    check("el comentario de arriba sigue", after.startswith("// pdfmake"))

    # Negrita en un párrafo suelto y color.
    pick(page, 2)
    page.locator(".design__props .check", has_text="Negrita").click()
    page.wait_for_timeout(200)
    c = code(page)
    block = c[c.index("Este documento"):]
    block = block[:block.index("}")]
    check("negrita escrita en el código", "bold: true" in block, block)
    page.locator(".design__color .input").fill("#DC2626")
    page.locator(".design__color .input").press("Enter")
    page.wait_for_timeout(200)
    check("color escrito", "color: '#DC2626'" in code(page))

    # Añadir un párrafo debajo, moverlo, duplicarlo y borrarlo.
    page.get_by_role("button", name="Añadir").click()
    page.locator(".menu__item", has_text="Párrafo").click()
    page.wait_for_timeout(200)
    names = items(page)
    chosen = page.locator(".design__item.is-selected").inner_text()
    check("párrafo nuevo debajo del elegido y elegido", "Escribe aquí el texto." in names[3] and "Escribe aquí" in chosen, names[:5])
    page.get_by_role("button", name="Subir").click()
    page.wait_for_timeout(150)
    check("subir", "Escribe aquí el texto." in items(page)[2])
    page.get_by_role("button", name="Duplicar").click()
    page.wait_for_timeout(150)
    check("duplicar", sum("Escribe aquí el texto." in n for n in items(page)) == 2)
    for _ in range(2):
        page.get_by_role("button", name="Eliminar").click()
        page.wait_for_timeout(150)
    check("eliminar", not any("Escribe aquí el texto." in n for n in items(page)) and len(items(page)) == 10, items(page))

    # Lista: elementos y numerada.
    pick(page, next(i for i, n in enumerate(items(page)) if n.startswith("Lista")))
    page.locator(".design__props textarea").fill("uno\ndos\ntres")
    page.wait_for_timeout(150)
    page.locator(".design__props .check", has_text="Numerada").click()
    page.wait_for_timeout(200)
    check("lista numerada con tres elementos", "ol: ['uno', 'dos', 'tres']" in code(page),
          [l for l in code(page).splitlines() if "ol:" in l or "ul:" in l])

    # Tabla: una celda y una fila más.
    idx = next(i for i, n in enumerate(items(page)) if n.startswith("Tabla"))
    pick(page, idx)
    page.locator(".design__table input").nth(3).fill("Lápiz")
    page.get_by_role("button", name="Fila", exact=True).click()
    page.wait_for_timeout(200)
    names = items(page)
    check("tabla 4 × 3 con la celda cambiada", "4 × 3" in names[idx] and "'Lápiz'" in code(page), names[idx])

    # Página: título, horizontal, fuente.
    pick(page, 0)
    page.locator(".design__props .field", has_text="Título del PDF").locator("input").fill("Prueba diseño")
    page.locator(".design__props .segmented__item", has_text="Horizontal").click()
    page.locator(".design__props .field", has_text="Fuente").locator("select").select_option("Times")
    settle(page)
    c = code(page)
    check("página: título, orientación y fuente", "title: 'Prueba diseño'" in c and "pageOrientation: 'landscape'" in c and "font: 'Times'" in c)
    dims = page.evaluate("() => { const i = document.querySelector('.create__page'); return [i.naturalWidth, i.naturalHeight]; }")
    check("la vista previa sale horizontal", dims[0] > dims[1], dims)
    page.screenshot(path=OUT / "diseno-pagina.png")

    # Imagen desde «Insertar imagen» con el panel a la vista.
    pick(page, 1)
    with page.expect_file_chooser() as fc:
        page.get_by_role("button", name="Insertar imagen").click()
    fc.value.set_files(str(png("azul.png", b"\x2f\x6f\xd3")))
    page.wait_for_timeout(600)
    names = items(page)
    check("imagen añadida debajo del título", names[2].startswith("Imagen") and "30 pt" in names[2], names[:4])

    # Ctrl+Z en el código deshace lo del panel.
    n_before = code(page).count("data:image")
    view(page, "Código")
    page.keyboard.press("Control+z")
    page.wait_for_timeout(200)
    check("Ctrl+Z deshace la imagen", code(page).count("data:image") == n_before - 1)

    # Del código al diseño: el bloque del cursor queda elegido; y al revés.
    page.evaluate("(pos) => document.querySelector('.cm-content').cmTile.view.dispatch({ selection: { anchor: pos } })",
                  code(page).index("'Lápiz'"))
    view(page, "Diseño")
    check("cursor en la tabla → tabla elegida", page.locator(".design__item.is-selected").inner_text().startswith("Tabla"))
    pick(page, next(i for i, n in enumerate(items(page)) if n.startswith("Lista")))
    view(page, "Código")
    sel = selection(page)
    check("lista elegida → seleccionada en el código", sel.startswith("{") and "ol:" in sel, sel[:60])

    # Los comentarios dentro del código se conservan al editar en el panel.
    set_code(page, "{\n  // mi nota\n  content: [\n    'Hola', // saludo\n    { text: 'Adiós' },\n  ],\n}\n")
    view(page, "Diseño")
    pick(page, 1)
    page.locator(".design__props .check", has_text="Cursiva").click()
    page.wait_for_timeout(200)
    check("comentarios intactos",
          code(page) == "{\n  // mi nota\n  content: [\n    { text: 'Hola', italics: true }, // saludo\n    { text: 'Adiós' },\n  ],\n}\n",
          code(page))

    # Error de sintaxis: el panel espera.
    view(page, "Código")
    set_code(page, "{ content: [ 'a' ")
    view(page, "Diseño")
    check("con un error, el panel espera", page.locator(".design__message", has_text="Corrige el error").is_visible())

    # Lista suelta: «Convertir».
    view(page, "Código")
    set_code(page, "['uno', 'dos']")
    view(page, "Diseño")
    page.get_by_role("button", name="Convertir").click()
    page.wait_for_timeout(200)
    check("convertir a { content: [...] }", len(items(page)) == 3 and code(page).startswith("{\n  content: ['uno', 'dos']"), code(page))

    # Recuerda la vista al volver.
    page.reload()
    page.locator(".create .design").wait_for(timeout=60_000)
    check("recuerda la vista Diseño", page.locator(".design").is_visible())
    ctx.close()

    # Distribución en una ventana ancha: estructura | vista previa | propiedades, con separadores.
    ctx, page = new_page(b, width=1440, height=900)
    page.goto(URL + "/crear")
    page.locator(".create .cm-editor").wait_for(timeout=120_000)
    view(page, "Diseño")
    pick(page, 1)

    def box(selector):
        return page.locator(selector).bounding_box()

    s, v, pr = box(".design__structure"), box(".design .create__preview"), box(".design__props")
    check("ancha: estructura, vista previa y propiedades en columnas", s["x"] < v["x"] < pr["x"] and abs(s["y"] - pr["y"]) < 2, (s, v, pr))
    check("ancha: anchos de siempre", abs(s["width"] - 260) < 2 and abs(pr["width"] - 340) < 2, (s["width"], pr["width"]))

    def drag(selector, dx=0, dy=0):
        b0 = box(selector)
        x, y = b0["x"] + b0["width"] / 2, b0["y"] + b0["height"] / 2
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x + dx, y + dy, steps=6)
        page.mouse.up()
        page.wait_for_timeout(100)

    # El cursor de los separadores es el nuestro (cursors.css), no el blanco de Chromium, y la CSP lo deja cargar.
    cursor = page.locator(".design__split--structure").evaluate("""async el => {
      const c = getComputedStyle(el).cursor;
      const url = c.match(/url\\("(.*?)"\\)/s)?.[1];
      const width = await new Promise(r => { const i = new Image(); i.onload = () => r(i.naturalWidth); i.onerror = () => r(0); i.src = url; });
      return { own: c.startsWith('url(') && c.trim().endsWith('col-resize'), width };
    }""")
    check("ancha: el separador usa el cursor propio", cursor["own"] and cursor["width"] == 24, cursor)
    beam = page.locator(".cm-content").evaluate("el => getComputedStyle(el).cursor")
    check("el editor usa la «I» propia", beam.startswith("url(") and beam.strip().endswith("text"), beam[-40:])

    drag(".design__split--structure", dx=60)
    drag(".design__split--props", dx=-80)
    check("ancha: arrastrar cambia los anchos", abs(box(".design__structure")["width"] - 320) < 3 and abs(box(".design__props")["width"] - 420) < 3,
          (box(".design__structure")["width"], box(".design__props")["width"]))
    drag(".design__split--props", dx=-2000)
    check("ancha: la vista previa nunca baja de 280 px", box(".design .create__preview")["width"] >= 279, box(".design .create__preview"))
    drag(".design__split--props", dx=2000)
    check("ancha: las propiedades no bajan de 240 px", abs(box(".design__props")["width"] - 240) < 2, box(".design__props")["width"])
    page.locator(".design__split--structure").focus()
    page.keyboard.press("ArrowLeft")
    check("ancha: el separador se mueve con el teclado", abs(box(".design__structure")["width"] - 304) < 3, box(".design__structure")["width"])
    page.locator(".design__section-title", has_text="Espaciado").click()
    check("ancha: una sección se pliega", not page.locator(".design__props .field", has_text="Márgenes").is_visible())
    page.wait_for_timeout(500)
    page.reload()
    page.locator(".create .design").wait_for(timeout=60_000)
    pick(page, 2)
    check("ancha: recuerda los anchos al volver", abs(box(".design__structure")["width"] - 304) < 3 and abs(box(".design__props")["width"] - 240) < 3,
          (box(".design__structure")["width"], box(".design__props")["width"]))
    check("ancha: recuerda la sección plegada, en otro bloque", not page.locator(".design__props .field", has_text="Márgenes").is_visible()
          and page.locator(".design__props textarea").is_visible())
    page.locator(".design__section-title", has_text="Espaciado").click()
    page.locator(".design__split--structure").dblclick()
    page.locator(".design__split--props").dblclick()
    check("ancha: doble clic vuelve al ancho de siempre", abs(box(".design__structure")["width"] - 260) < 2 and abs(box(".design__props")["width"] - 340) < 2)
    page.screenshot(path=OUT / "diseno-ancha.png")
    view(page, "Código")
    code_box = box(".create__code")
    drag(".create__split", dx=-150)
    check("código: el separador cambia el ancho del código", abs(box(".create__code")["width"] - (code_box["width"] - 150)) < 3, box(".create__code"))
    page.wait_for_timeout(800)
    width = page.evaluate("document.querySelector('.create__page').naturalWidth")
    check("código: la vista previa se redibuja al ancho nuevo", width > box(".create__pages")["width"] - 60, (width, box(".create__pages")))
    page.locator(".create__split").dblclick()
    ctx.close()

    # Ventana mediana: estructura encima de las propiedades, la vista previa a la derecha.
    ctx, page = new_page(b, width=1000, height=760)
    page.goto(URL + "/crear")
    page.locator(".create .cm-editor").wait_for(timeout=120_000)
    view(page, "Diseño")
    pick(page, 1)
    s, v, pr = box(".design__structure"), box(".design .create__preview"), box(".design__props")
    check("mediana: estructura encima de las propiedades", abs(s["x"] - pr["x"]) < 2 and s["y"] < pr["y"] and v["x"] > s["x"] + s["width"], (s, v, pr))
    height = s["height"]
    drag(".design__split--tree", dy=100)
    check("mediana: el separador cambia el alto de la estructura", abs(box(".design__structure")["height"] - (height + 100)) < 3, box(".design__structure"))
    page.locator(".design__split--tree").dblclick()
    ctx.close()

    # Móvil, en inglés: tres pestañas y sin desborde.
    ctx, page = new_page(b, locale="en-US", width=390, height=800)
    page.goto(URL + "/crear")
    page.locator(".create .cm-editor").wait_for(timeout=120_000)
    tabs = page.locator(".create__tab").all_inner_texts()
    check("móvil: tres pestañas", [t.strip() for t in tabs] == ["Code", "Design", "Preview"], tabs)
    page.locator(".create__tab", has_text="Design").click()
    page.wait_for_timeout(300)
    check("móvil: panel en inglés", page.locator(".design__item").first.inner_text().strip() == "Page and document")
    check("móvil: primero la estructura, sin propiedades", page.locator(".design__structure").is_visible() and not page.locator(".design__props").is_visible())
    pick(page, 1)
    check("móvil: tocar un bloque abre sus propiedades a toda la pantalla",
          page.locator(".design__props").is_visible() and not page.locator(".design__structure").is_visible())
    over = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check("móvil: sin desborde horizontal", over <= 0, over)
    page.screenshot(path=OUT / "diseno-movil.png")
    page.locator(".design__back", has_text="Structure").click()
    check("móvil: «‹ Structure» vuelve a la lista, con el bloque elegido",
          page.locator(".design__structure").is_visible() and page.locator(".design__item.is-selected").count() == 1)
    page.locator(".design__tools button", has_text="Add").click()
    page.locator(".menu__item", has_text="Paragraph").click()
    page.wait_for_timeout(300)
    check("móvil: un bloque nuevo abre sus propiedades", page.locator(".design__props textarea").is_visible())
    check("móvil: sin separadores", page.locator(".splitter").evaluate_all("els => els.every(e => !e.offsetWidth)"))
    page.locator(".create__tab", has_text="Preview").click()
    page.wait_for_timeout(300)
    check("móvil: vista previa", page.locator(".create__preview").is_visible() and not page.locator(".design__structure").is_visible()
          and not page.locator(".design__props").is_visible())
    ctx.close()
    b.close()

finish()
