"""AI orkestratsiyasi: suhbat tarixini tayyorlaydi va provayderga uzatadi.

UI bu qatlamni bilmaydi; `AiEngine` ni test qilish uchun istalgan provayder
(mock) berilishi mumkin.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from core.model_manager import ModelManager
from core.opencode_provider import OpenCodeProvider
from core.provider_interface import Message, ProviderError, ProviderInterface


class AiEngine:
    def __init__(
        self,
        provider: ProviderInterface | None = None,
        model_manager: ModelManager | None = None,
        history_limit: int = 20,
        timeout: float = 120.0,
    ) -> None:
        self.model_manager = model_manager or ModelManager()
        self.provider = provider or OpenCodeProvider(model_manager=self.model_manager)
        self.history_limit = history_limit
        self.timeout = timeout

    def availability_error(self) -> str | None:
        """Provayder ishlamasa, tushunarli xabar qaytaradi."""
        if not self.provider.is_available():
            return (
                "AI provayderi topilmadi (`opencode` CLI yo'q).\n"
                "Tekshirish buyrug'i: which opencode"
            )
        return None

    def prepare_messages(self, messages: list[Message]) -> list[Message]:
        """Faqat oxirgi N xabarni qoldiradi (kontekst hajmini cheklash)."""
        cleaned = [m for m in messages if m.content.strip()]
        if not cleaned:
            raise ProviderError("Yuboriladigan xabar bo'sh.")
        return cleaned[-self.history_limit :]

    def complete(
        self,
        messages: list[Message],
        model: str,
        attachments: Sequence[Path] = (),
    ) -> str:
        if not model.strip():
            raise ProviderError(
                "Model tanlanmagan.",
                "Settings bo'limida modelni tanlang yoki nomini yozing.",
            )
        prepared = self.prepare_messages(messages)
        return self.provider.complete(
            prepared, model, timeout=self.timeout, attachments=attachments
        )

    def describe_model(self, model: str) -> str:
        return self.model_manager.describe(model)
