"""AI so'rovini GUI threaddan tashqarida bajaruvchi worker.

QThread ishlatiladi: tarmoq/subprocess javobi kelguncha interfeys muzlamaydi.
Natija faqat signal orqali UI ga qaytadi.
"""

from __future__ import annotations

import traceback

from pathlib import Path

from PySide6.QtCore import QThread, Signal

from core.ai_engine import AiEngine
from core.provider_interface import Message, ProviderError


class AiWorker(QThread):
    succeeded = Signal(str)
    failed = Signal(str)

    def __init__(
        self,
        engine: AiEngine,
        messages: list[Message],
        model: str,
        attachments: list[Path] | None = None,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self._engine = engine
        self._messages = messages
        self._model = model
        self._attachments = list(attachments or [])

    def run(self) -> None:
        try:
            answer = self._engine.complete(
                self._messages, self._model, attachments=self._attachments
            )
        except ProviderError as exc:
            self.failed.emit(exc.user_text())
        except Exception as exc:  # noqa: BLE001 — xato yashirilmaydi, terminalga to'liq iz
            traceback.print_exc()
            self.failed.emit(
                f"Kutilmagan xato: {type(exc).__name__}: {exc}\n"
                "To'liq iz terminalda chiqarildi."
            )
        else:
            self.succeeded.emit(answer)
