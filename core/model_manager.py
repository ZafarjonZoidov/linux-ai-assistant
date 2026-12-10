"""Model ro'yxati va imkoniyatlari.

Faqat shu sessiyada HAQIQATAN sinab ko'rilgan imkoniyatlar `verified=True`.
Qolgan modellar uchun vision/tools `False` — taxmin qilinmaydi.
"""

from __future__ import annotations

import shutil
import subprocess
from collections.abc import Callable

from core.provider_interface import ModelCapabilities

# Sinalgan modellar (2026-12-10, opencode v2.5.0):
# - deepseek: matnli javob 0.4 s da qaytdi, exit 0.
# - nemotron ...-vl-free: --file bilan rasmni to'g'ri ta'rifladi ("Red").
VERIFIED_CAPABILITIES: dict[str, ModelCapabilities] = {
    "opencode/deepseek-v4.1-flash-free": ModelCapabilities(
        text=True,
        vision=False,
        tools=False,
        streaming=False,
        verified=True,
        note="Matn sinovdan o'tgan. Rasm/tools tekshirilmagan.",
    ),
    "opencode/nemotron-3.5-super-vl-free": ModelCapabilities(
        text=True,
        vision=True,
        tools=False,
        streaming=False,
        verified=True,
        note="Rasm sinovdan o'tgan (--file). Matn ham ishlaydi.",
    ),
}

DEFAULT_CAPABILITIES = ModelCapabilities(
    text=True,
    vision=False,
    tools=False,
    streaming=False,
    verified=False,
    note="Imkoniyatlari hali tekshirilmagan — faqat matn deb hisoblanadi.",
)

ModelListRunner = Callable[[float], list[str]]


def _run_opencode_models(timeout: float) -> list[str]:
    """`opencode models` buyrug'ini bajarib model ro'yxatini qaytaradi."""
    if shutil.which("opencode") is None:
        return []
    result = subprocess.run(
        ["opencode", "models"],
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    if result.returncode != 0:
        return []
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


class ModelManager:
    """Model ro'yxatini yig'adi va imkoniyatlarini beradi."""

    def __init__(self, runner: ModelListRunner | None = None, timeout: float = 20.0) -> None:
        self._runner = runner or _run_opencode_models
        self._timeout = timeout
        self._cache: list[str] | None = None

    def available_models(self, refresh: bool = False) -> list[str]:
        if self._cache is not None and not refresh:
            return list(self._cache)
        try:
            models = self._runner(self._timeout)
        except (OSError, subprocess.SubprocessError):
            models = []
        if not models:
            models = list(VERIFIED_CAPABILITIES)
        # Sinalgan modellar ro'yxatda albatta bo'lsin.
        for known in VERIFIED_CAPABILITIES:
            if known not in models:
                models.append(known)
        self._cache = models
        return list(models)

    def capabilities(self, model: str) -> ModelCapabilities:
        return VERIFIED_CAPABILITIES.get(model, DEFAULT_CAPABILITIES)

    def describe(self, model: str) -> str:
        caps = self.capabilities(model)
        parts = [
            f"Matn: {'✓' if caps.text else '✗'}",
            f"Rasm: {'✓' if caps.vision else '✗'}",
            f"Tools: {'✓' if caps.tools else '✗'}",
        ]
        status = "tekshirilgan" if caps.verified else "tekshirilmagan"
        return " · ".join(parts) + f"  ({status})"
