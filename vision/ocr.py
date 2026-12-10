"""OCR — skrinshotdagi matnni ajratib olish (tesseract orqali).

`tesseract` tizimda o'rnatilmagan bo'lsa kod ishlamaydi, lekin ilova
buzilmaydi: foydalanuvchiga aniq o'rnatish buyrug'i ko'rsatiladi.

Kali/Debian:
    sudo apt update
    sudo apt install tesseract-ocr tesseract-ocr-uzb tesseract-ocr-rus
"""

from __future__ import annotations

import shutil
import subprocess
from collections.abc import Callable, Sequence
from pathlib import Path

INSTALL_HINT = (
    "OCR uchun `tesseract` o'rnatilmagan.\n"
    "Terminalda bajaring:\n"
    "  sudo apt update\n"
    "  sudo apt install tesseract-ocr tesseract-ocr-uzb tesseract-ocr-rus\n"
    "So'ng ilovani qayta ishga tushiring."
)


class OcrError(Exception):
    def __init__(self, message: str, detail: str = "") -> None:
        super().__init__(message)
        self.message = message
        self.detail = detail

    def user_text(self) -> str:
        return self.message + (f"\n{self.detail}" if self.detail else "")


OcrRunner = Callable[[Sequence[str], float], subprocess.CompletedProcess]


def _default_runner(args: Sequence[str], timeout: float) -> subprocess.CompletedProcess:
    return subprocess.run(
        list(args),
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def is_available() -> bool:
    return shutil.which("tesseract") is not None


def available_languages(runner: OcrRunner | None = None) -> set[str]:
    if not is_available():
        return set()
    runner = runner or _default_runner
    try:
        result = runner(["tesseract", "--list-langs"], 15)
    except (OSError, subprocess.SubprocessError):
        return set()
    if result.returncode != 0:
        return set()
    langs = set()
    for line in result.stdout.splitlines():
        line = line.strip()
        if line and " " not in line and not line.startswith("List"):
            langs.add(line)
    return langs


def extract_text(
    image_path: Path | str,
    runner: OcrRunner | None = None,
    timeout: float = 60.0,
) -> str:
    """Rasmdagi matnni qaytaradi (bo'sh bo'lsa bo'sh satr)."""
    if not is_available():
        raise OcrError("OCR mavjud emas.", INSTALL_HINT)

    path = Path(image_path)
    if not path.exists():
        raise OcrError("Skrinshot fayli topilmadi.", f"Yo'l: {path}")

    runner = runner or _default_runner
    languages = available_languages(runner)
    preferred = [lang for lang in ("uzb", "rus", "eng") if lang in languages]
    if not preferred:
        raise OcrError(
            "Tesseract til paketlari topilmadi.",
            "O'rnatish: sudo apt install tesseract-ocr-eng tesseract-ocr-uzb",
        )
    lang_arg = "+".join(preferred)

    try:
        result = runner(["tesseract", str(path), "stdout", "-l", lang_arg], timeout)
    except subprocess.TimeoutExpired as exc:
        raise OcrError(
            f"OCR {int(timeout)} soniyada tugamadi.", "Rasm juda katta bo'lishi mumkin."
        ) from exc
    except OSError as exc:
        raise OcrError("Tesseract ishga tushmadi.", str(exc)) from exc

    if result.returncode != 0:
        raise OcrError(
            "OCR xato bilan tugadi.",
            (result.stderr or "").strip()[:500] or f"Kod: {result.returncode}",
        )
    return result.stdout.strip()
