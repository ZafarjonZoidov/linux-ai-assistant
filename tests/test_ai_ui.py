"""AI javobining GUI bilan integratsiyasi (QThread, offscreen)."""

from __future__ import annotations

from core.config import SettingsStore
from desktop.main_window import MainWindow
from tests.fakes import FakeEngine, make_memory, wait_for


def make_window(tmp_path, engine: FakeEngine) -> MainWindow:
    return MainWindow(
        settings_store=SettingsStore(tmp_path / "s.json"),
        ai_engine=engine,
        memory=make_memory(tmp_path),
    )


def close_window(win: MainWindow) -> None:
    wait_for(lambda: win._worker is None)
    win.close()


def test_ai_reply_appears_in_chat(qapp, tmp_path):
    engine = FakeEngine(reply="Assalomu alaykum! PHASE 2 ishlayapti.")
    win = make_window(tmp_path, engine)
    before = win.chat._messages.count()

    win.chat.input.setText("Salom")
    win.chat.submit()

    assert wait_for(lambda: win._worker is None)
    assert win.chat._messages.count() == before + 2  # user + assistant
    assert engine.calls[-1][1] == win.settings.model
    assert len(engine.calls[-1][0]) == 1
    assert win._ai_connected is True
    close_window(win)


def test_second_message_includes_history(qapp, tmp_path):
    engine = FakeEngine(reply="javob")
    win = make_window(tmp_path, engine)

    win.chat.input.setText("birinchi")
    win.chat.submit()
    assert wait_for(lambda: win._worker is None)

    win.chat.input.setText("ikkinchi")
    win.chat.submit()
    assert wait_for(lambda: win._worker is None)

    messages = engine.calls[-1][0]
    assert [m.role for m in messages] == ["user", "assistant", "user"]
    assert messages[-1].content == "ikkinchi"
    close_window(win)


def test_error_is_shown_in_chat(qapp, tmp_path):
    engine = FakeEngine(error="AI model javob bermadi.")
    win = make_window(tmp_path, engine)

    win.chat.input.setText("xato bo'lsin")
    win.chat.submit()
    assert wait_for(lambda: win._worker is None)
    assert win._ai_connected is False
    close_window(win)


def test_unavailable_provider_does_not_start_worker(qapp, tmp_path):
    engine = FakeEngine(unavailable="opencode topilmadi")
    win = make_window(tmp_path, engine)

    before = win.chat._messages.count()
    win.chat.input.setText("salom")
    win.chat.submit()
    qapp.processEvents()

    assert win._worker is None
    # foydalanuvchi xabari + xato xabari
    assert win.chat._messages.count() == before + 2
    close_window(win)


def test_new_conversation_clears_history(qapp, tmp_path):
    engine = FakeEngine()
    win = make_window(tmp_path, engine)
    win.chat.input.setText("esda qolsin")
    win.chat.submit()
    assert wait_for(lambda: win._worker is None)
    assert len(win._history) == 2

    win.new_conversation()
    assert win._history == []
    close_window(win)
