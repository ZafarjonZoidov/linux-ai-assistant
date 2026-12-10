"""SQLite ulanishi va sxema migratsiyasi.

PHASE 3: suhbatlar va xabarlar bazada saqlanadi. Sxema versiyasi
`PRAGMA user_version` da yuritiladi — kelajakda migratsiya qo'shish oson.

Bu fayl Qt import qilmaydi.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from core.config import DB_PATH

SCHEMA_VERSION = 1

_SCHEMA_V1 = """
CREATE TABLE IF NOT EXISTS conversations (
    id          TEXT PRIMARY KEY,
    title       TEXT NOT NULL,
    created_at  TEXT NOT NULL,
    updated_at  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS messages (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id TEXT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role            TEXT NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content         TEXT NOT NULL,
    created_at      TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_messages_conversation
    ON messages (conversation_id, id);
CREATE INDEX IF NOT EXISTS idx_conversations_updated
    ON conversations (updated_at DESC);
"""


class Database:
    """Bitta SQLite fayli bilan ishlaydi."""

    def __init__(self, path: Path | str | None = None) -> None:
        self.path = Path(path) if path is not None else DB_PATH
        if str(self.path) != ":memory:":
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(str(self.path))
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        self._migrate()

    def _migrate(self) -> None:
        version = self.connection.execute("PRAGMA user_version").fetchone()[0]
        if version == SCHEMA_VERSION:
            return
        if version > SCHEMA_VERSION:
            raise RuntimeError(
                "Baza yangiroq versiyada yaratilgan "
                f"(baza: {version}, ilova: {SCHEMA_VERSION}). "
                "Ilovani yangilang yoki bazani zaxiralab o'chiring."
            )
        with self.connection:
            if version < 1:
                self.connection.executescript(_SCHEMA_V1)
            self.connection.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

    def close(self) -> None:
        self.connection.close()
