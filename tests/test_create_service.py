"""Servicio ``create`` («Crear PDF»): abrir y guardar el código como archivo .json5.

Con un Host de mentira (escritorio) y con el ``BrowserHost`` de la versión de navegador. Nada toca
los archivos ni los ajustes de la persona: todo va a ``tmp_path``.
"""
import pytest

from app.backend.rpc import UserError
from app.backend.services import create as create_module
from app.backend.services.create import CreateService, code_name
from app.browser.files import Files
from app.browser.host import BrowserHost
from tests.test_browser import FakeChannel


class DialogHost:
    """Los diálogos responden lo que diga la prueba y apuntan qué sugirieron."""

    def __init__(self, pick=None, save_to=None):
        self.pick = pick
        self.save_to = save_to
        self.suggested: list[str] = []
        self.picks = 0

    def pick_code(self):
        self.picks += 1
        return self.pick

    def save_code(self, suggested_path):
        self.suggested.append(suggested_path)
        return self.save_to

    def read_file(self, path):
        with open(path, "rb") as f:
            return f.read()

    def write_file(self, path, data):
        with open(path, "wb") as f:
            f.write(data)


CODE = "// pdfmake\n{ content: ['Hola, ñandú'] }\n"


def test_first_save_asks_where_with_the_title_as_name(tmp_path):
    target = tmp_path / "Informe.json5"
    host = DialogHost(save_to=str(target))
    saved = CreateService(host).save_code(CODE, "Informe")
    assert saved == {"path": str(target), "name": "Informe.json5"}
    assert host.suggested[0].endswith("Informe.json5")
    assert target.read_text(encoding="utf-8") == CODE


def test_save_again_writes_the_same_file_without_asking(tmp_path):
    target = tmp_path / "doc.json5"
    host = DialogHost(save_to=str(target))
    service = CreateService(host)
    path = service.save_code(CODE, "doc")["path"]
    service.save_code("{ content: ['otro'] }", "doc", path)
    assert len(host.suggested) == 1
    assert target.read_text(encoding="utf-8") == "{ content: ['otro'] }"


def test_a_path_not_chosen_in_a_dialog_is_never_written(tmp_path):
    """La ventana no puede escribir donde quiera: una ruta que no salió de un diálogo pregunta."""
    victim = tmp_path / "otro.txt"
    victim.write_text("intacto", encoding="utf-8")
    host = DialogHost(save_to=None)
    assert CreateService(host).save_code(CODE, "doc", str(victim)) is None
    assert victim.read_text(encoding="utf-8") == "intacto"
    # Sí sirve para sugerir la carpeta (el archivo de una sesión anterior).
    assert host.suggested == [str(tmp_path / "doc.json5")]


def test_cancelled_save_writes_nothing(tmp_path):
    host = DialogHost(save_to=None)
    assert CreateService(host).save_code(CODE, "doc") is None
    assert list(tmp_path.iterdir()) == []


def test_the_next_save_suggests_the_last_folder(tmp_path):
    first = tmp_path / "a.json5"
    host = DialogHost(save_to=str(first))
    service = CreateService(host)
    service.save_code(CODE, "a")
    service.save_code(CODE, "b", None)
    assert host.suggested[1] == str(tmp_path / "b.json5")


def test_open_reads_the_text_and_save_goes_back_to_it(tmp_path):
    source = tmp_path / "carta.json5"
    source.write_bytes("﻿".encode() + CODE.encode("utf-8"))  # con BOM, como lo deja el Bloc de notas
    host = DialogHost(pick=str(source))
    service = CreateService(host)
    opened = service.open_code()
    assert opened == {"path": str(source), "name": "carta.json5", "text": CODE}
    service.save_code("{ content: [] }", "carta", opened["path"])
    assert host.suggested == []
    assert source.read_text(encoding="utf-8") == "{ content: [] }"


def test_cancelled_open_gives_nothing():
    assert CreateService(DialogHost(pick=None)).open_code() is None


def test_open_refuses_what_is_not_text(tmp_path):
    binary = tmp_path / "foto.json5"
    binary.write_bytes(b"\x89PNG\r\n\x1a\n\xff\xfe\x00")
    with pytest.raises(UserError) as error:
        CreateService(DialogHost(pick=str(binary))).open_code()
    assert error.value.code == "not_text"


def test_open_refuses_huge_files(tmp_path, monkeypatch):
    monkeypatch.setattr(create_module, "MAX_BYTES", 10)
    big = tmp_path / "grande.json5"
    big.write_text("{ content: ['" + "x" * 20 + "'] }", encoding="utf-8")
    with pytest.raises(UserError) as error:
        CreateService(DialogHost(pick=str(big))).open_code()
    assert error.value.code == "too_big"


def test_a_failed_write_is_a_user_error(tmp_path):
    folder = tmp_path / "carpeta.json5"
    folder.mkdir()  # no se puede escribir un archivo donde hay una carpeta
    with pytest.raises(UserError) as error:
        CreateService(DialogHost(save_to=str(folder))).save_code(CODE, "x")
    assert error.value.code == "save_failed"


def test_bad_code_is_refused():
    with pytest.raises(UserError):
        CreateService(DialogHost()).save_code(None, "x")  # type: ignore[arg-type]


@pytest.mark.parametrize(("name", "expected"), [
    ("Informe trimestral", "Informe trimestral.json5"),
    ("informe.json5", "informe.json5"),
    ("datos.json", "datos.json5"),
    ("Factura.pdf", "Factura.json5"),
    ("v1.2 final", "v1.2 final.json5"),
    ('Q1: ventas/costes "2026"?', "Q1_ ventas_costes _2026__.json5"),
    ("Ventas 1/2", "Ventas 1_2.json5"),
    ("   ", "Documento.json5"),
    ("", "Documento.json5"),
    ("...", "Documento.json5"),
])
def test_code_name(name, expected):
    assert code_name(name) == expected


# ── Versión de navegador ─────────────────────────────────────────────────────

@pytest.fixture
def browser(tmp_path):
    return BrowserHost(FakeChannel(), Files(tmp_path))


def test_browser_open_asks_the_window_for_code_and_reads_it(browser, tmp_path):
    path = str(tmp_path / "1" / "doc.json5")
    browser._channel.window[path] = CODE.encode("utf-8")
    browser._channel.replies["pick"] = ([path], b"")
    opened = CreateService(browser).open_code()
    assert opened["text"] == CODE
    assert browser._channel.asked[0][1] == {"multiple": False, "code": True}


def test_browser_save_reaches_the_window_each_time(browser, tmp_path):
    path = str(tmp_path / "2" / "doc.json5")
    browser._channel.replies["save"] = (path, b"")
    service = CreateService(browser)
    saved = service.save_code(CODE, "doc")
    assert browser._channel.asked[-1][1] == {"name": "doc.json5", "kind": "json5"}
    service.save_code("{ content: [] }", "doc", saved["path"])
    assert browser._channel.kept[path] == b"{ content: [] }"
    assert [asked[0] for asked in browser._channel.asked] == ["save"]
