"""Testlar uchun umumiy sozlama — GUI ni ekransiz (offscreen) rejimda ishlatadi."""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest  # noqa: E402


@pytest.fixture(scope="session")
def qapp():
    from PySide6.QtWidgets import QApplication

    from desktop.theme import apply_theme

    app = QApplication.instance() or QApplication([])
    apply_theme(app)
    yield app


@pytest.fixture()
def window(qapp, tmp_path):
    from core.config import SettingsStore
    from desktop.main_window import MainWindow
    from tests.fakes import FakeEngine, make_memory, wait_for

    win = MainWindow(
        settings_store=SettingsStore(tmp_path / "settings.json"),
        ai_engine=FakeEngine(),
        memory=make_memory(tmp_path),
    )
    yield win
    # Worker tugashini kutmasdan oynani yopish QThread crashiga olib keladi.
    wait_for(lambda: win._worker is None)
    win.close()
