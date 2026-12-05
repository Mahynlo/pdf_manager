"""Idioma de los mensajes de Python: los avisos, errores y registros que llegan a la interfaz.

Los mensajes se escriben en español, que es la clave: ``tr("Contraseña incorrecta")``. Con el
inglés activo, se busca su traducción en :mod:`pdf_core.i18n_en`; si no la hay, sale en español
(nunca un error). Con datos, la plantilla lleva ``{}``::

    tr("No se pudo leer {}: {}", name, ex)

``translate`` traduce un mensaje ya compuesto (el de un ``UserError`` que llega a la interfaz):
busca la frase entera y, si no, una plantilla que encaje, y traduce también lo que va en sus
huecos (el mensaje de otra excepción, por ejemplo). Así los mensajes no necesitan cambiar donde se
crean.

El idioma lo dice la interfaz al arrancar (``app.use_language``): el mismo que se ve en la ventana.
Ver docs/web/idiomas.md.
"""

from __future__ import annotations

import re
from functools import cache
from typing import Any

LANGUAGES = ("es", "en")
_language = "es"


def set_language(value: str) -> None:
    global _language
    _language = value if value in LANGUAGES else "es"


def language() -> str:
    return _language


def _english() -> dict[str, str]:
    from pdf_core.i18n_en import MESSAGES

    return MESSAGES


def tr(template: str, *args: Any) -> str:
    """``template`` en el idioma activo, con ``args`` en sus ``{}``."""
    if _language == "en":
        template = _english().get(template, template)
    return template.format(*args) if args else template


@cache
def _patterns() -> list[tuple[re.Pattern[str], str]]:
    """Las plantillas con huecos, como expresiones regulares (las más largas primero)."""
    found = []
    for spanish, english in _english().items():
        if "{}" not in spanish:
            continue
        pattern = "(.+?)".join(re.escape(part) for part in spanish.split("{}"))
        found.append((re.compile(pattern, re.S), english))
    found.sort(key=lambda item: len(item[0].pattern), reverse=True)
    return found


def translate(message: str) -> str:
    """Un mensaje ya compuesto, en el idioma activo (tal cual si no se conoce)."""
    if _language != "en" or not message:
        return message
    messages = _english()
    if message in messages:
        return messages[message]
    for pattern, english in _patterns():
        match = pattern.fullmatch(message)
        if match:
            return english.format(*(translate(group) for group in match.groups()))
    return message
