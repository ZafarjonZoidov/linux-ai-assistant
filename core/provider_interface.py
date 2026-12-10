"""AI provayderlari uchun yagona abstraksiya.

Ilova bitta provayderga bog'lanib qolmaydi. Har bir provayder shu interfeysni
bajaradi: matn so'rovi, model ro'yxati, imkoniyatlar, xatolarni boshqarish.

Muhim qoida: model imkoniyati (vision, tools, streaming) TEKSHIRILMAGUNCHA
`False` deb hisoblanadi. Taxmin qilinmaydi.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

Role = Literal["user", "assistant", "system"]


@dataclass(slots=True)
class Message:
    """Bitta suhbat xabari."""

    role: Role
    content: str


@dataclass(slots=True)
class ModelCapabilities:
    """Modelning tasdiqlangan imkoniyatlari."""

    text: bool = True
    vision: bool = False
    tools: bool = False
    streaming: bool = False
    verified: bool = False
    note: str = ""


class ProviderError(Exception):
    """Provayder bilan ishlashdagi foydalanuvchiga ko'rsatiladigan xato."""

    def __init__(self, message: str, detail: str = "") -> None:
        super().__init__(message)
        self.message = message
        self.detail = detail

    def user_text(self) -> str:
        return self.message + (f"\n{self.detail}" if self.detail else "")


class ProviderInterface(ABC):
    """Barcha AI provayderlari uchun shartnoma."""

    name: str = "abstract"
    streaming_supported: bool = False

    @abstractmethod
    def is_available(self) -> bool:
        """Provayder hozir ishlata olinadimi (CLI o'rnatilgan, server faol...)."""

    @abstractmethod
    def list_models(self) -> list[str]:
        """Mavjud model identifikatorlari ro'yxati."""

    @abstractmethod
    def capabilities(self, model: str) -> ModelCapabilities:
        """Model imkoniyatlari (tekshirilmaganlari False)."""

    @abstractmethod
    def complete(
        self,
        messages: list[Message],
        model: str,
        timeout: float = 120.0,
        attachments: Sequence[Path] = (),
    ) -> str:
        """Suhbat tarixidan javob oladi (ixtiyoriy fayl/rasm bilan).

        Xatoda `ProviderError` ko'taradi. Hech qachon bo'sh javob qaytarmaydi.
        """
