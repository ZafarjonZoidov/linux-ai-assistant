"""SQLite baza va suhbat store testlari."""

from __future__ import annotations

import sqlite3

import pytest

from storage.conversation_store import ConversationStore
from storage.database import SCHEMA_VERSION, Database


def test_schema_version_and_tables(tmp_path):
    db = Database(tmp_path / "test.db")
    version = db.connection.execute("PRAGMA user_version").fetchone()[0]
    assert version == SCHEMA_VERSION
    tables = {
        row[0]
        for row in db.connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
    }
    assert {"conversations", "messages"} <= tables
    db.close()


def test_reopen_keeps_data(tmp_path):
    path = tmp_path / "test.db"
    db = Database(path)
    store = ConversationStore(db)
    conversation_id = store.create("Test suhbat")
    store.add_message(conversation_id, "user", "salom")
    db.close()

    db2 = Database(path)
    store2 = ConversationStore(db2)
    messages = store2.get_messages(conversation_id)
    assert len(messages) == 1
    assert messages[0].content == "salom"
    db2.close()


def test_conversation_crud_and_counts(tmp_path):
    store = ConversationStore(Database(tmp_path / "test.db"))
    conversation_id = store.create("Birinchi")
    store.add_message(conversation_id, "user", "a")
    store.add_message(conversation_id, "assistant", "b")

    conversations = store.list_conversations()
    assert len(conversations) == 1
    assert conversations[0].message_count == 2
    assert store.message_count(conversation_id) == 2
    assert store.exists(conversation_id)

    assert store.delete(conversation_id) is True
    assert store.exists(conversation_id) is False
    assert store.get_messages(conversation_id) == []
    assert store.delete(conversation_id) is False


def test_delete_cascades_messages(tmp_path):
    db = Database(tmp_path / "test.db")
    store = ConversationStore(db)
    conversation_id = store.create("Cascade")
    store.add_message(conversation_id, "user", "x")
    store.delete(conversation_id)
    count = db.connection.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    assert count == 0
    db.close()


def test_invalid_role_rejected(tmp_path):
    store = ConversationStore(Database(tmp_path / "test.db"))
    conversation_id = store.create("Role")
    with pytest.raises(sqlite3.IntegrityError):
        store.add_message(conversation_id, "hacker", "x")


def test_newer_schema_is_refused(tmp_path):
    path = tmp_path / "test.db"
    db = Database(path)
    db.connection.execute("PRAGMA user_version = 99")
    db.connection.commit()
    db.close()
    with pytest.raises(RuntimeError):
        Database(path)
