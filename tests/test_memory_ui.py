"""Xotiraning GUI bilan integratsiyasi: saqlash, tiklash, o'chirish."""

from __future__ import annotations

from core.config import SettingsStore
from desktop.main_window import MainWindow
from tests.fakes import FakeEngine, make_memory, wait_for


def build_window(tmp_path, engine: FakeEngine | None = None, enabled: bool = True) -> MainWindow:
    return MainWindow(
        settings_store=SettingsStore(tmp_path / "s.json"),
        ai_engine=engine or FakeEngine(reply="Javob saqlanadi"),
        memory=make_memory(tmp_path, enabled=enabled),
    )


def send(win: MainWindow, text: str) -> None:
    win.chat.input.setText(text)
    win.chat.submit()
    assert wait_for(lambda: win._worker is None)


def close(win: MainWindow) -> None:
    wait_for(lambda: win._worker is None)
    win.close()


def test_conversation_is_saved(qapp, tmp_path):
    win = build_window(tmp_path)
    send(win, "Salom, eslab qol")

    conversations = win.memory.conversations()
    assert len(conversations) == 1
    assert conversations[0].message_count == 2
    assert win._conversation_id == conversations[0].id
    assert win.sidebar._recent_layout.count() == 1
    close(win)


def test_conversation_survives_restart(qapp, tmp_path):
    win = build_window(tmp_path)
    send(win, "Bu saqlanib qolsin")
    conversation_id = win._conversation_id
    close(win)

    win2 = build_window(tmp_path)
    conversations = win2.memory.conversations()
    assert len(conversations) == 1
    assert conversations[0].id == conversation_id

    win2.show_page("memory")
    assert win2.memory_page.list.count() == 1

    win2.open_conversation(conversation_id)
    assert [m.role for m in win2._history] == ["user", "assistant"]
    assert win2._history[0].content == "Bu saqlanib qolsin"
    assert win2._history[-1].content == "Javob saqlanadi"
    close(win2)


def test_delete_conversation_clears_current_chat(qapp, tmp_path):
    win = build_window(tmp_path)
    send(win, "O'chiriladi")
    conversation_id = win._conversation_id

    win.delete_conversation(conversation_id, confirm=False)
    assert win.memory.conversations() == []
    assert win._conversation_id is None
    assert win._history == []
    assert win.chat._messages.count() == 1  # faqat welcome holati
    assert win.memory_page.list.count() == 0
    close(win)


def test_disabled_history_saves_nothing(qapp, tmp_path):
    win = build_window(tmp_path, enabled=False)
    send(win, "Saqlanmasin")
    assert win.memory.conversations() == []
    assert win._conversation_id is None
    assert win._history  # joriy sessiyada kontekst saqlanadi
    close(win)


def test_new_conversation_starts_new_record(qapp, tmp_path):
    win = build_window(tmp_path)
    send(win, "Birinchi suhbat")
    first_id = win._conversation_id

    win.new_conversation()
    send(win, "Ikkinchi suhbat")
    second_id = win._conversation_id

    assert first_id != second_id
    assert len(win.memory.conversations()) == 2
    close(win)
