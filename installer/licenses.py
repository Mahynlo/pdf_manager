"""Genera ``THIRD_PARTY_NOTICES.txt``: los textos de las licencias de lo que va dentro de la app.

MIT, BSD, Apache… piden que su aviso acompañe a la app al distribuirla. El archivo se guarda en el
repositorio porque la versión de navegador se compila en Netlify, sin los paquetes de Python
instalados. Lo copian ``app/ui/legal.ts`` (junto a la interfaz) e ``installer/web/build.ps1``.

    uv run python installer/licenses.py          # generarlo (tras añadir o actualizar una dependencia)
    uv run python installer/licenses.py --check  # comprobar que está al día (build.ps1, pruebas)

Hacen falta los paquetes instalados (``uv sync`` y ``pnpm install`` en ``app/ui``). Lo que no es un
paquete, o no trae su texto, está en ``installer/license_texts`` (copiado de su repositorio oficial).
"""

from __future__ import annotations

import json
import re
import sys
from importlib.metadata import Distribution, distribution
from pathlib import Path
from typing import NamedTuple

from packaging.requirements import Requirement

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "app" / "ui"
TEXTS = Path(__file__).resolve().parent / "license_texts"
# Sin «LICENSE» en el nombre: GitHub lo tomaría por otra licencia del proyecto.
TARGET = ROOT / "THIRD_PARTY_NOTICES.txt"

# Solo para compilar o comprobar tipos: no van dentro de la app.
BUILD_ONLY = re.compile(r"^(vite|typescript|svelte-check|undici-types|@sveltejs/vite-plugin-svelte|@types/.*)$")
LICENSE_FILE = re.compile(r"(licen[cs]e|copying|notice)", re.IGNORECASE)

# Paquetes que no traen el texto: el del mismo proyecto en otro paquete o en license_texts.
SAME_PROJECT = {
    "flatbuffers (Python)": UI / "node_modules/.pnpm/node_modules/flatbuffers/LICENSE",
    "proxy-tools (Python)": TEXTS / "proxy-tools.txt",
    "pyodide (npm)": TEXTS / "pyodide.txt",
}
ONNXRUNTIME_NPM = ("onnxruntime-web", "onnxruntime-common")
# Declaran su licencia, pero su autor no publica el texto: se pone el estándar con su nombre.
STANDARD = {
    "brotli": "Devon Govett",
    "dfa": "Devon Govett",
    "guid-typescript": "nicolas (https://github.com/NicolasDeveloper/guid-typescript)",
    "is-reference": "Rich Harris",
    "locate-character": "Rich Harris",
}
# Lo que no es un paquete de uv.lock ni de pnpm-lock.yaml.
OTHER = (
    ("Microsoft Edge WebView2 SDK (con pywebview)", "BSD-3-Clause", "webview2.txt"),
    ("PaddleOCR (modelos de OCR)", "Apache-2.0", "paddleocr.txt"),
    ("Roboto (fuente de Crear PDF)", "OFL-1.1", "roboto.txt"),
    ("Emscripten (con Pyodide, PDFium y ONNX Runtime en el navegador)", "MIT / NCSA", "emscripten.txt"),
    ("PyInstaller (arranque del ejecutable)", "GPL-2.0-or-later con excepción", "pyinstaller.txt"),
    ("setuptools (lo añade PyInstaller)", "MIT", "setuptools.txt"),
)
# No son dependencias de la app, pero PyInstaller los mete en el ejecutable porque otros los importan.
BUNDLED_BY_PYINSTALLER = ("pygments", "pytest")

NOTICE = "(El paquete declara esta licencia, pero no incluye su texto; este es el estándar.)\n\n"
MIT = """\
Copyright (c) {author}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
ISC = """\
Copyright (c) {author}

Permission to use, copy, modify, and/or distribute this software for any
purpose with or without fee is hereby granted, provided that the above
copyright notice and this permission notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH
REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND
FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL, DIRECT,
INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM
LOSS OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR
OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR
PERFORMANCE OF THIS SOFTWARE.
"""
STANDARD_TEXTS = {"MIT": MIT, "ISC": ISC}

INTRO = """\
LICENCIAS DE TERCEROS / THIRD-PARTY LICENSES

Extraer PDFs incluye estos proyectos. Cada uno conserva su propia licencia, que está más abajo.
La licencia de Extraer PDFs está en LICENSE.

Extraer PDFs includes these projects. Each one keeps its own license, reproduced below.
The license of Extraer PDFs itself is in LICENSE.

Generado con installer/licenses.py: no editar a mano.
"""
ENTRY = "* "
RULE = "=" * 80


class Component(NamedTuple):
    title: str  # nombre, versión y de dónde sale
    license: str
    texts: list[Path]
    standard: str = ""  # texto estándar, si no hay archivo

    @property
    def entry(self) -> str:
        return f"{self.title}: {self.license}"


def _license_from(texts: list[Path]) -> str:
    """Para los paquetes que traen el archivo pero no declaran cuál es."""
    is_mit = any("Permission is hereby granted, free of charge" in t.read_text(encoding="utf-8") for t in texts)
    return "MIT" if is_mit else "ver el texto"


def _python_license(dist: Distribution, texts: list[Path]) -> str:
    meta = dist.metadata
    declared = meta.get("License-Expression") or ""
    if not declared:
        classifiers = [c.split("::")[-1].strip() for c in meta.get_all("Classifier") or [] if c.startswith("License")]
        declared = " / ".join(classifiers) or (meta.get("License") or "").split("\n")[0].strip()
    return declared or _license_from(texts)


def python_components() -> list[Component]:
    """Las dependencias de ``pyproject.toml`` y las suyas que se instalan en este sistema."""
    project = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    block = re.search(r"^dependencies = \[\n(.*?)^\]", project, re.DOTALL | re.MULTILINE)
    assert block, "no se encontró «dependencies» en pyproject.toml"
    pending = [Requirement(name) for name in re.findall(r'^\s*"([^"]+)"', block.group(1), re.MULTILINE)]
    pending += [Requirement(name) for name in BUNDLED_BY_PYINSTALLER]
    done: set[tuple[str, str]] = set()
    found: dict[str, Component] = {}
    while pending:
        requirement = pending.pop()
        name = re.sub(r"[-_.]+", "-", requirement.name).lower()
        dist = distribution(name)
        for extra in ("", *requirement.extras):
            if (name, extra) in done:
                continue
            done.add((name, extra))
            for raw in dist.requires or []:
                child = Requirement(raw)
                if child.marker is None or child.marker.evaluate({"extra": extra}):
                    pending.append(child)
        if name in found:
            continue
        files = [f for f in dist.files or [] if f.suffix not in (".py", ".pyc") and LICENSE_FILE.search(str(f))]
        texts = sorted({Path(str(f.locate())) for f in files})
        own = SAME_PROJECT.get(f"{name} (Python)")
        found[name] = Component(f"{name} {dist.version} (Python)", _python_license(dist, texts), texts or ([own] if own else []))
    return list(found.values())


def npm_components() -> list[Component]:
    """Los paquetes de ``app/ui/package.json`` que van en la interfaz, y los que usan."""
    root = json.loads((UI / "package.json").read_text(encoding="utf-8"))
    pending = [UI / "node_modules" / name for name in root["devDependencies"] if not BUILD_ONLY.match(name)]
    found: dict[str, Component] = {}
    while pending:
        folder = pending.pop().resolve()
        package = json.loads((folder / "package.json").read_text(encoding="utf-8"))
        name = package["name"]
        title = f"{name} {package['version']} (npm)"
        if title in found:
            continue
        modules = next(p for p in folder.parents if p.name == "node_modules")  # pnpm: con sus dependencias al lado
        pending += [modules / child for child in package.get("dependencies", {}) if not BUILD_ONLY.match(child)]
        texts = sorted(f for f in folder.iterdir() if f.is_file() and LICENSE_FILE.search(f.name))
        declared, standard = package.get("license"), ""
        declared = declared or _license_from(texts)
        if not texts and name in ONNXRUNTIME_NPM:
            texts = [Path(str(distribution("onnxruntime").locate_file("onnxruntime/LICENSE")))]
        elif not texts and f"{name} (npm)" in SAME_PROJECT:
            texts = [SAME_PROJECT[f"{name} (npm)"]]
        elif not texts and name in STANDARD:
            standard = NOTICE + STANDARD_TEXTS[declared].format(author=STANDARD[name])
        found[title] = Component(title, declared, texts, standard)
    return list(found.values())


def other_components() -> list[Component]:
    python = Component("Python (intérprete y biblioteca estándar)", "PSF-2.0", [Path(sys.base_prefix) / "LICENSE.txt"])
    return [python, *(Component(title, name, [TEXTS / file]) for title, name, file in OTHER)]


def components() -> list[Component]:
    found = sorted([*python_components(), *npm_components()], key=lambda c: c.title.lower())
    return [*other_components(), *found]


def without_text(found: list[Component]) -> list[str]:
    return [c.entry for c in found if not c.standard and not (c.texts and all(t.is_file() for t in c.texts))]


def render(found: list[Component]) -> str:
    """La lista y, después, cada texto una sola vez con los componentes que lo usan."""
    users: dict[str, list[str]] = {}
    for component in found:
        texts = [t.read_text(encoding="utf-8-sig", errors="replace") for t in component.texts] or [component.standard]
        for text in texts:
            clean = "\n".join(line.rstrip() for line in text.replace("\f", "\n").splitlines()).strip("\n")
            names = users.setdefault(clean, [])
            if component.title not in names:
                names.append(component.title)
    parts = [INTRO, *(ENTRY + c.entry for c in found)]
    for text, names in users.items():
        parts += ["", RULE, *names, RULE, "", text]
    return "\n".join(parts) + "\n"


def outdated(found: list[Component], written: str) -> list[str]:
    """Qué le falta o le sobra al archivo guardado (por componente y versión)."""
    listing = written.split(RULE)[0].splitlines()
    have = {line.removeprefix(ENTRY) for line in listing if line.startswith(ENTRY)}
    want = {c.entry for c in found}
    return [f"falta {e}" for e in sorted(want - have)] + [f"sobra {e}" for e in sorted(have - want)]


def main(argv: list[str]) -> int:
    found = components()
    if "--check" in argv:
        problems = outdated(found, TARGET.read_text(encoding="utf-8") if TARGET.is_file() else "")
        if problems:
            print(f"{TARGET.name} no está al día: ejecuta «uv run python installer/licenses.py»", *problems,
                  sep="\n  ", file=sys.stderr)
            return 1
        print(f"{TARGET.name} al día ({len(found)} componentes)")
        return 0
    missing = without_text(found)
    if missing:
        print("Sin el texto de su licencia (añadirlo en installer/license_texts):", *missing, sep="\n  ", file=sys.stderr)
        return 1
    TARGET.write_text(render(found), encoding="utf-8", newline="\n")
    print(f"{TARGET.name}: {len(found)} componentes, {TARGET.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
