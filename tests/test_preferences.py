"""Preferencias de la app (``app/backend/settings.py`` y el servicio ``app``).

Todas en un JSON temporal: nunca las del perfil del usuario.
"""

from __future__ import annotations

import json

import pytest

import app  # noqa: F401  (añade src/ al sys.path)
from app.backend.rpc import UserError
from app.backend.services.app_service import AppService
from app.backend.settings import Settings


class TitleBar:
    """Host mínimo: solo lo que usa el servicio ``app`` para el tema."""

    def __init__(self) -> None:
        self.dark: list[bool] = []

    def apply_theme(self, dark: bool) -> None:
        self.dark.append(dark)


def _service(tmp_path, **kwargs) -> tuple[AppService, TitleBar]:
    host = TitleBar()
    return AppService(host, Settings(tmp_path / "s.json", **kwargs)), host


def test_factory_preferences(tmp_path):
    svc, _ = _service(tmp_path)
    assert svc.settings() == {
        "theme": "light",
        "dark_theme": False,
        "language": None,  # la interfaz elige la del sistema
        "viewer_zoom": "auto",
        "viewer_mode": "continuous",
        "viewer_thumbnails": True,
    }


def test_old_dark_theme_becomes_the_dark_theme(tmp_path):
    (tmp_path / "s.json").write_text(json.dumps({"dark_theme": True}))
    svc, _ = _service(tmp_path)
    assert svc.settings()["theme"] == "dark"


def test_system_theme_keeps_what_the_window_shows(tmp_path):
    svc, host = _service(tmp_path)
    svc.set_theme("system", True)
    assert host.dark == [True]  # la barra de título, oscura
    saved = json.loads((tmp_path / "s.json").read_text())
    assert saved["theme"] == "system" and saved["dark_theme"] is True
    assert svc.settings()["theme"] == "system"


def test_rejects_an_unknown_theme(tmp_path):
    svc, host = _service(tmp_path)
    with pytest.raises(UserError):
        svc.set_theme("sepia", False)
    assert host.dark == [] and not (tmp_path / "s.json").exists()


def test_saves_valid_preferences(tmp_path):
    svc, _ = _service(tmp_path)
    svc.set_preference("language", "en")
    svc.set_preference("viewer_zoom", "width")
    svc.set_preference("viewer_mode", "double")
    svc.set_preference("viewer_thumbnails", False)
    prefs = Settings(tmp_path / "s.json").preferences()
    assert (prefs["language"], prefs["viewer_zoom"], prefs["viewer_mode"], prefs["viewer_thumbnails"]) == (
        "en", "width", "double", False,
    )


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("language", "fr"),
        ("viewer_zoom", "200"),
        ("viewer_mode", None),
        ("viewer_thumbnails", 1),  # 1 == True en Python: tiene que ser un booleano de verdad
        ("theme", "dark"),  # el tema va por set_theme (cambia también la barra de título)
        ("dark_theme", True),
        ("__class__", "x"),
    ],
)
def test_rejects_invalid_preferences(tmp_path, key, value):
    svc, _ = _service(tmp_path)
    with pytest.raises(UserError):
        svc.set_preference(key, value)
    assert not (tmp_path / "s.json").exists()


def test_installer_chooses_the_first_language(tmp_path):
    defaults = tmp_path / "defaults.ini"
    defaults.write_text("[app]\nlanguage = en\n", encoding="utf-8")
    svc, _ = _service(tmp_path, defaults_file=defaults)
    assert svc.settings()["language"] == "en"
    svc.set_preference("language", "es")  # lo elegido en Configuración manda
    assert svc.settings()["language"] == "es"


@pytest.mark.parametrize("content", ["[app]\nlanguage = klingon\n", "no es un ini", ""])
def test_ignores_a_broken_installer_file(tmp_path, content):
    defaults = tmp_path / "defaults.ini"
    defaults.write_text(content, encoding="utf-8")
    svc, _ = _service(tmp_path, defaults_file=defaults)
    assert svc.settings()["language"] is None


def test_python_speaks_the_language_of_the_window(tmp_path):
    from pdf_core import i18n

    svc, _ = _service(tmp_path)
    try:
        svc.use_language("en")
        assert i18n.tr("Contraseña incorrecta") == "Incorrect password"
        with pytest.raises(UserError):
            svc.use_language("fr")
    finally:
        i18n.set_language("es")
    assert i18n.tr("Contraseña incorrecta") == "Contraseña incorrecta"
