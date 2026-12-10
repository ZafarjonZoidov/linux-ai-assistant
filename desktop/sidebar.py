"""Yon panel (sidebar): navigatsiya, yangi suhbat, tizim holati."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from core.config import APP_VERSION, PHASE

# (page_id, label) — page_id MainWindow dagi QStackedWidget bilan bog'langan.
NAV_ITEMS: tuple[tuple[str, str], ...] = (
    ("chat", "💬  Chat"),
    ("vision", "🖥  Screen Vision"),
    ("control", "⌨  Computer Control"),
    ("agents", "🤖  AI Agents"),
    ("memory", "🧠  Memory"),
    ("automation", "⚙  Automation"),
    ("settings", "🔧  Settings"),
)


class Sidebar(QFrame):
    """Navigatsiya paneli."""

    page_selected = Signal(str)
    new_conversation_requested = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(228)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 22, 16, 16)
        layout.setSpacing(10)

        logo = QLabel("✦  AI ASSISTANT")
        logo.setObjectName("logo")
        layout.addWidget(logo)
        layout.addSpacing(18)

        new_chat = QPushButton("+  Yangi suhbat")
        new_chat.setObjectName("secondary")
        new_chat.setToolTip("Suhbatni tozalab, yangisini boshlash")
        new_chat.clicked.connect(self.new_conversation_requested.emit)
        layout.addWidget(new_chat)
        layout.addSpacing(12)

        self._buttons: dict[str, QPushButton] = {}
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)

        for page_id, label in NAV_ITEMS:
            button = QPushButton(label)
            button.setObjectName("nav")
            button.setCheckable(True)
            button.setCursor(button.cursor())
            button.clicked.connect(lambda _=False, pid=page_id: self.page_selected.emit(pid))
            self._group.addButton(button)
            self._buttons[page_id] = button
            layout.addWidget(button)

        layout.addStretch(1)

        self.connection_label = QLabel("●  AI ULANMAGAN")
        self.connection_label.setObjectName("statusWarn")
        layout.addWidget(self.connection_label)

        version = QLabel(f"v{APP_VERSION} · {PHASE.split(' — ')[0]}")
        version.setObjectName("muted")
        version.setStyleSheet("font-size: 10px; color: #6b7285;")
        layout.addWidget(version)

    def set_current(self, page_id: str) -> None:
        """Tanlangan sahifani vizual belgilaydi (signal chiqarmaydi)."""
        button = self._buttons.get(page_id)
        if button is not None:
            button.setChecked(True)

    def set_connection_state(self, connected: bool, model: str = "") -> None:
        if connected:
            self.connection_label.setObjectName("statusOk")
            self.connection_label.setText("●  AI ULANDI")
            self.connection_label.setToolTip(model)
        else:
            self.connection_label.setObjectName("statusWarn")
            self.connection_label.setText("●  AI ULANMAGAN")
            self.connection_label.setToolTip("")
        # objectName o'zgarganda uslubni qayta qo'llash kerak
        self.connection_label.style().unpolish(self.connection_label)
        self.connection_label.style().polish(self.connection_label)
