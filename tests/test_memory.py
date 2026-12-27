"""Devolver memoria: el nivel de WebView2 al cerrar documentos (``app/host.py``), la reserva del OCR
con poca RAM (``pdf_core.ocr.paddle``) y pasar los documentos de un motor a otro (``native.ts``)."""

from __future__ import annotations

import json

import pytest
from pdfkit import page_texts, pdf_bytes, run_engine

from pdf_core.ocr import paddle


# ── WebView2 ─────────────────────────────────────────────────────────────────
@pytest.fixture
def host(monkeypatch):
    pytest.importorskip("webview")
    import app.host as module

    timers = []

    class Timer:
        def __init__(self, _seconds, action):
            timers.append(action)

        def start(self):
            pass

    monkeypatch.setattr(module.threading, "Timer", Timer)
    found = module.WebviewHost()
    found.levels, found.timers = [], timers
    monkeypatch.setattr(found, "_memory_target", lambda low: found.levels.append("low" if low else "normal"))
    return found


def test_releasing_memory_goes_low_and_comes_back(host):
    host.release_memory()
    assert host.levels == ["low"]
    host.timers.pop()()
    assert host.levels == ["low", "normal"]


def test_a_minimized_window_stays_low(host):
    host.release_memory()
    host._on_minimized(True)
    host.timers.pop()()  # acaba el plazo con la ventana minimizada
    assert host.levels == ["low", "low"]
    host.release_memory()
    assert not host.timers
    host._on_minimized(False)
    assert host.levels[-1] == "normal"


# ── OCR ──────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("free", "arena"), [(2 * 1024**3, False), (12 * 1024**3, True), (None, True)])
def test_ocr_only_reserves_memory_when_there_is_plenty(monkeypatch, tmp_path, free, arena):
    ort = pytest.importorskip("onnxruntime")
    used = []
    monkeypatch.setattr(ort, "InferenceSession", lambda _path, options, providers: used.append(options))
    monkeypatch.setattr(paddle, "_free_memory", lambda: free)
    paddle._session("modelo", tmp_path)
    assert used[0].enable_cpu_mem_arena is arena


# ── Motor del visor ──────────────────────────────────────────────────────────
def test_documents_move_to_another_engine_with_their_changes():
    source = pdf_bytes([[(60, 80, "Uno")], [(60, 80, "Dos")]])
    result = json.loads(run_engine("renew", source, {}))
    # El documento, con la página que se le quitó, y uno sin páginas (una biblioteca de sellos vacía).
    assert result["documents"] == ["test", "vacio"]
    assert result["pages"] == [1, 0]
    assert result["added"] == 1  # al vacío se le siguen pudiendo añadir páginas
    assert result["stashes"] == 0
