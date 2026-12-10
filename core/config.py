"""Ilova sozlamalari va fayl yo'llari.

PHASE 1: sozlamalar oddiy JSON faylda saqlanadi. Suhbat tarixi va boshqa
ma'lumotlar PHASE 3 da SQLite ga ko'chiriladi (storage/database.py).

MUHIM: bu faylda hech qanday API kalit, token yoki parol saqlanmaydi.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import Any

APP_NAME = "Linux AI Assistant"
APP_SLUG = "linux-ai-assistant"
APP_VERSION = "0.2.0"
PHASE = "PHASE 2 — AI integration"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
SETTINGS_PATH = DATA_DIR / "settings.json"
SCREENSHOT_DIR = DATA_DIR / "screenshots"
DB_PATH = DATA_DIR / "assistant.db"

LANGUAGES: dict[str, str] = {
    "uz": "O'zbekcha",
    "en": "English",
    "ru": "Русский",
}

# PHASE 2 da haqiqiy tekshiruvdan o'tadi. Hozircha faqat tanlov ro'yxati.
# Model ishlashi tasdiqlanmaguncha "AI NOT CONNECTED" holati ko'rsatiladi.
SUGGESTED_MODELS: tuple[str, ...] = (
    "opencode/deepseek-v4.1-flash-free",
    "opencode/nemotron-3.5-super-vl-free",
    "opencode/mimo-v2.6-flash-free",
    "opencode/big-pickle",
)


def ensure_directories() -> None:
    """Ma'lumot papkalarini yaratadi (mavjud bo'lsa tegilmaydi)."""
    for path in (DATA_DIR, SCREENSHOT_DIR):
        path.mkdir(parents=True, exist_ok=True)


@dataclass(slots=True)
class Settings:
    """Foydalanuvchi sozlamalari."""

    provider: str = "opencode"
    model: str = SUGGESTED_MODELS[0]
    language: str = "uz"
    theme: str = "dark"
    voice_enabled: bool = False
    save_history: bool = True
    require_confirmation: bool = True
    allow_shell_commands: bool = False
    send_screenshot_to_ai: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Settings":
        """Noma'lum yoki noto'g'ri maydonlarni xavfsiz tarzda tashlab yuboradi."""
        known = {f.name: f.type for f in fields(cls)}
        defaults = cls()
        values: dict[str, Any] = {}
        for name, value in data.items():
            if name not in known:
                continue
            default = getattr(defaults, name)
            if isinstance(default, bool):
                if isinstance(value, bool):
                    values[name] = value
            elif isinstance(default, str):
                if isinstance(value, str):
                    values[name] = value
        if values.get("language") not in LANGUAGES:
            values.pop("language", None)
        return cls(**values)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class SettingsStore:
    """Sozlamalarni JSON faylda o'qiydi va yozadi."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = Path(path) if path is not None else SETTINGS_PATH

    def load(self) -> Settings:
        if not self.path.exists():
            return Settings()
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            # Buzilgan fayl ilovani to'xtatmasligi kerak — standart sozlamalar.
            return Settings()
        if not isinstance(raw, dict):
            return Settings()
        return Settings.from_dict(raw)

    def save(self, settings: Settings) -> None:
        """Atomik yozish: vaqtinchalik fayl + replace."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".json.tmp")
        tmp.write_text(
            json.dumps(settings.to_dict(), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        os.replace(tmp, self.path)
