"""Skrinshot, OCR va rasm biriktirish testlari."""

from __future__ import annotations

import subprocess

import pytest

from core.model_manager import ModelManager
from core.opencode_provider import CommandResult, OpenCodeProvider
from core.provider_interface import Message
from vision import ocr
from vision.screenshot import ScreenCaptureError, capture_screen


def make_pixmap(width=160, height=90):
    from PySide6.QtGui import QColor, QPixmap

    pixmap = QPixmap(width, height)
    pixmap.fill(QColor("#e11d48"))
    return pixmap


def test_capture_saves_png(qapp, tmp_path):
    screenshot = capture_screen(target_dir=tmp_path, grabber=make_pixmap)
    assert screenshot.path.exists()
    assert screenshot.path.suffix == ".png"
    assert (screenshot.width, screenshot.height) == (160, 90)


def test_capture_failure_has_clear_message(qapp, tmp_path, monkeypatch):
    import vision.screenshot as module

    monkeypatch.setattr(module, "_capture_with_scrot", lambda target: False)
    with pytest.raises(ScreenCaptureError) as excinfo:
        capture_screen(target_dir=tmp_path, grabber=lambda: None)
    assert "skrinshot" in excinfo.value.message.lower()
    assert "DISPLAY" in excinfo.value.user_text()


# --- OCR ---------------------------------------------------------------
class FakeCompleted:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


def test_ocr_missing_binary(monkeypatch):
    monkeypatch.setattr(ocr.shutil, "which", lambda name: None)
    assert ocr.is_available() is False
    with pytest.raises(ocr.OcrError) as excinfo:
        ocr.extract_text("x.png")
    assert "apt install tesseract-ocr" in excinfo.value.user_text()


def test_ocr_extracts_text_with_available_languages(tmp_path, monkeypatch):
    image = tmp_path / "shot.png"
    image.write_bytes(b"fake")
    monkeypatch.setattr(ocr.shutil, "which", lambda name: "/usr/bin/tesseract")

    calls = []

    def runner(args, timeout):
        calls.append(list(args))
        if "--list-langs" in args:
            return FakeCompleted(stdout="List of available languages:\neng\nuzb\nrus\n")
        return FakeCompleted(stdout="  Ekrandagi matn  \n")

    text = ocr.extract_text(image, runner=runner)
    assert text == "Ekrandagi matn"
    assert calls[-1][-1] == "uzb+rus+eng"
    assert calls[-1][1] == str(image)


def test_ocr_without_language_packs(tmp_path, monkeypatch):
    image = tmp_path / "shot.png"
    image.write_bytes(b"fake")
    monkeypatch.setattr(ocr.shutil, "which", lambda name: "/usr/bin/tesseract")

    def runner(args, timeout):
        return FakeCompleted(stdout="List of available languages:\n")

    with pytest.raises(ocr.OcrError) as excinfo:
        ocr.extract_text(image, runner=runner)
    assert "til paketlari" in excinfo.value.message


def test_ocr_reports_tesseract_failure(tmp_path, monkeypatch):
    image = tmp_path / "shot.png"
    image.write_bytes(b"fake")
    monkeypatch.setattr(ocr.shutil, "which", lambda name: "/usr/bin/tesseract")

    def runner(args, timeout):
        if "--list-langs" in args:
            return FakeCompleted(stdout="eng\n")
        return FakeCompleted(returncode=1, stderr="cannot read image")

    with pytest.raises(ocr.OcrError) as excinfo:
        ocr.extract_text(image, runner=runner)
    assert "cannot read image" in excinfo.value.user_text()


# --- Provayder attachments --------------------------------------------
def test_attachment_added_to_command(tmp_path):
    calls = {}

    def runner(args, cwd, timeout):
        calls["args"] = list(args)
        return CommandResult(0, '{"type":"text","part":{"text":"ok"}}', "")

    provider = OpenCodeProvider(
        runner=runner, model_manager=ModelManager(runner=lambda t: [])
    )
    image = tmp_path / "screen.png"
    image.write_bytes(b"x")
    answer = provider.complete(
        [Message("user", "nima ko'rinmoqda?")],
        "opencode/nemotron-3.5-super-vl-free",
        attachments=[image],
    )
    assert answer == "ok"
    assert "--file" in calls["args"]
    assert str(image) in calls["args"]
    assert calls["args"].index("--file") + 1 == calls["args"].index(str(image))
