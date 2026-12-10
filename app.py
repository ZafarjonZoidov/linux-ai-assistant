"""Linux AI Assistant — kirish nuqtasi.

Ishga tushirish:
    .venv/bin/python app.py
"""

from __future__ import annotations

import sys
import traceback


def main() -> int:
    try:
        from PySide6.QtWidgets import QApplication
    except ImportError as exc:
        print(
            "XATO: PySide6 topilmadi.\n"
            "Yechim: .venv/bin/pip install PySide6\n"
            f"Batafsil: {exc}",
            file=sys.stderr,
        )
        return 1

    from core.config import APP_NAME, APP_VERSION, ensure_directories
    from desktop.main_window import MainWindow
    from desktop.theme import apply_theme

    ensure_directories()

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName("LinuxAIAssistant")
    apply_theme(app)

    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # noqa: BLE001 — xato yashirilmaydi, to'liq iz qoldiriladi
        traceback.print_exc()
        print("\nDastur kutilmagan xato bilan to'xtadi. Yuqoridagi izni yuboring.")
        sys.exit(1)
