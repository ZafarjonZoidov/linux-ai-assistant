"""Chat oynasi: xabarlar ro'yxati, matn kiritish, yuborish.

PHASE 1: AI hali ulanmagan — xabarlar faqat ko'rsatiladi. AI javobi
PHASE 2 da ishchi oqim (worker thread) orqali qo'shiladi.
"""

from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

WELCOME_HTML = (
    "<h2 style='color:#a78bfa;margin:0;'>Assalomu alaykum!</h2>"
    "<p style='color:#c4c9d8;'>Men sizning Linux AI yordamchingizman. "
    "Hozircha <b>PHASE 1</b> tayyor: interfeys va sozlamalar ishlayapti.</p>"
    "<p style='color:#9299ad;font-size:12px;'>AI modeli PHASE 2 da ulanadi.</p>"
)


class MessageBubble(QFrame):
    """Bitta xabar uchun yumaloq blok."""

    def __init__(self, role: str, text: str, timestamp: str | None = None, parent=None) -> None:
        super().__init__(parent)
        is_user = role == "user"
        self.setObjectName("userBubble" if is_user else "assistantBubble")
        self.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Minimum)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(4)

        header = QLabel(f"{'SIZ' if is_user else 'ASSISTANT'}  ·  {timestamp or datetime.now():%H:%M}")
        header.setObjectName("bubbleUserRole" if is_user else "bubbleRole")
        layout.addWidget(header)

        body = QLabel(text)
        body.setWordWrap(True)
        body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        if not is_user:
            # Assistant javoblari markdown (qalin matn, ro'yxat, kod) bilan chiqadi.
            body.setTextFormat(Qt.TextFormat.MarkdownText)
        layout.addWidget(body)

        # Qisqa xabar ham, uzun xabar ham o'qish uchun qulay kenglikda bo'lsin.
        metrics = body.fontMetrics()
        single_line = metrics.horizontalAdvance(text)
        width = min(max(single_line + 32, 200), 620)
        self.setFixedWidth(width)


class ChatWidget(QWidget):
    """Chat sahifasining asosiy qismi."""

    message_submitted = Signal(str)
    voice_requested = Signal()
    screen_requested = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(12)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._container = QWidget()
        self._messages = QVBoxLayout(self._container)
        self._messages.setContentsMargins(2, 2, 8, 2)
        self._messages.setSpacing(10)
        self._messages.addStretch(1)
        self.scroll.setWidget(self._container)
        root.addWidget(self.scroll, 1)

        self.empty_state = QLabel(WELCOME_HTML)
        self.empty_state.setTextFormat(Qt.TextFormat.RichText)
        self.empty_state.setWordWrap(True)
        self.empty_state.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self._messages.insertWidget(0, self.empty_state)

        bar = QHBoxLayout()
        bar.setSpacing(8)

        self.screen_button = QPushButton("🖥")
        self.screen_button.setObjectName("secondary")
        self.screen_button.setFixedWidth(44)
        self.screen_button.setToolTip("Ekran tahlili — PHASE 4 da qo'shiladi")
        self.screen_button.clicked.connect(self.screen_requested.emit)
        bar.addWidget(self.screen_button)

        self.voice_button = QPushButton("🎤")
        self.voice_button.setObjectName("secondary")
        self.voice_button.setFixedWidth(44)
        self.voice_button.setToolTip("Ovozli kiritish — PHASE 6 da qo'shiladi")
        self.voice_button.clicked.connect(self.voice_requested.emit)
        bar.addWidget(self.voice_button)

        self.input = QLineEdit()
        self.input.setPlaceholderText("Xabar yozing yoki savol bering...")
        self.input.returnPressed.connect(self.submit)
        bar.addWidget(self.input, 1)

        self.send_button = QPushButton("Yuborish  ➤")
        self.send_button.clicked.connect(self.submit)
        bar.addWidget(self.send_button)

        root.addLayout(bar)

    # --- Xabar qo'shish -------------------------------------------------
    def _append_widget(self, widget: QWidget) -> None:
        if not self.empty_state.isHidden():
            self.empty_state.hide()
        self._messages.insertWidget(self._messages.count() - 1, widget)
        self._scroll_to_bottom()

    def _scroll_to_bottom(self) -> None:
        bar = self.scroll.verticalScrollBar()
        bar.setValue(bar.maximum())

    def add_user_message(self, text: str) -> None:
        bubble = MessageBubble("user", text)
        wrapper = QWidget()
        row = QHBoxLayout(wrapper)
        row.setContentsMargins(0, 0, 0, 0)
        row.addStretch(1)
        row.addWidget(bubble)
        self._append_widget(wrapper)

    def add_assistant_message(self, text: str) -> None:
        bubble = MessageBubble("assistant", text)
        wrapper = QWidget()
        row = QHBoxLayout(wrapper)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(bubble)
        row.addStretch(1)
        self._append_widget(wrapper)

    # --- Yuborish -------------------------------------------------------
    def set_busy(self, busy: bool) -> None:
        """AI javobi kutilayotganda kiritishni vaqtincha bloklaydi."""
        self.input.setEnabled(not busy)
        self.send_button.setEnabled(not busy)
        self.send_button.setText("Kutilmoqda..." if busy else "Yuborish  ➤")
        self.input.setPlaceholderText(
            "AI javob bermoqda..." if busy else "Xabar yozing yoki savol bering..."
        )

    def submit(self) -> None:
        text = self.input.text().strip()
        if not text:
            return
        self.input.clear()
        self.add_user_message(text)
        self.message_submitted.emit(text)

    def clear(self) -> None:
        # empty_state doim 0-indeksda turadi, oxirgi element esa stretch.
        for index in range(self._messages.count() - 1, 0, -1):
            item = self._messages.takeAt(index)
            widget = item.widget()
            if widget is not None and widget is not self.empty_state:
                widget.deleteLater()
        self.empty_state.show()
        self.input.clear()
