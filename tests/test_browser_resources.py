"""``installer/browser/prepare.py``: la lista de lo que el navegador guarda (docs/web/navegador.md)."""
import hashlib

from installer.browser import prepare


def _write(path, data: bytes):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def test_resources_list_every_heavy_file_with_its_size_and_checksum(tmp_path, monkeypatch):
    out, models, pdfium = tmp_path / "out", tmp_path / "models", tmp_path / "pdfium.wasm"
    monkeypatch.setattr(prepare, "OUT", out)
    monkeypatch.setattr(prepare, "MODELS", models)
    monkeypatch.setattr(prepare, "PDFIUM", pdfium)
    for name in (*prepare.CORE, "numpy.whl", "de-otra-version.whl"):
        _write(out / "pyodide" / name, name.encode())
    for name in prepare.ONNX_FILES:
        _write(out / "onnx" / name, name.encode())
    _write(out / "backend.zip", b"zip")
    _write(models / "leer.onnx", b"modelo")
    _write(models / "leer_dict.txt", b"abc")
    _write(out / "ocr_models" / "leer.onnx", b"modelo")
    _write(pdfium, b"motor")

    found = {r["path"]: r for r in prepare.resources(["numpy.whl"])}

    groups = {group: {p for p, r in found.items() if r["group"] == group} for group in ("base", "viewer", "ocr")}
    assert groups == {
        "base": {"pyodide/pyodide.asm.wasm", "pyodide/python_stdlib.zip", "pyodide/pyodide-lock.json",
                 "pyodide/numpy.whl", "backend.zip"},
        "viewer": {"pdfium.wasm"},
        "ocr": {"onnx/ort-wasm-simd-threaded.wasm", "ocr_models/leer.onnx"},
    }
    model = found["ocr_models/leer.onnx"]
    assert (model["size"], model["sha256"]) == (6, hashlib.sha256(b"modelo").hexdigest())
