"""Idiomas: los mensajes de Python (``pdf_core.i18n``) y los catálogos de la interfaz."""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

import app  # noqa: F401  (añade src/ al sys.path)
from app.backend.rpc import Registry, UserError, exposed
from pdf_core import i18n
from pdf_core.i18n_en import MESSAGES

ROOT = Path(__file__).resolve().parents[1]
CODE = [*ROOT.joinpath("app").rglob("*.py"), *ROOT.joinpath("src", "pdf_core").rglob("*.py")]


@pytest.fixture
def english():
    i18n.set_language("en")
    yield
    i18n.set_language("es")


def _template(node: ast.AST) -> str | None:
    """El texto de un literal o de una f-string, con ``{}`` en lugar de lo que se interpola."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(part.value if isinstance(part, ast.Constant) else "{}" for part in node.values)
    return None


def _messages(call_names: set[str]) -> dict[str, str]:
    found: dict[str, str] = {}
    for path in CODE:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and node.args):
                continue
            name = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
            text = _template(node.args[0]) if name in call_names else None
            if text and re.search(r"[A-Za-zÁ-úñ]{2,}", text):
                found.setdefault(text, f"{path.relative_to(ROOT)}:{node.lineno}")
    return found


def test_spanish_is_the_message_itself():
    assert i18n.tr("Contraseña incorrecta") == "Contraseña incorrecta"
    assert i18n.translate("No se pudo leer a.pdf: roto") == "No se pudo leer a.pdf: roto"


def test_english_messages_and_templates(english):
    assert i18n.tr("Contraseña incorrecta") == "Incorrect password"
    assert i18n.tr("Archivo {} de {}: {}", 1, 3, "a.pdf") == "File 1 of 3: a.pdf"
    assert i18n.tr("Un mensaje que aún no está traducido") == "Un mensaje que aún no está traducido"


def test_translates_a_composed_message_and_what_it_carries(english):
    assert i18n.translate("No se pudo leer informe final.pdf: Contraseña incorrecta") == (
        "Couldn't read informe final.pdf: Incorrect password"
    )
    assert i18n.translate("Contraseña de apertura: La contraseña está vacía.") == "Open password: The password is empty."
    assert i18n.translate("algo desconocido") == "algo desconocido"


def test_user_errors_reach_the_window_translated(english):
    class Service:
        @exposed
        def fails(self):
            raise UserError("No se pudo abrir contrato.pdf: El PDF está protegido con contraseña", "open_failed")

    registry = Registry()
    registry.register("svc", Service())
    assert registry.dispatch("svc.fails")["error"] == {
        "code": "open_failed",
        "message": "Couldn't open contrato.pdf: The PDF is password protected",
    }


def test_every_tr_message_has_an_english_version():
    missing = {text: where for text, where in _messages({"tr"}).items() if text not in MESSAGES}
    assert not missing, f"Faltan en pdf_core/i18n_en.py: {missing}"


def test_every_user_error_has_an_english_version():
    missing = {text: where for text, where in _messages({"UserError"}).items() if text not in MESSAGES}
    assert not missing, f"Faltan en pdf_core/i18n_en.py: {missing}"


@pytest.mark.parametrize(("spanish", "english"), MESSAGES.items())
def test_translation_keeps_the_placeholders(spanish, english):
    assert spanish.count("{}") == english.count("{}")
    assert english.strip() and "{0" not in english


def test_ui_catalogs_have_the_same_languages():
    texts = ROOT / "app" / "ui" / "src" / "texts"
    es = sorted(p.name for p in (texts / "es").glob("*.ts"))
    en = sorted(p.name for p in (texts / "en").glob("*.ts"))
    assert es == en


# ── Ayuda ────────────────────────────────────────────────────────────────────
def test_help_in_english_uses_its_folder_and_the_same_images(tmp_path, english):
    from app.backend.services.help import HelpService

    assets = tmp_path / "assets"
    (assets / "ayuda" / "en").mkdir(parents=True)
    (assets / "ayuda_img").mkdir()
    (assets / "ayuda_img" / "a.png").write_bytes(b"\x89PNG fake")
    (assets / "ayuda" / "01_VISOR.md").write_text("# :file-text: Visor\n\nLeer.\n", encoding="utf-8")
    (assets / "ayuda" / "en" / "01_VISOR.md").write_text(
        "# :file-text: Viewer\n\nRead.\n\n## Moving\n\n![a](/ayuda_img/a.png) Press `Ctrl+Shift+PgDn` or `Del`.\n\n"
        "> **Tip:** use it.\n",
        encoding="utf-8",
    )
    svc = HelpService((assets / "ayuda",))
    assert [g["title"] for g in svc.documents()] == ["Viewer"]
    html = svc.document("01_VISOR.md")["html"]
    assert 'src="data:image/png;base64,' in html
    assert "<kbd>PgDn</kbd>" in html and "<kbd>Del</kbd>" in html
    assert 'class="callout callout--tip"' in html
    assert [h["file"] for h in svc.search("moving")] == ["01_VISOR.md"]
    i18n.set_language("es")
    assert [g["title"] for g in svc.documents()] == ["Visor"]


def test_real_english_guides_match_the_spanish_ones(english):
    from app.backend.services.help import DOCS_DIRS, HelpService

    base = next(d for d in DOCS_DIRS if d.is_dir())
    assert sorted(p.name for p in (base / "en").glob("*.md")) == sorted(p.name for p in base.glob("*.md"))
    svc = HelpService()
    for guide in svc.documents():
        assert guide["title"] and guide["icon"] and guide["summary"], guide["file"]
        html = svc.document(guide["file"])["html"]
        assert 'src="/ayuda_img/' not in html, guide["file"]
        for link in set(re.findall(r'href="ayuda:([^"#]+)', html)) - {"atajos"}:  # atajos: la guía de la interfaz
            assert any(link in g["file"].lower() for g in svc.documents()), (guide["file"], link)
