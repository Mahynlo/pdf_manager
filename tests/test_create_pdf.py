"""«Crear PDF» (app/ui/src/tools/create/definition.ts): del código JSON5 a la definición de pdfmake.

Se ejecuta el módulo de la interfaz con Node, como el de las fuentes estándar (test_text_safety.py).
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

DEFINITION = Path(__file__).resolve().parents[1] / "app" / "ui" / "src" / "tools" / "create" / "definition.ts"


def _run(body: str) -> object:
    """Ejecuta `body` (JavaScript con `parseDefinition`, `findUrl` y `titleOf`) y devuelve lo que imprime."""
    if shutil.which("node") is None:
        pytest.skip("hace falta Node")
    script = (f"import {{ parseDefinition, findUrl, titleOf }} from '{DEFINITION.as_uri()}';"
              f"const out = (() => {{ {body} }})(); console.log(JSON.stringify(out));")
    done = subprocess.run(["node", "--no-warnings", "--input-type=module", "-e", script],
                          capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(done.stdout)


def _parse(code: str) -> dict:
    return _run(f"return parseDefinition({json.dumps(code)});")  # type: ignore[return-value]


def test_json5_with_comments_and_unquoted_keys():
    result = _parse("// un documento\n{ content: ['Hola', { text: 'Adiós', bold: true, },], }")
    assert result == {"definition": {"content": ["Hola", {"text": "Adiós", "bold": True}]}}


def test_a_list_or_a_text_alone_is_the_content():
    assert _parse("['uno', 'dos']") == {"definition": {"content": ["uno", "dos"]}}
    assert _parse("'solo texto'") == {"definition": {"content": "solo texto"}}


def test_syntax_error_has_line_and_column():
    problem = _parse("{\n  content: [ 'Hola'\n  pageSize: 'A4',\n}")["problem"]
    assert problem["kind"] == "syntax"
    assert (problem["line"], problem["column"]) == (3, 3)
    assert problem["detail"] == "invalid character 'p'"  # sin el «JSON5:» ni la posición


def test_unfinished_code_is_a_syntax_error():
    problem = _parse("{ content: [ 'Hola' ")["problem"]
    assert problem["kind"] == "syntax" and problem["detail"] == "invalid end of input"


@pytest.mark.parametrize("code", ["{ pageSize: 'A4' }", "42", "null", "{}"])
def test_without_content_is_not_a_document(code):
    assert _parse(code) == {"problem": {"kind": "shape"}}


@pytest.mark.parametrize("code, url", [
    ("{ content: [{ image: 'https://example.com/a.png' }] }", "https://example.com/a.png"),
    ("{ content: [{ stack: [{ image: ' HTTP://x.org/b.jpg' }] }] }", "HTTP://x.org/b.jpg"),
    ("{ content: [{ image: 'logo' }], images: { logo: 'https://example.com/logo.png' } }", "https://example.com/logo.png"),
    ("{ content: [], images: { logo: { url: 'http://example.com/l.png', headers: {} } } }", "http://example.com/l.png"),
    ("{ content: [], files: { f: { src: 'https://example.com/f.txt' } } }", "https://example.com/f.txt"),
])
def test_nothing_is_downloaded_from_the_internet(code, url):
    assert _parse(code) == {"problem": {"kind": "url", "url": url}}


def test_embedded_images_and_links_are_fine():
    code = ("{ content: [{ image: 'data:image/png;base64,iVBORw0KGgo=' },"
            " { text: 'web', link: 'https://example.com' }] }")
    assert "definition" in _parse(code)


def test_page_marks_in_header_and_footer_become_the_page_number():
    texts = _run("""
        const { definition } = parseDefinition("{ content: ['x'], header: 'Informe',"
            + " footer: { columns: ['Pág. {page}', { text: '{page} de {pages}' }] } }");
        return { header: definition.header, footer: typeof definition.footer, page: definition.footer(2, 5) };
    """)
    assert texts == {
        "header": "Informe",  # sin marcas: se queda como está
        "footer": "function",
        "page": {"columns": ["Pág. 2", {"text": "2 de 5"}]},
    }


def test_title_is_the_pdf_name():
    assert _run("return titleOf({ content: [], info: { title: ' Factura 3/2026: \"final\" ' } });") == "Factura 3 2026 final"
    assert _run("return titleOf({ content: [], info: { title: '  ' } });") is None
    assert _run("return titleOf({ content: [] });") is None


def test_find_url_ignores_plain_text():
    assert _run("return findUrl({ content: ['https://example.com es mi web', { text: 'http://a.b' }] });") is None
