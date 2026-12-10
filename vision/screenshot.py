"""X11 ekran skrinshoti.

Asosiy usul — Qt (`QScreen.grabWindow(0)`), zaxira — `scrot`. Skrinshotlar
`data/screenshots/` ga vaqt belgisi bilan saqlanadi va hech qayerga avtomatik
yuborilmaydi.
"""

from __future__ import annotations

import shutil
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from core.config import SCREENSHOT_DIR

PixmapFactory = Callable[[], object]


class ScreenCaptureError(Exception):
    """Skrinshot olinmaganда ko'rsatiladigan tushunarli xato."""

    def __init__(self, message: str, detail: str = "") -> None:
        super().__init__(message)
        self.message = message
        self.detail = detail

    def user_text(self) -> str:
        return self.message + (f"\n{self.detail}" if self.detail else "")


@dataclass(slots=True)
class Screenshot:
    path: Path
    width: int
    height: int


def _default_grab():
    from PySide6.QtGui import QGuiApplication

    screen = QGuiApplication.primaryScreen()
    if screen is None:
        return None
    return screen.grabWindow(0)


def _capture_with_scrot(target: Path) -> bool:
    if shutil.which("scrot") is None:
        return False
    result = subprocess.run(
        ["scrot", "-o", str(target)],
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    return result.returncode == 0 and target.exists()


def capture_screen(
    target_dir: Path | None = None,
    grabber: PixmapFactory | None = None,
) -> Screenshot:
    """Joriy ekranni PNG faylga saqlaydi."""
    directory = Path(target_dir) if target_dir is not None else SCREENSHOT_DIR
    directory.mkdir(parents=True, exist_ok=True)
    filename = f"screen_{datetime.now():%Y%m%d_%H%M%S_%f}.png"
    target = directory / filename

    grabber = grabber or _default_grab
    pixmap = grabber()

    if pixmap is not None and not pixmap.isNull():
        if not pixmap.save(str(target), "PNG"):
            raise ScreenCaptureError(
                "Skrinshotni faylga saqlab bo'lmadi.",
                f"Yo'l: {target}",
            )
        return Screenshot(path=target, width=pixmap.width(), height=pixmap.height())

    # Zaxira usul: scrot (X11 uchun).
    if _capture_with_scrot(target):
        from PySide6.QtGui import QImage

        image = QImage(str(target))
        return Screenshot(path=target, width=image.width(), height=image.height())

    raise ScreenCaptureError(
        "Ekran skrinshotini olishning iloji bo'lmadi.",
        "Sabab: Qt ekranni o'qiy olmadi va `scrot` mavjud emas yoki xato berdi. "
        "X11 da DISPLAY o'rnatilganini tekshiring: echo $DISPLAY",
    )
