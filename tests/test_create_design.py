"""«Crear PDF», panel Diseño (app/ui/src/tools/create): el código como árbol con posiciones
(source.ts), las ediciones pequeñas del código (edits.ts) y los bloques del documento (blocks.ts).

Se ejecutan los módulos de la interfaz con Node, como test_create_pdf.py.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

CREATE = Path(__file__).resolve().parents[1] / "app" / "ui" / "src" / "tools" / "create"


def _run(body: str) -> object:
    """Ejecuta `body` con los módulos importados (y `edit`, que aplica cambios) y devuelve lo que imprime."""
    if shutil.which("node") is None:
        pytest.skip("hace falta Node")
    script = (
        f"import * as S from '{(CREATE / 'source.ts').as_uri()}';"
        f"import * as E from '{(CREATE / 'edits.ts').as_uri()}';"
        f"import * as B from '{(CREATE / 'blocks.ts').as_uri()}';"
        "const JSON5 = (await import('json5')).default;"
        "const tree = (code) => S.parseSource(code);"
        "const edit = (code, fn) => { const t = tree(code); return E.applyChanges(code, fn(t)); };"
        f"const out = await (async () => {{ {body} }})(); console.log(JSON.stringify(out));"
    )
    done = subprocess.run(["node", "--no-warnings", "--input-type=module", "-e", script],
                          capture_output=True, text=True, encoding="utf-8", check=True,
                          cwd=CREATE.parents[2])  # app/ui: encuentra json5 en node_modules
    return json.loads(done.stdout)


def _edit(code: str, fn: str) -> str:
    return _run(f"return edit({json.dumps(code)}, (t) => {fn});")  # type: ignore[return-value]


# ── source.ts ───────────────────────────────────────────────────────────────

SAMPLE = """// comentario
{
  /* bloque */ info: { title: 'Hola\\n"tú"', 'raro-key': -1.5e2 },
  content: ['a', { text: "b", bold: true, }, [1, 0x1F, +Infinity, null, false],],
}
"""


def test_reads_the_same_values_as_json5():
    assert _run(f"const c = {json.dumps(SAMPLE)}; return [S.plain(tree(c)), JSON5.parse(c)];") == [
        {"info": {"title": 'Hola\n"tú"', "raro-key": -150}, "content": ["a", {"text": "b", "bold": True}, [1, 31, None, None, False]]},
    ] * 2  # Infinity → null en JSON, en los dos


def test_every_node_knows_its_place_in_the_code():
    spans = _run(f"""
        const c = {json.dumps(SAMPLE)}; const t = tree(c);
        const content = S.entryOf(t, 'content');
        return [c.slice(content.from, content.to).slice(0, 14), ...content.value.items.map((n) => c.slice(n.from, n.to))];
    """)
    assert spans == ["content: ['a',", "'a'", '{ text: "b", bold: true, }', "[1, 0x1F, +Infinity, null, false]"]


@pytest.mark.parametrize("code", ["{ content: [ 'a' ", "{ a: 1 b: 2 }", "{ a: 'x\ny' }", "{ 1: 2 }", "[1] x"])
def test_invalid_code_is_null(code):
    assert _run(f"return tree({json.dumps(code)});") is None


def test_to_json5_breaks_long_values_into_lines():
    assert _run("return S.toJson5({ text: 'it\\'s', n: [1, 2] });") == "{ text: 'it\\'s', n: [1, 2] }"
    long = _run("return S.toJson5({ a: 'x'.repeat(40), b: 'y'.repeat(40) }, '  ');")
    assert long == "{\n    a: '" + "x" * 40 + "',\n    b: '" + "y" * 40 + "',\n  }"


# ── edits.ts ────────────────────────────────────────────────────────────────

DOC = """{
  // el título
  info: { title: 'Viejo' },
  content: [
    'uno', // primero
    { text: 'dos' },
    'tres'
  ],
}
"""


def test_set_key_changes_only_that_value():
    out = _edit(DOC, f"E.setPath({json.dumps(DOC)}, t, ['info', 'title'], 'Nuevo')")
    assert out == DOC.replace("'Viejo'", "'Nuevo'")


def test_set_key_adds_to_inline_and_multiline_objects():
    out = _edit(DOC, f"E.setKey({json.dumps(DOC)}, S.entryOf(t, 'info').value, 'author', 'Ana')")
    assert "info: { title: 'Viejo', author: 'Ana' }," in out
    out = _edit(DOC, f"E.setKey({json.dumps(DOC)}, t, 'pageSize', 'A5')")
    assert out.endswith("  ],\n  pageSize: 'A5',\n}\n")
    assert "// el título" in out


def test_set_path_creates_missing_objects():
    code = "{ content: [] }"
    assert _edit(code, f"E.setPath({json.dumps(code)}, t, ['defaultStyle', 'font'], 'Times')") == (
        "{ content: [], defaultStyle: { font: 'Times' } }")


def test_removing_a_key_takes_its_line_and_comma():
    code = "{\n  a: 1,\n  b: 2, // nota\n  c: 3\n}"
    assert _edit(code, f"E.setKey({json.dumps(code)}, t, 'b', undefined)") == "{\n  a: 1,\n  c: 3\n}"
    assert _edit(code, f"E.setKey({json.dumps(code)}, t, 'c', undefined)") == "{\n  a: 1,\n  b: 2, // nota\n}"
    inline = "{ a: 1, b: 2 }"
    assert _edit(inline, f"E.setKey({json.dumps(inline)}, t, 'b', undefined)") == "{ a: 1 }"
    assert _edit(inline, f"E.setKey({json.dumps(inline)}, t, 'a', undefined)") == "{ b: 2 }"


def test_append_after_a_line_comment_goes_on_a_new_line():
    out = _run(f"""const c = {json.dumps(DOC)}; const list = S.entryOf(tree(c), 'content').value;
        return E.applyChanges(c, E.insertItem(c, list, 1, "'nuevo'"));""")
    assert "    'uno', // primero\n    'nuevo',\n    { text: 'dos' }," in out
    out = _run(f"""const c = {json.dumps(DOC)}; const list = S.entryOf(tree(c), 'content').value;
        return E.applyChanges(c, E.insertItem(c, list, 99, "'cuatro'"));""")
    assert "    'tres',\n    'cuatro'\n  ]," in out


def test_swap_and_remove_items():
    out = _run(f"""const c = {json.dumps(DOC)}; const list = S.entryOf(tree(c), 'content').value;
        return [E.applyChanges(c, E.swapItems(c, list, 1)), E.applyChanges(c, E.removeItem(c, list, 2))];""")
    assert "'uno', // primero\n    'tres',\n    { text: 'dos' }\n  ]" in out[0]
    assert "    'uno', // primero\n    { text: 'dos' },\n  ]," in out[1]


def test_strings_keep_their_quotes():
    code = '{ content: ["Hola"] }'
    out = _run(f"""const c = {json.dumps(code)}; const s = S.entryOf(tree(c), 'content').value.items[0];
        return E.applyChanges(c, E.replaceNode(c, s, 'Di "sí"'));""")
    assert out == '{ content: ["Di \\"sí\\""] }'


# ── blocks.ts ───────────────────────────────────────────────────────────────

BLOCKS = """{
  content: [
    'Hola',
    { text: '', pageBreak: 'after' },
    { image: 'data:image/png;base64,AAA', width: 100 },
    { table: { body: [['a', { text: 'b', bold: true }], ['c', 'd']] } },
    { ul: ['x', 'y'] },
    { columns: [{ text: 'izq' }, ['p', 'q']] },
    { toc: {} },
    42,
  ],
}
"""


def _blocks(fn: str) -> object:
    return _run(f"const code = {json.dumps(BLOCKS)}; const d = B.readDesign(tree(code)); {fn}")


def test_blocks_and_their_kinds():
    kinds = _blocks("return B.flatten(d.blocks).map((b) => [b.path, b.kind]);")
    assert kinds == [
        [[0], "text"], [[1], "pageBreak"], [[2], "image"], [[3], "table"], [[4], "list"],
        [[5], "columns"], [[5, 0], "text"], [[5, 1], "stack"], [[5, 1, 0], "text"], [[5, 1, 1], "text"],
        [[6], "toc"], [[7], "other"],
    ]


def test_block_at_cursor_is_the_innermost():
    assert _blocks("return B.blockAtPosition(d.blocks, code.indexOf(\"'q'\")).path;") == [5, 1, 1]
    assert _blocks("return B.blockAtPosition(d.blocks, code.indexOf('content')) ?? null;") is None


def test_a_plain_text_becomes_an_object_when_styled():
    out = _blocks("return E.applyChanges(code, B.setProp(code, d.blocks[0].node, 'bold', true));")
    assert "    { text: 'Hola', bold: true }," in out
    out = _blocks("return E.applyChanges(code, B.setProp(code, d.blocks[0].node, 'text', 'Adiós'));")
    assert "    'Adiós'," in out


def test_table_cells_rows_and_columns():
    assert _blocks("return B.tableRows(d.blocks[3].node).map((r) => r.items.map(B.cellText));") == [["a", "b"], ["c", "d"]]
    out = _blocks("""const rows = B.tableRows(d.blocks[3].node);
        return E.applyChanges(code, B.setCell(code, rows[0].items[1], 'B'));""")
    assert "{ text: 'B', bold: true }" in out
    out = _blocks("return E.applyChanges(code, B.addRow(code, d.blocks[3].node));")
    assert "body: [['a', { text: 'b', bold: true }], ['c', 'd'], ['', '']]" in out
    out = _blocks("return E.applyChanges(code, B.addColumn(code, d.blocks[3].node));")
    assert "body: [['a', { text: 'b', bold: true }, ''], ['c', 'd', '']]" in out
    out = _blocks("return E.applyChanges(code, B.removeColumn(code, d.blocks[3].node));")
    assert "body: [['a'], ['c']]" in out


def test_list_items():
    assert _blocks("return B.listItems(d.blocks[4].node);") == ["x", "y"]


def test_move_duplicate_remove_and_insert_blocks():
    out = _blocks("return E.applyChanges(code, B.moveBlock(code, d.blocks[0], 1));")
    assert out.index("pageBreak") < out.index("'Hola'")
    out = _blocks("return E.applyChanges(code, B.duplicateBlock(code, d.blocks[4]));")
    assert out.count("{ ul: ['x', 'y'] },") == 2
    out = _blocks("return E.applyChanges(code, B.removeBlock(code, d.blocks[2]));")
    assert "image" not in out and "    { text: '', pageBreak: 'after' },\n    { table:" in out
    out = _blocks("return E.applyChanges(code, B.insertBlock(code, d.content, 1, B.newBlock('table', 'T')));")
    assert "    'Hola',\n    {\n      table: {\n        headerRows: 1," in out
    assert _run(f"const c = {json.dumps(BLOCKS)}; const d = B.readDesign(tree(c));"
                "const out = E.applyChanges(c, B.insertBlock(c, d.content, 1, B.newBlock('table', 'T')));"
                "return S.plain(tree(out)).content[1];") == {
        "table": {"headerRows": 1, "widths": ["*", "*"], "body": [["T", "T"], ["", ""]]}}


@pytest.mark.parametrize("code, wrapped", [
    ("['a', 'b']", {"content": ["a", "b"]}),
    ("'solo'", {"content": ["solo"]}),
    ("{ content: 'solo' }", {"content": ["solo"]}),
])
def test_documents_without_a_list_are_wrapped(code, wrapped):
    assert _run(f"const c = {json.dumps(code)}; const t = tree(c);"
                "const out = E.applyChanges(c, B.wrapChanges(c, t));"
                "return [B.readDesign(t).reason, S.plain(tree(out)), B.readDesign(tree(out)).ok];") == ["wrap", wrapped, True]


def test_margins():
    assert _run("return [B.marginOf(5), B.marginOf([1, 2]), B.marginOf([1, 2, 3, 4]), B.marginOf('x')];") == [
        [5, 5, 5, 5], [1, 2, 1, 2], [1, 2, 3, 4], None]


# ── Números de los campos del panel ─────────────────────────────────────────

@pytest.mark.parametrize(("text", "negative", "expected"), [
    ("12", False, 12),
    ("12,5", False, 12.5),  # en español, con coma: antes el campo de número del navegador daba 125
    ("12.5", False, 12.5),
    (" 0,75 ", False, 0.75),
    (",5", False, 0.5),
    ("7,", False, 7),
    ("", False, "vacío"),
    ("   ", False, "vacío"),
    ("abc", False, None),
    ("12abc", False, None),
    ("1.000,5", False, None),  # separador de miles: ambiguo, mejor no adivinar
    ("1e3", False, None),
    ("-5", False, None),
    ("-5", True, -5),
    ("-2,5", True, -2.5),
])
def test_parse_number(text, negative, expected):
    got = _run(f"const v = B.parseNumber({json.dumps(text)}, {json.dumps(negative)}); return v === undefined ? 'vacío' : v;")
    assert got == expected


def test_format_number_uses_the_language_decimal():
    assert _run("return [B.formatNumber(12.5, ','), B.formatNumber(12.5, '.'), B.formatNumber(3, ','),"
                " B.formatNumber(undefined, ','), B.formatNumber('x', ',')];") == ["12,5", "12.5", "3", "", ""]
