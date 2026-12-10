"""Interfeys smoke testlari (offscreen) — navigatsiya, chat, sozlamalar."""

from __future__ import annotations

from core.config import SettingsStore
from desktop.chat_widget import ChatWidget


def test_all_pages_exist(window):
    for page_id in ("chat", "vision", "control", "agents", "memory", "automation", "settings"):
        window.show_page(page_id)
        assert window.pages.currentWidget() is window._page_widgets[page_id]


def test_navigation_updates_sidebar(window):
    window.show_page("settings")
    assert window.sidebar._buttons["settings"].isChecked()
    assert not window.sidebar._buttons["chat"].isChecked()


def test_sending_message_adds_two_bubbles(window):
    before = window.chat._messages.count()
    window.chat.input.setText("Salom")
    window.chat.submit()
    assert window.chat.input.text() == ""
    from tests.fakes import wait_for

    assert wait_for(lambda: window._worker is None)
    assert window.chat._messages.count() == before + 2


def test_empty_message_is_ignored(window):
    before = window.chat._messages.count()
    window.chat.input.setText("   ")
    window.chat.submit()
    assert window.chat._messages.count() == before


def test_new_conversation_clears_chat(window):
    window.chat.add_user_message("eski xabar")
    window.new_conversation()
    assert window.chat._messages.count() == 1  # faqat empty_state qoladi
    assert not window.chat.empty_state.isHidden()
    assert window.chat.input.text() == ""


def test_settings_save_persists_to_disk(qapp, tmp_path):
    path = tmp_path / "settings.json"
    from desktop.main_window import MainWindow
    from tests.fakes import FakeEngine, make_memory

    win = MainWindow(
        settings_store=SettingsStore(path),
        ai_engine=FakeEngine(),
        memory=make_memory(tmp_path),
    )
    win.show_page("settings")
    win.settings_page.model_combo.setCurrentText("test/model-free")
    win.settings_page.save()

    assert path.exists()
    assert SettingsStore(path).load().model == "test/model-free"
    assert win.settings.model == "test/model-free"
    win.close()


def test_header_model_change_persists(qapp, tmp_path):
    path = tmp_path / "settings.json"
    from desktop.main_window import MainWindow
    from tests.fakes import FakeEngine, make_memory

    win = MainWindow(
        settings_store=SettingsStore(path),
        ai_engine=FakeEngine(),
        memory=make_memory(tmp_path),
    )
    win.header_model_combo.setCurrentText("opencode/big-pickle")
    win._on_header_model_changed()
    assert SettingsStore(path).load().model == "opencode/big-pickle"
    win.close()


def test_voice_button_answers_and_screen_opens_vision(window):
    before = window.chat._messages.count()
    window.chat.voice_button.click()
    assert window.chat._messages.count() == before + 1

    window.chat.screen_button.click()
    assert window.pages.currentWidget() is window._page_widgets["vision"]


def test_chat_widget_clear_keeps_welcome(qapp):
    widget = ChatWidget()
    widget.add_assistant_message("test")
    widget.clear()
    assert widget._messages.count() == 1
