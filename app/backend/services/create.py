"""Servicio ``create`` («Crear PDF»): guardar el código del documento como archivo ``.json5``.

El código lo tiene la ventana (el editor); aquí se abren y se escriben los archivos que elige el
usuario en los diálogos (en el navegador, los de la ventana: ``app/browser/host.py``).

«Guardar» sin diálogo solo escribe en un archivo elegido antes en un diálogo de esta sesión
(``_chosen``): la ventana no puede escribir en una ruta cualquiera.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from app.backend.host import Host
from app.backend.rpc import UserError, exposed

SUFFIX = ".json5"
MAX_BYTES = 64 * 1024 * 1024  # un código con imágenes incrustadas pesa, pero no tanto


def code_name(name: str) -> str:
    """El nombre de archivo sugerido (del título o del archivo anterior): sin los caracteres que Windows
    no admite (las barras tampoco: «Ventas 1/2» no es una carpeta), con ``.json5``."""
    stem = str(name or "").strip()
    for suffix in (SUFFIX, ".json", ".pdf"):
        if stem.lower().endswith(suffix):
            stem = stem[: -len(suffix)]
            break
    stem = "".join("_" if c in '<>:"/\\|?*' or ord(c) < 32 else c for c in stem).strip(" .")
    return f"{stem or 'Documento'}{SUFFIX}"


class CreateService:
    def __init__(self, host: Host) -> None:
        self._host = host
        self._chosen: set[str] = set()  # archivos elegidos en el diálogo: «Guardar» puede volver a escribirlos
        self._folder: Path | None = None  # la carpeta del último guardado

    @exposed
    def open_code(self) -> dict[str, Any] | None:
        """«Abrir código…»: el archivo que elija el usuario, ``{path, name, text}``; ``None`` si se cancela."""
        path = self._host.pick_code()
        if not path:
            return None
        name = Path(path).name
        try:
            data = self._host.read_file(path)
        except OSError as ex:
            raise UserError(f"No se pudo leer {name}: {ex}", "open_failed") from ex
        if len(data) > MAX_BYTES:
            raise UserError(f"{name} es demasiado grande para abrirlo aquí.", "too_big")
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError as ex:
            raise UserError(f"{name} no es un archivo de texto (UTF-8).", "not_text") from ex
        self._remember(path)
        return {"path": path, "name": name, "text": text}

    @exposed
    def save_code(self, text: str, name: str, path: str | None = None) -> dict[str, Any] | None:
        """Guarda el código ``text``. Con ``path`` (un archivo ya elegido en esta sesión) lo escribe sin
        preguntar; si no, abre «Guardar como» con ``name`` (en la carpeta de ``path``, si la hay: el
        archivo de una sesión anterior). Devuelve ``{path, name}`` o ``None`` si se cancela."""
        if not isinstance(text, str) or len(text) > MAX_BYTES:
            raise UserError("El código no es válido.", "bad_code")
        if not path or path not in self._chosen:
            path = self._host.save_code(self._suggested(name, path))
            if not path:
                return None
        try:
            self._host.write_file(path, text.encode("utf-8"))
        except OSError as ex:
            raise UserError(f"No se pudo guardar {Path(path).name}: {ex}", "save_failed") from ex
        self._remember(path)
        return {"path": path, "name": Path(path).name}

    def _remember(self, path: str) -> None:
        self._chosen.add(path)
        self._folder = Path(path).parent

    def _suggested(self, name: str, previous: str | None) -> str:
        folder = Path(previous).parent if previous and Path(previous).parent.is_dir() else self._folder
        if folder is None:
            folder = Path.home() / "Documents"
            if not folder.is_dir():
                folder = Path.home()
        return str(folder / code_name(name))
