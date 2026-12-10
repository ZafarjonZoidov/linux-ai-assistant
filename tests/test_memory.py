"""MemoryService: saqlash, tiklash, maxfiy ma'lumot filtri."""

from __future__ import annotations

from core.memory import REDACTED, MemoryService, make_title, sanitize
from storage.conversation_store import ConversationStore
from storage.database import Database


def make_service(tmp_path, enabled: bool = True) -> MemoryService:
    return MemoryService(ConversationStore(Database(tmp_path / "memory.db")), enabled=enabled)


def test_sanitize_removes_secrets():
    assert "password" not in sanitize("password=hunter2").lower()
    assert REDACTED in sanitize("api_key: abc123")
    assert "sk-" not in sanitize("token sk-abcdefghijklmnop1234")
    key = "-----BEGIN RSA PRIVATE KEY-----\nMIIE...\n-----END RSA PRIVATE KEY-----"
    assert "MIIE" not in sanitize(key)


def test_sanitize_keeps_normal_text():
    text = "Kali Linux da xdotool o'rnatish kerak."
    assert sanitize(text) == text


def test_make_title_limits_length():
    assert make_title("   ") == "Yangi suhbat"
    title = make_title("a" * 100)
    assert len(title) <= 49 and title.endswith("…")


def test_save_and_load_roundtrip(tmp_path):
    memory = make_service(tmp_path)
    conversation_id = memory.begin("Birinchi savol")
    assert conversation_id
    memory.remember(conversation_id, "user", "Birinchi savol")
    memory.remember(conversation_id, "assistant", "Javob")

    messages = memory.load(conversation_id)
    assert [(m.role, m.content) for m in messages] == [
        ("user", "Birinchi savol"),
        ("assistant", "Javob"),
    ]
    assert memory.conversations()[0].message_count == 2


def test_disabled_memory_writes_nothing(tmp_path):
    memory = make_service(tmp_path, enabled=False)
    assert memory.begin("salom") is None
    memory.remember(None, "user", "salom")
    assert memory.conversations() == []


def test_unknown_conversation_is_ignored(tmp_path):
    memory = make_service(tmp_path)
    memory.remember("not-a-real-id", "user", "salom")
    assert memory.conversations() == []


def test_secrets_are_stored_redacted(tmp_path):
    memory = make_service(tmp_path)
    conversation_id = memory.begin("parol")
    memory.remember(conversation_id, "user", "password=supersecret")
    stored = memory.load(conversation_id)[0].content
    assert "supersecret" not in stored
    assert REDACTED in stored


def test_delete_removes_conversation(tmp_path):
    memory = make_service(tmp_path)
    conversation_id = memory.begin("o'chiriladi")
    memory.remember(conversation_id, "user", "x")
    assert memory.delete(conversation_id) is True
    assert memory.conversations() == []
