"""La app de escritorio aislada para las pruebas e2e.

    uv run python tests/e2e/lanzar_aislado.py [--dev]

Puerto 42011, otra instancia única, y datos y almacenes (recientes, leyendas, perfiles, ajustes,
sellos) en una carpeta temporal; CDP en el 9333 para que Playwright se conecte. Nunca toca la app
abierta de la persona (puerto 42001) ni sus datos.
"""
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
os.chdir(ROOT)
DATA = Path(tempfile.mkdtemp(prefix="pdfm_e2e_"))
print("DATA", DATA, flush=True)

import app  # noqa: E402

app.DATA_DIR = DATA / ".pdf_manager"
app.LOG_FILE = app.DATA_DIR / "app.log"

from pdf_core import censorship_profiles, legends, recent_files  # noqa: E402

recent_files._STORE = DATA / "recent.json"
legends._LEGENDS_FILE = DATA / "legends.json"
censorship_profiles._PROFILES_FILE = DATA / "profiles.json"

import webview  # noqa: E402

from app import single_instance  # noqa: E402

single_instance.SingleInstance.__init__.__defaults__ = ("extraer_pdfs_e2e",)
webview.settings["DEFAULT_HTTP_PORT"] = 42011
os.environ["WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"] = "--remote-debugging-port=9333"

from app.backend import settings  # noqa: E402
from app.backend.services import stamps  # noqa: E402

# Si algo cambió y un almacén ya no apunta a la carpeta temporal, no arrancar.
assert str(settings.DEFAULT_FILE).startswith(str(DATA)), settings.DEFAULT_FILE
assert str(stamps.STORE).startswith(str(DATA)), stamps.STORE

from app.main import main  # noqa: E402

sys.exit(main(sys.argv[1:]))
