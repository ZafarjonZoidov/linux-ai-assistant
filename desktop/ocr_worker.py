"""OCR ni GUI threaddan tashqarida bajaruvchi worker."""

from __future__ import annotations

import traceback
from pathlib import Path

from PySide6.QtCore import QThread, Signal

from vision.ocr import OcrError, extract_text


class OcrWorker(QThread):
    succeeded = Signal(str)
    failed = Signal(str)

    def __init__(self, image_path: Path, parent=None) -> None:
        super().__init__(parent)
        self._image_path = Path(image_path)

    def run(self) -> None:
        try:
            text = extract_text(self._image_path)
        except OcrError as exc:
            self.failed.emit(exc.user_text())
        except Exception as exc:  # noqa: BLE001 — xato yashirilmaydi
            traceback.print_exc()
            self.failed.emit(f"Kutilmagan OCR xatosi: {type(exc).__name__}: {exc}")
        else:
            self.succeeded.emit(text)
