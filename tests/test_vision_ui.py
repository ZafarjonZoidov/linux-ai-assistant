"""Screen Vision sahifasi va MainWindow integratsiyasi (offscreen)."""

from __future__ import annotations

import json

from core.config import SettingsStore
from desktop.main_window import MainWindow
from desktop.vision_page import ScreenVisionPage
from tests.fakes import FakeEngine, make_memory, wait_for
from vision.screenshot import Screenshot


def make_png(path):
    from PySide6.QtGui import QColor, QPixmap

    pixmap = QPixmap(200, 120)
    pixmap.fill(QColor("#1d4ed8"))
    assert pixmap.save(str(path), "PNG")
    return path


def build_window(tmp_path, engine=None, screenshot_allowed=True):
    settings_path = tmp_path / "settings.json"
    settings_path.write_text(
        json.dumps({"send_screenshot_to_ai": screenshot_allowed}), encoding="utf-8"
    )
    return MainWindow(
        settings_store=SettingsStore(settings_path),
        ai_engine=engine or FakeEngine(reply="**Ekranda** terminal oynasi ko'rinmoqda."),
        memory=make_memory(tmp_path),
    )


# --- Sahifa ------------------------------------------------------------
def test_page_buttons_follow_state(qapp, tmp_path):
    page = ScreenVisionPage()
    assert page.analyze_button.isEnabled() is False
    assert page.ocr_button.isEnabled() is False

    path = make_png(tmp_path / "shot.png")
    page.set_screenshot(path, 200, 120)
    assert page.analyze_button.isEnabled() is True
    assert page.preview.pixmap() is not None


def test_page_capture_signal(qapp):
    page = ScreenVisionPage()
    received = []
    page.capture_requested.connect(lambda: received.append(True))
    page.capture_button.click()
    assert received == [True]


def test_page_analyze_signal_carries_question(qapp, tmp_path):
    page = ScreenVisionPage()
    path = make_png(tmp_path / "shot.png")
    page.set_screenshot(path, 200, 120)
    page.question.setText("Bu qanday dastur?")

    captured = []
    page.analyze_requested.connect(lambda p, q: captured.append((p, q)))
    page.analyze_button.click()
    assert captured == [(str(path), "Bu qanday dastur?")]


# --- MainWindow --------------------------------------------------------
def test_capture_populates_preview(qapp, tmp_path, monkeypatch):
    import desktop.main_window as module

    path = make_png(tmp_path / "screen.png")
    monkeypatch.setattr(
        module, "capture_screen", lambda: Screenshot(path=path, width=200, height=120)
    )
    win = build_window(tmp_path)
    win.capture_screen()

    assert win.vision_page.analyze_button.isEnabled() is True
    assert path.name in win.vision_page.info_label.text()
    assert "saqlandi" in win.vision_page.info_label.text()
    win.close()


def test_capture_error_is_shown(qapp, tmp_path, monkeypatch):
    import desktop.main_window as module
    from vision.screenshot import ScreenCaptureError

    def failing():
        raise ScreenCaptureError("Ekran skrinshotini olishning iloji bo'lmadi.", "DISPLAY?")

    monkeypatch.setattr(module, "capture_screen", failing)
    win = build_window(tmp_path)
    win.capture_screen()
    assert not win.vision_page.result_scroll.isHidden()
    assert "skrinshot" in win.vision_page.result_label.text().lower()
    win.close()


def test_vision_request_requires_permission(qapp, tmp_path, monkeypatch):
    import desktop.main_window as module

    shown = []
    monkeypatch.setattr(
        module.QMessageBox, "information", staticmethod(lambda *a, **k: shown.append(a))
    )
    win = build_window(tmp_path, screenshot_allowed=False)
    path = make_png(tmp_path / "shot.png")

    win.analyze_screenshot(str(path), "nima bor?", confirm=False)
    assert shown  # foydalanuvchiga ruxsat haqida aytildi
    assert win._vision_worker is None
    win.close()


def test_vision_reply_uses_vision_model_and_attachment(qapp, tmp_path):
    engine = FakeEngine(reply="Ekranda brauzer ko'rinmoqda.")
    win = build_window(tmp_path, engine=engine)
    path = make_png(tmp_path / "shot.png")

    win.analyze_screenshot(str(path), "Ekranda nima bor?", confirm=False)
    assert wait_for(lambda: win._vision_worker is None)

    assert engine.calls[-1][1] == "opencode/nemotron-3.5-super-vl-free"
    assert engine.last_attachments == [path]
    assert "brauzer" in win.vision_page.result_label.text()
    win.close()


def test_vision_uses_current_model_when_it_supports_vision(qapp, tmp_path):
    engine = FakeEngine(reply="javob")
    win = build_window(tmp_path, engine=engine)
    win.settings.model = "opencode/nemotron-3.5-super-vl-free"
    path = make_png(tmp_path / "shot.png")

    win.analyze_screenshot(str(path), "savol", confirm=False)
    assert wait_for(lambda: win._vision_worker is None)
    assert engine.calls[-1][1] == "opencode/nemotron-3.5-super-vl-free"
    win.close()


def test_ocr_unavailable_shows_install_hint(qapp, tmp_path, monkeypatch):
    import desktop.main_window as module

    monkeypatch.setattr(module.ocr_module, "is_available", lambda: False)
    win = build_window(tmp_path)
    win.run_ocr(str(make_png(tmp_path / "shot.png")))
    assert "tesseract" in win.vision_page.result_label.text()
    assert win._ocr_worker is None
    win.close()


def test_chat_screen_button_opens_vision_page(qapp, tmp_path):
    win = build_window(tmp_path)
    win.chat.screen_button.click()
    assert win.pages.currentWidget() is win.vision_page
    win.close()
