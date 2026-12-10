"""Xotira xizmati: suhbatlarni saqlash, tiklash va maxfiy ma'lumotni filtrlash.

Qoidalar:
- `save_history` o'chirilgan bo'lsa hech narsa yozilmaydi (faqat xotirada ishlaydi).
- Parol, token, API kalit va shaxsiy kalit bloklari bazaga yozilmaydi.
"""

from __future__ import annotations

import re

from core.provider_interface import Message
from storage.conversation_store import Conversation, ConversationStore, StoredMessage

TITLE_LIMIT = 48
REDACTED = "[maxfiy ma'lumot olib tashlandi]"

_SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"(?i)\b(api[_-]?key|access[_-]?token|auth[_-]?token|secret|password|passwd|parol)"
        r"\b\s*[:=]\s*\S+"
    ),
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S),
)


def sanitize(text: str) -> str:
    """Maxfiy ma'lumot ko'rinishlarini almashtiradi."""
    cleaned = text
    for pattern in _SECRET_PATTERNS:
        cleaned = pattern.sub(REDACTED, cleaned)
    return cleaned


def make_title(text: str) -> str:
    collapsed = " ".join(text.split())
    if not collapsed:
        return "Yangi suhbat"
    return collapsed[:TITLE_LIMIT] + ("…" if len(collapsed) > TITLE_LIMIT else "")


class MemoryService:
    def __init__(self, store: ConversationStore, enabled: bool = True) -> None:
        self.store = store
        self.enabled = enabled

    def begin(self, first_message: str) -> str | None:
        """Yangi suhbat ochadi. Saqlash o'chirilgan bo'lsa `None`."""
        if not self.enabled:
            return None
        return self.store.create(make_title(first_message))

    def remember(self, conversation_id: str | None, role: str, content: str) -> None:
        if not self.enabled or not conversation_id or not content.strip():
            return
        if not self.store.exists(conversation_id):
            return
        self.store.add_message(conversation_id, role, sanitize(content))

    def load(self, conversation_id: str) -> list[Message]:
        messages: list[StoredMessage] = self.store.get_messages(conversation_id)
        return [
            Message(role=message.role, content=message.content)  # type: ignore[arg-type]
            for message in messages
            if message.role in ("user", "assistant", "system")
        ]

    def conversations(self, limit: int = 50) -> list[Conversation]:
        if not self.enabled:
            return []
        return self.store.list_conversations(limit)

    def delete(self, conversation_id: str) -> bool:
        return self.store.delete(conversation_id)
