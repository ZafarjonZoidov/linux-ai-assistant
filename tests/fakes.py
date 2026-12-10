"""Testlar uchun soxta (fake) AI engine — haqiqiy CLI chaqirilmaydi."""

from __future__ import annotations

import time

from core.memory import MemoryService
from core.model_manager import ModelManager
from core.provider_interface import ProviderError
from storage.conversation_store import ConversationStore
from storage.database import Database


def make_memory(tmp_path, enabled: bool = True) -> MemoryService:
    """Har test uchun alohida vaqtinchalik SQLite bazasi."""
    return MemoryService(
        ConversationStore(Database(tmp_path / "test.db")),
        enabled=enabled,
    )


class FakeEngine:
    def __init__(
        self,
        reply: str = "Sinov javobi",
        error: str | None = None,
        unavailable: str | None = None,
        delay: float = 0.0,
    ) -> None:
        self.reply = reply
        self.error = error
        self.unavailable = unavailable
        self.delay = delay
        self.model_manager = ModelManager(runner=lambda timeout: [])
        self.calls: list[tuple[list, str]] = []

    def availability_error(self) -> str | None:
        return self.unavailable

    def complete(self, messages, model: str, attachments=()) -> str:
        if self.delay:
            time.sleep(self.delay)
        self.calls.append((list(messages), model))
        self.last_attachments = list(attachments)
        if self.error:
            raise ProviderError(self.error)
        return self.reply

    def describe_model(self, model: str) -> str:
        return self.model_manager.describe(model)


def wait_for(predicate, timeout: float = 5.0) -> bool:
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance()
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        app.processEvents()
        if predicate():
            return True
        time.sleep(0.01)
    return False
