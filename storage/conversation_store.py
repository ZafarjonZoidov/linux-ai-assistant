"""Suhbatlar va xabarlarni SQLite da saqlash.

`ConversationStore` faqat ma'lumot bilan ishlaydi; maxfiy ma'lumot filtri
`core/memory.py` da qo'llanadi.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from storage.database import Database


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


@dataclass(slots=True)
class Conversation:
    id: str
    title: str
    updated_at: str
    message_count: int = 0


@dataclass(slots=True)
class StoredMessage:
    role: str
    content: str
    created_at: str


class ConversationStore:
    def __init__(self, database: Database) -> None:
        self.db = database

    # --- Suhbat ---------------------------------------------------------
    def create(self, title: str) -> str:
        conversation_id = uuid.uuid4().hex
        timestamp = _now()
        with self.db.connection:
            self.db.connection.execute(
                "INSERT INTO conversations (id, title, created_at, updated_at) "
                "VALUES (?, ?, ?, ?)",
                (conversation_id, title.strip() or "Yangi suhbat", timestamp, timestamp),
            )
        return conversation_id

    def rename(self, conversation_id: str, title: str) -> None:
        with self.db.connection:
            self.db.connection.execute(
                "UPDATE conversations SET title = ?, updated_at = ? WHERE id = ?",
                (title.strip() or "Yangi suhbat", _now(), conversation_id),
            )

    def touch(self, conversation_id: str) -> None:
        with self.db.connection:
            self.db.connection.execute(
                "UPDATE conversations SET updated_at = ? WHERE id = ?",
                (_now(), conversation_id),
            )

    def list_conversations(self, limit: int = 50) -> list[Conversation]:
        rows = self.db.connection.execute(
            """
            SELECT c.id, c.title, c.updated_at, COUNT(m.id) AS message_count
            FROM conversations c
            LEFT JOIN messages m ON m.conversation_id = c.id
            GROUP BY c.id
            ORDER BY c.updated_at DESC, c.rowid DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [
            Conversation(
                id=row["id"],
                title=row["title"],
                updated_at=row["updated_at"],
                message_count=row["message_count"],
            )
            for row in rows
        ]

    def delete(self, conversation_id: str) -> bool:
        with self.db.connection:
            cursor = self.db.connection.execute(
                "DELETE FROM conversations WHERE id = ?", (conversation_id,)
            )
        return cursor.rowcount > 0

    def exists(self, conversation_id: str) -> bool:
        row = self.db.connection.execute(
            "SELECT 1 FROM conversations WHERE id = ?", (conversation_id,)
        ).fetchone()
        return row is not None

    # --- Xabarlar -------------------------------------------------------
    def add_message(self, conversation_id: str, role: str, content: str) -> None:
        timestamp = _now()
        with self.db.connection:
            self.db.connection.execute(
                "INSERT INTO messages (conversation_id, role, content, created_at) "
                "VALUES (?, ?, ?, ?)",
                (conversation_id, role, content, timestamp),
            )
            self.db.connection.execute(
                "UPDATE conversations SET updated_at = ? WHERE id = ?",
                (timestamp, conversation_id),
            )

    def get_messages(self, conversation_id: str) -> list[StoredMessage]:
        rows = self.db.connection.execute(
            "SELECT role, content, created_at FROM messages "
            "WHERE conversation_id = ? ORDER BY id",
            (conversation_id,),
        ).fetchall()
        return [
            StoredMessage(role=row["role"], content=row["content"], created_at=row["created_at"])
            for row in rows
        ]

    def message_count(self, conversation_id: str) -> int:
        row = self.db.connection.execute(
            "SELECT COUNT(*) AS n FROM messages WHERE conversation_id = ?",
            (conversation_id,),
        ).fetchone()
        return int(row["n"])
