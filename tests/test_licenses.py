"""``installer/licenses.py``: los textos de las licencias de terceros (docs/web/licencias.md)."""
import pytest

from installer import licenses
from installer.licenses import Component

if not (licenses.UI / "node_modules").is_dir():
    pytest.skip("faltan los paquetes de la interfaz (pnpm install)", allow_module_level=True)


def test_every_dependency_has_its_license_in_the_file_that_ships_with_the_app():
    """Si falla: ``uv run python installer/licenses.py`` (y añadir el texto que falte)."""
    found = licenses.components()

    assert licenses.without_text(found) == []
    assert licenses.outdated(found, licenses.TARGET.read_text(encoding="utf-8")) == []


def test_a_new_dependency_without_text_or_with_another_version_is_noticed(tmp_path):
    text = tmp_path / "LICENSE"
    text.write_text("MIT", encoding="utf-8")
    old, new = Component("a 1.0", "MIT", [text]), Component("a 2.0", "MIT", [text])
    written = licenses.render([old])

    assert licenses.outdated([old], written) == []
    assert licenses.outdated([new], written) == ["falta a 2.0: MIT", "sobra a 1.0: MIT"]
    assert licenses.without_text([new, Component("b 1.0", "MIT", []), Component("c 1.0", "MIT", [tmp_path / "no"])]) == [
        "b 1.0: MIT", "c 1.0: MIT"]


def test_a_text_shared_by_several_projects_is_written_once(tmp_path):
    text = tmp_path / "LICENSE"
    text.write_text("el mismo texto", encoding="utf-8")

    written = licenses.render([Component("a 1.0", "MIT", [text]), Component("b 1.0", "MIT", [text])])

    assert written.count("el mismo texto") == 1
    assert f"{licenses.RULE}\na 1.0\nb 1.0\n{licenses.RULE}" in written


def test_no_dependency_uses_a_strong_copyleft_license():
    """GPL y AGPL no caben con la licencia de la app. PyInstaller tiene una excepción para su arranque."""
    names = [c.entry for c in licenses.components() if "GPL" in c.license and not c.title.startswith("PyInstaller")]
    assert names == []
