"""Preferencias persistentes de la app en un JSON del perfil de usuario."""

from __future__ import annotations

import configparser
import json
import logging
import sys
from pathlib import Path
from typing import Any

from app import DATA_DIR

log = logging.getLogger(__name__)

DEFAULT_FILE = DATA_DIR / "settings.json"
# El instalador deja aquí el idioma elegido al instalar (installer/web/setup.iss, [INI]); solo
# vale hasta que se elige otro en Configuración.
INSTALL_DEFAULTS: Path | None = (
    Path(sys.executable).parent / "defaults.ini" if getattr(sys, "frozen", False) else None
)

THEMES = ("light", "dark", "system")
LANGUAGES = ("es", "en")
# Las que la interfaz cambia con ``set_preference``: clave → valores admitidos. El tema no:
# va con ``AppService.set_theme``, que cambia también la barra de título.
CHOICES: dict[str, tuple[Any, ...]] = {
    "language": LANGUAGES,
    "viewer_zoom": ("auto", "width", "page", "actual"),  # «auto»: 100 % si cabe; si no, al ancho
    "viewer_mode": ("continuous", "single", "double"),
    "viewer_thumbnails": (True, False),
}
FACTORY: dict[str, Any] = {"viewer_zoom": "auto", "viewer_mode": "continuous", "viewer_thumbnails": True}


def valid(key: str, value: Any) -> bool:
    """``value`` es uno de los admitidos para ``key`` (y del mismo tipo: ``1`` no es ``True``)."""
    return key in CHOICES and any(type(value) is type(c) and value == c for c in CHOICES[key])


def _installer_language(path: Path | None) -> str | None:
    if path is None:
        return None
    ini = configparser.ConfigParser()
    try:
        ini.read(path, encoding="utf-8")
        value = ini.get("app", "language", fallback=None)
    except (OSError, configparser.Error, UnicodeDecodeError):
        log.warning("No se pudo leer el idioma del instalador en %s", path)
        return None
    return value if value in LANGUAGES else None


class Settings:
    def __init__(self, path: Path = DEFAULT_FILE, defaults_file: Path | None = INSTALL_DEFAULTS) -> None:
        self._path = path
        self._defaults_file = defaults_file
        self._data: dict[str, Any] = {}
        try:
            self._data = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            pass
        except (OSError, ValueError):
            log.warning("Preferencias ilegibles en %s; se usan las de fábrica", path)

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self.update({key: value})

    def update(self, values: dict[str, Any]) -> None:
        """Cambia varias a la vez, con una sola escritura."""
        self._data.update(values)
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text(json.dumps(self._data, indent=2), encoding="utf-8")
        except OSError:
            log.exception("No se pudieron guardar las preferencias en %s", self._path)

    @property
    def dark_theme(self) -> bool:
        """El tema que se ve (con «según el sistema», el último que dijo la ventana)."""
        return bool(self.get("dark_theme", False))

    @property
    def theme(self) -> str:
        value = self.get("theme")
        if value in THEMES:
            return value
        return "dark" if self.dark_theme else "light"  # de antes de poder seguir al sistema

    @property
    def language(self) -> str | None:
        """El elegido en Configuración; si no, el del instalador; si no, ``None`` (el del sistema)."""
        value = self.get("language")
        return value if value in LANGUAGES else _installer_language(self._defaults_file)

    def preferences(self) -> dict[str, Any]:
        prefs = {"theme": self.theme, "dark_theme": self.dark_theme, "language": self.language}
        for key, default in FACTORY.items():
            value = self.get(key)
            prefs[key] = value if valid(key, value) else default
        return prefs
