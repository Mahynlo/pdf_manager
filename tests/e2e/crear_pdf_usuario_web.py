"""E2E de «Crear PDF» como lo usaría una persona, en la versión web.

    uv run --with playwright python tests/e2e/crear_pdf_usuario_web.py

Necesita la versión web servida (`pnpm build:web` y `pnpm preview:web` en app/ui).

1. Un documento desde cero, sin escribir código: «Archivo → Nuevo documento en blanco» y el panel
   Diseño, tocando cada control (página, título, párrafo, lista, tabla, columnas, imagen, salto,
   mover, duplicar, eliminar). El PDF se abre en el visor, se guarda (descarga) y se lee con PDFium:
   texto, metadatos, tamaño de página y fuente, no solo la vista previa.
2. Las plantillas: elegir cada bloque de la estructura y cambiar algo en cada una.
3. El código como archivo: guardar, Ctrl+S, la marca de cambios, recordarlo al recargar, abrir un
   .json5 (y uno que no es texto), Ctrl+Z tras abrir.
4. El aviso cuando el código no cabe en el almacenamiento de la ventana.
"""
import json

import pypdfium2 as pdfium
from playwright.sync_api import sync_playwright

from common import OUT, args, check, code, finish, new_page, png, set_code

opts = args(__doc__)
URL = opts.url
TRICKY = "Comillas 'simples' y \"dobles\", barra \\ invertida — ñ, á, ü, €"


# ── Ayudas ──────────────────────────────────────────────────────────────────

def settle(page):
    page.wait_for_timeout(700)
    page.wait_for_function("() => !document.querySelector('.create__preview-status')?.textContent.includes('Actualizando')", timeout=30_000)


def pages(page):
    return page.locator(".create__page").count()


def problem(page):
    box = page.locator(".create__problem")
    return box.inner_text() if box.count() else ""


def menu(page, button, item):
    page.locator(".create__bar button", has_text=button).click()
    page.locator(".menu__item", has_text=item).first.click()


def view(page, name):
    page.locator(".create__views .segmented__item", has_text=name).click()
    page.wait_for_timeout(150)


def items(page):
    return [t.replace("\n", " ").strip() for t in page.locator(".design__item").all_inner_texts()]


def pick(page, index):
    page.locator(".design__item").nth(index).click()
    page.wait_for_timeout(100)


def add(page, kind):
    page.locator(".design__tools button", has_text="Añadir").click()
    page.locator(".menu__item", has_text=kind).first.click()
    page.wait_for_timeout(150)


def field(page, label):
    return page.locator(".design__props .field", has_text=label).first


def number(page, label, value):
    """Como una persona: con el teclado (en español, quizá con coma decimal)."""
    box = field(page, label).locator("input")
    box.click()
    box.press("Control+a")
    page.keyboard.type(str(value))
    box.press("Tab")
    page.wait_for_timeout(100)


def margin(page, label, side, value):
    box = page.get_by_label(f"{label}: {side}")
    box.click()
    box.press("Control+a")
    page.keyboard.type(str(value))
    box.press("Tab")
    page.wait_for_timeout(100)


def check_box(page, label, on=True):
    box = page.locator(".design__props label.check", has_text=label).locator("input")
    if box.is_checked() != on:
        box.click()
    page.wait_for_timeout(100)


def tool(page, name):
    page.locator(f".design__tools button[aria-label='{name}']").click()
    page.wait_for_timeout(150)


def toasts(page, text):
    return page.locator(".toast", has_text=text).count()


def file_label(page):
    box = page.locator(".create__file")
    return box.inner_text().strip() if box.count() else ""


def pdf_info(data):
    pdf = pdfium.PdfDocument(data)
    info = {
        "pages": len(pdf),
        "size": [round(x) for x in pdf[0].get_size()],
        "meta": pdf.get_metadata_dict(),
        "text": [pdf[i].get_textpage().get_text_range() for i in range(len(pdf))],
    }
    # Dónde empieza el encabezado (x del primer carácter de «Cabecera»).
    page = pdf[0].get_textpage()
    at = page.get_text_range().find("Cabecera")
    info["header_x"] = page.get_charbox(at)[0] if at >= 0 else None
    pdf.close()
    return info


with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=not opts.headed)
    ctx, page = new_page(b)
    page.goto(URL + "/crear")
    page.locator(".create .cm-editor").wait_for(timeout=120_000)
    page.wait_for_function("() => document.querySelectorAll('.create__page').length === 1", timeout=60_000)

    # ── 1. Un documento desde cero ─────────────────────────────────────────
    menu(page, "Archivo", "Nuevo documento en blanco")
    settle(page)
    blank = code(page)
    check("en blanco: página vacía, sin error", pages(page) == 1 and not problem(page) and "content: []" in blank, problem(page))
    check("en blanco: aviso de Ctrl+Z", toasts(page, "Documento en blanco") == 1)
    check("en blanco: sin archivo", file_label(page) == "")
    view(page, "Diseño")
    check("en blanco: estructura vacía", items(page) == ["Página y documento"] and page.locator(".design__list", has_text="vacío").count() == 1, items(page))

    # Página y documento
    pick(page, 0)
    field(page, "Título del PDF").locator("input").fill("Informe de prueba")
    field(page, "Autor").locator("input").fill("Equipo de pruebas")
    field(page, "Tamaño del papel").locator("select").select_option("A5")
    page.locator(".design__props .segmented__item", has_text="Horizontal").click()
    page.wait_for_timeout(150)
    check("página: horizontal escrito", "pageOrientation: 'landscape'" in code(page))
    page.locator(".design__props .segmented__item", has_text="Vertical").click()
    page.wait_for_timeout(150)
    check("página: vertical quita la clave", "pageOrientation" not in code(page))
    margin(page, "Márgenes de las páginas (pt)", "Izq.", 30)
    margin(page, "Márgenes de las páginas (pt)", "Arriba", 45)
    field(page, "Fuente").locator("select").select_option("Times")
    number(page, "Tamaño de letra", "11")
    # El encabezado, letra a letra como al escribir; luego se borra y se vuelve a escribir.
    field(page, "Encabezado").locator("input").click()
    page.keyboard.type("Cabecera de prueba", delay=15)
    page.wait_for_timeout(150)
    c = code(page)
    header = c[c.index("header:"):]
    check("encabezado: separado del borde y centrado", "text: 'Cabecera de prueba'" in header and "alignment: 'center'" in header
          and "margin: [0, 20, 0, 0]" in header, header)
    field(page, "Encabezado").locator("input").fill("")
    page.wait_for_timeout(150)
    check("encabezado: sin texto se quita", "header" not in code(page))
    field(page, "Encabezado").locator("input").fill("Cabecera de prueba")
    field(page, "Pie de página").locator("input").fill("Página {page} de {pages}")
    settle(page)
    c = code(page)
    check("página: todo en el código",
          all(s in c for s in ("title: 'Informe de prueba'", "author: 'Equipo de pruebas'", "pageSize: 'A5'",
                               "pageMargins: [30, 45, 50, 50]", "font: 'Times'", "fontSize: 11",
                               "text: 'Cabecera de prueba'", "text: 'Página {page} de {pages}'")), c)
    check("página: sin error", not problem(page), problem(page))

    # Título y párrafo
    add(page, "Título")
    page.locator(".design__props textarea").fill("Resumen del proyecto")
    add(page, "Párrafo")
    page.locator(".design__props textarea").fill(TRICKY + "\nSegunda línea del párrafo")
    check_box(page, "Negrita")
    check_box(page, "Cursiva")
    check_box(page, "Subrayado")
    number(page, "Tamaño de letra", "12,5")
    check("párrafo: «12,5» con coma es 12,5 (no 125)", "fontSize: 12.5" in code(page)
          and field(page, "Tamaño de letra").locator("input").input_value() == "12,5", field(page, "Tamaño de letra").locator("input").input_value())
    number(page, "Tamaño de letra", "grande")
    check("párrafo: lo que no es un número no cambia nada", "fontSize: 12.5" in code(page)
          and field(page, "Tamaño de letra").locator("input").input_value() == "12,5", field(page, "Tamaño de letra").locator("input").input_value())
    field(page, "Color del texto").locator("input[type=text]").fill("#B91C1C")
    field(page, "Color del texto").locator("input[type=text]").press("Tab")
    page.wait_for_timeout(150)
    check("párrafo: color escrito", "color: '#B91C1C'" in code(page))
    page.get_by_role("button", name="Quitar el color").click()
    page.wait_for_timeout(150)
    check("párrafo: quitar el color", "#B91C1C" not in code(page))
    field(page, "Color del texto").locator("input[type=text]").fill("#1D4ED8")
    field(page, "Color del texto").locator("input[type=text]").press("Tab")
    aligned = code(page).count("alignment")  # el encabezado y el pie ya llevan la suya
    page.locator(".design__props .segmented__item", has_text="Centro").click()
    page.wait_for_timeout(100)
    centered = code(page).count("alignment: 'center'")
    page.locator(".design__props .segmented__item", has_text="Centro").click()  # otra vez: la quita
    page.wait_for_timeout(100)
    check("párrafo: alineación se pone y se quita", centered == aligned + 1 and code(page).count("alignment") == aligned, (aligned, centered))
    page.locator(".design__props .segmented__item", has_text="Justificado").click()
    margin(page, "Márgenes (pt)", "Abajo", 12)
    check_box(page, "Aparece en el índice")
    check_box(page, "Aparece en el índice", False)
    settle(page)
    c = code(page)
    check("párrafo: formato en el código",
          all(s in c for s in ("bold: true", "italics: true", "decoration: 'underline'", "fontSize: 12.5",
                               "color: '#1D4ED8'", "alignment: 'justify'", "margin: [0, 0, 0, 12]")) and "tocItem" not in c, c)
    check("párrafo: comillas, barra y salto sin romper el código", not problem(page), problem(page))

    # Lista
    add(page, "Lista")
    page.locator(".design__props textarea").fill("Primero\nSegundo\nTercero")
    check_box(page, "Numerada")
    number(page, "Tamaño de letra", "10")
    settle(page)
    c = code(page)
    check("lista: numerada con tres elementos", "ol: ['Primero', 'Segundo', 'Tercero']" in c and not problem(page), problem(page) or c)

    # Tabla
    add(page, "Tabla")
    page.get_by_label("Celdas 1, 1").fill("Producto")
    page.get_by_label("Celdas 1, 2").fill("Precio")
    page.get_by_label("Celdas 2, 1").fill("Manzanas")
    page.get_by_label("Celdas 2, 2").fill("3,50 €")
    page.locator(".design__props button", has_text="Fila").click()
    page.wait_for_timeout(150)
    page.locator(".design__props button", has_text="Columna").click()
    settle(page)
    check("tabla: 3 × 3 sin error (también los anchos)", page.get_by_label("Celdas 3, 3").count() == 1 and not problem(page), problem(page))
    page.get_by_label("Celdas 1, 3").fill("Cantidad")
    page.get_by_role("button", name="Quitar la última fila").click()
    page.wait_for_timeout(150)
    page.get_by_role("button", name="Quitar la última columna").click()
    settle(page)
    check("tabla: quitar fila y columna", page.get_by_label("Celdas 2, 2").count() == 1 and page.get_by_label("Celdas 3, 1").count() == 0
          and page.get_by_label("Celdas 1, 3").count() == 0 and not problem(page), problem(page))
    number(page, "Filas de encabezado", "1")
    field(page, "Bordes").locator("select").select_option("lightHorizontalLines")
    settle(page)
    check("tabla: bordes", "layout: 'lightHorizontalLines'" in code(page) and not problem(page), problem(page))

    # Columnas, con un texto dentro
    add(page, "Columnas")
    number(page, "Separación entre columnas (pt)", "30")
    names = items(page)
    left = next(i for i, n in enumerate(names) if n.startswith("Columnas")) + 1
    pick(page, left)
    page.locator(".design__props textarea").fill("Columna izquierda")
    settle(page)
    check("columnas: separación y texto de dentro", "columnGap: 30" in code(page) and "Columna izquierda" in code(page) and not problem(page))

    # Salto de página y un párrafo en la segunda
    pick(page, len(items(page)) - 1)
    add(page, "Salto de página")
    names = items(page)
    check("salto: con lo último elegido (dentro de las columnas) va fuera, debajo de ellas",
          names[-1].startswith("Salto de página") and not any(n.startswith("Salto") for n in names[left:left + 2]), names[-4:])
    add(page, "Párrafo")
    page.locator(".design__props textarea").fill("Texto de la segunda página")
    settle(page)
    check("salto: 2 páginas", pages(page) == 2, pages(page))

    # Imagen: añadir, ancho, centrar, cambiarla
    with page.expect_file_chooser() as fc:
        add(page, "Imagen")
    fc.value.set_files(str(png("roja.png", b"\xdc\x26\x26")))
    page.wait_for_timeout(500)
    number(page, "Ancho (pt)", "120")
    page.locator(".design__props .segmented__item", has_text="Centro").click()
    before = code(page)
    with page.expect_file_chooser() as fc:
        page.locator(".design__props button", has_text="Cambiar imagen").click()
    fc.value.set_files(str(png("verde.png", b"\x16\xa3\x4a")))
    page.wait_for_timeout(500)
    settle(page)
    after = code(page)
    check("imagen: ancho, centrada y cambiada", "width: 120" in after and after != before and after.count("data:image/png") == 1 and not problem(page))

    # Mover, duplicar, eliminar y los límites
    names = items(page)
    image_at = len(names) - 1
    tool(page, "Subir")
    check("subir la imagen", items(page)[image_at - 1].startswith("Imagen"), items(page)[-3:])
    tool(page, "Bajar")
    check("bajarla otra vez", items(page)[-1].startswith("Imagen"))
    check("la última no baja", page.locator(".design__tools button[aria-label='Bajar']").is_disabled())
    pick(page, 1)
    check("la primera no sube", page.locator(".design__tools button[aria-label='Subir']").is_disabled())
    count = len(items(page))
    tool(page, "Duplicar")
    check("duplicar el título", len(items(page)) == count + 1 and items(page)[2].startswith("Título"))
    tool(page, "Eliminar")
    check("eliminar la copia", len(items(page)) == count)
    pick(page, 0)
    check("con la página elegida no hay nada que mover", page.locator(".design__tools button[aria-label='Eliminar']").is_disabled())
    settle(page)
    page.screenshot(path=OUT / "usuario-desde-cero.png")
    final_code = code(page)

    # Guardar el código: descarga con el título como nombre
    with page.expect_download() as dl:
        menu(page, "Archivo", "Guardar código")
    download = dl.value
    saved_path = OUT / "guardado.json5"
    download.save_as(saved_path)
    check("guardar código: nombre del título", download.suggested_filename == "Informe de prueba.json5", download.suggested_filename)
    check("guardar código: el mismo código", saved_path.read_text(encoding="utf-8") == final_code)
    check("guardar código: el nombre en la barra", file_label(page) == "Informe de prueba.json5", file_label(page))

    # Al visor y guardar el PDF: se lee con PDFium
    page.get_by_role("button", name="Abrir en el visor").click()
    page.wait_for_function("() => document.querySelectorAll('.pdf-page').length > 0", timeout=60_000)
    page.wait_for_timeout(1500)
    tabs = page.locator(".tab").all_inner_texts()
    check("visor: pestaña con el título", any("Informe de prueba" in t for t in tabs), tabs)
    with page.expect_download(timeout=60_000) as dl:
        page.keyboard.press("Control+Shift+S")
    pdf_path = OUT / "desde-cero.pdf"
    dl.value.save_as(pdf_path)
    info = pdf_info(pdf_path.read_bytes())
    text = info["text"]
    check("PDF: 2 páginas A5 vertical", info["pages"] == 2 and info["size"] == [420, 595], (info["pages"], info["size"]))
    check("PDF: título y autor", info["meta"].get("Title") == "Informe de prueba" and info["meta"].get("Author") == "Equipo de pruebas", info["meta"])
    check("PDF: fuente Times", b"Times-" in pdf_path.read_bytes())
    flat = [" ".join(t.split()) for t in text]  # los saltos de línea del PDF dependen del ancho
    check("PDF: encabezado y pie con números", "Cabecera de prueba" in flat[0] and "Página 1 de 2" in flat[0] and "Página 2 de 2" in flat[1], flat[0][-80:])
    check("PDF: el encabezado no está pegado al borde", info["header_x"] is not None and info["header_x"] > 100, info["header_x"])
    check("PDF: título y párrafo con caracteres difíciles", "Resumen del proyecto" in flat[0] and "'simples'" in flat[0] and '"dobles"' in flat[0]
          and "\\ invertida" in flat[0] and "ñ, á, ü, €" in flat[0], flat[0][:300])
    check("PDF: lista numerada, tabla y columnas", all(s in flat[0] for s in ("1. Primero", "3. Tercero", "Producto", "3,50 €", "Columna izquierda")), flat[0])
    check("PDF: segunda página", "Texto de la segunda página" in flat[1], flat[1])
    page.locator(".tab", has_text="Crear PDF").click()
    page.wait_for_timeout(300)

    # ── 3. El código como archivo ──────────────────────────────────────────
    view(page, "Código")
    page.locator(".create__editor .cm-content").click()
    page.keyboard.press("Control+End")
    page.keyboard.insert_text("\n// un cambio")
    page.wait_for_timeout(200)
    check("cambio: marca en el nombre", file_label(page).startswith("•"), file_label(page))
    with page.expect_download() as dl:
        page.keyboard.press("Control+s")
    check("Ctrl+S: guarda en el mismo archivo", dl.value.suggested_filename == "Informe de prueba.json5", dl.value.suggested_filename)
    page.wait_for_timeout(200)
    check("Ctrl+S: sin marca", file_label(page) == "Informe de prueba.json5", file_label(page))
    page.wait_for_timeout(1300)
    page.reload()
    page.locator(".create .cm-editor").wait_for(timeout=60_000)
    check("recargar: recuerda el archivo sin cambios", file_label(page) == "Informe de prueba.json5", file_label(page))
    page.locator(".create__editor .cm-content").click()
    page.keyboard.press("Control+End")
    page.keyboard.insert_text("\n// otro")
    page.wait_for_timeout(1500)
    page.reload()
    page.locator(".create .cm-editor").wait_for(timeout=60_000)
    check("recargar: recuerda que hay cambios", file_label(page).startswith("•"), file_label(page))

    # Guardar como: otro nombre (sin selector del sistema, el navegador descarga)
    with page.expect_download() as dl:
        page.keyboard.press("Control+Shift+S")
    check("Ctrl+Shift+S: guarda una copia", dl.value.suggested_filename.endswith(".json5"))

    # Abrir un .json5
    opened = OUT / "abierto.json5"
    opened.write_text("// desde un archivo\n{ content: [{ text: 'Abierto desde un archivo', fontSize: 20 }] }\n", encoding="utf-8")
    before_open = code(page)
    with page.expect_file_chooser() as fc:
        menu(page, "Archivo", "Abrir código")
    fc.value.set_files(str(opened))
    page.wait_for_function("() => document.querySelector('.create__file')?.textContent.includes('abierto.json5')", timeout=30_000)
    settle(page)
    check("abrir: el código del archivo", "Abierto desde un archivo" in code(page) and pages(page) == 1 and not problem(page), code(page)[:80])
    check("abrir: el nombre sin marca", file_label(page) == "abierto.json5", file_label(page))
    page.locator(".create__editor .cm-content").click()
    page.keyboard.press("Control+z")
    page.wait_for_timeout(300)
    check("abrir: Ctrl+Z vuelve al código anterior", code(page) == before_open)
    page.keyboard.press("Control+y")
    page.wait_for_timeout(300)
    check("abrir: Ctrl+Y lo vuelve a abrir, sin marca", "Abierto desde un archivo" in code(page) and file_label(page) == "abierto.json5", file_label(page))

    # Abrir algo que no es texto
    binary = OUT / "no-es-texto.json5"
    binary.write_bytes(b"\x89PNG\r\n\x1a\n\xff\xfe\xfa\x00\x01")
    with page.expect_file_chooser() as fc:
        menu(page, "Archivo", "Abrir código")
    fc.value.set_files(str(binary))
    page.wait_for_timeout(1500)
    check("abrir: un archivo que no es texto avisa", toasts(page, "no es un archivo de texto") == 1)
    check("abrir: y no cambia nada", "Abierto desde un archivo" in code(page) and file_label(page) == "abierto.json5", file_label(page))

    # Cancelar el selector no cambia nada
    with page.expect_file_chooser() as fc:
        menu(page, "Archivo", "Abrir código")
    fc.value.set_files([])
    page.wait_for_timeout(800)
    check("abrir: cancelar no cambia nada", "Abierto desde un archivo" in code(page))

    # ── 4. El código no cabe en el almacenamiento ──────────────────────────
    menu(page, "Archivo", "Nuevo documento en blanco")
    page.evaluate("""() => {
        const real = Storage.prototype.setItem;
        window.__realSetItem = real;
        Storage.prototype.setItem = function (key, value) {
            if (key === 'create-pdf-code') throw new DOMException('lleno', 'QuotaExceededError');
            return real.call(this, key, value);
        };
    }""")
    set_code(page, "{ content: ['Un documento con imágenes muy grandes'] }")
    page.wait_for_timeout(1500)
    check("lleno: avisa", toasts(page, "demasiado grande para recordarlo") == 1)
    page.keyboard.insert_text(" ")
    page.wait_for_timeout(1500)
    check("lleno: avisa una sola vez", toasts(page, "demasiado grande para recordarlo") == 1)
    page.evaluate("() => { Storage.prototype.setItem = window.__realSetItem; }")

    # ── 2. Las plantillas ──────────────────────────────────────────────────
    view(page, "Diseño")
    for name, expected_pages in (("Primeros pasos", 1), ("Carta", 1), ("Factura", 1), ("Informe con índice", 4)):
        menu(page, "Plantillas", name)
        settle(page)
        names = items(page)
        failed = []
        for i in range(len(names)):
            pick(page, i)
            if page.locator(".design__props .design__title").count() != 1:
                failed.append(names[i])
        # Cambiar algo como lo haría alguien: el primer texto editable
        changed = False
        for i in range(1, len(names)):
            pick(page, i)
            box = page.locator(".design__props textarea")
            if box.count():
                box.first.fill(f"Cambiado en {name}")
                changed = True
                break
        settle(page)
        check(f"plantilla «{name}»: cada bloque se puede elegir", not failed, failed)
        check(f"plantilla «{name}»: editada sin error ({expected_pages} pág.)",
              changed and f"Cambiado en {name}" in code(page) and not problem(page) and pages(page) == expected_pages,
              (problem(page), pages(page)))
    # En la factura, una celda de la tabla
    menu(page, "Plantillas", "Factura")
    settle(page)
    table = next(i for i, n in enumerate(items(page)) if n.startswith("Tabla"))
    pick(page, table)
    page.get_by_label("Celdas 2, 1").fill("Servicio cambiado")
    settle(page)
    check("factura: celda cambiada", "Servicio cambiado" in code(page) and not problem(page), problem(page))
    page.screenshot(path=OUT / "usuario-factura.png")

    # El selector Código / Diseño y el menú Archivo en inglés
    ctx.close()
    ctx, page = new_page(b, locale="en-US")
    page.goto(URL + "/crear")
    page.locator(".create .cm-editor").wait_for(timeout=120_000)
    page.locator(".create__bar button", has_text="File").click()
    labels = page.locator(".menu__item").all_inner_texts()
    check("en: menú File", [label.strip() for label in labels] == ["New blank document", "Open code…", "Save code (Ctrl+S)", "Save code as… (Ctrl+Shift+S)"], labels)
    page.keyboard.press("Escape")
    b.close()

finish()
