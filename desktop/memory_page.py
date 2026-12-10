"""Memory sahifasi: saqlangan suhbatlarni ko'rish, ochish va o'chirish."""

from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from desktop.theme import MUTED
from storage.conversation_store import Conversation


def _format_time(iso: str) -> str:
    try:
        return datetime.fromisoformat(iso).astimezone().strftime("%d.%m.%Y %H:%M")
    except ValueError:
        return iso


class MemoryPage(QWidget):
    open_requested = Signal(str)
    delete_requested = Signal(str)
    refresh_requested = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 22, 28, 20)
        layout.setSpacing(12)

        title = QLabel("Memory")
        title.setObjectName("title")
        layout.addWidget(title)

        subtitle = QLabel(
            "Saqlangan suhbatlar shu yerda. Ochish uchun ikki marta bosing yoki "
            "«Ochish» tugmasini bosing."
        )
        subtitle.setObjectName("muted")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        self.list = QListWidget()
        self.list.setAlternatingRowColors(False)
        self.list.setStyleSheet(
            "QListWidget { background: #171b28; border: 1px solid #292e40; "
            "border-radius: 12px; padding: 6px; }"
            "QListWidget::item { padding: 9px 10px; border-radius: 8px; }"
            "QListWidget::item:selected { background: #202638; color: #a78bfa; }"
            f"QListWidget::item:disabled {{ color: {MUTED}; }}"
        )
        self.list.itemDoubleClicked.connect(lambda _item: self._open_selected())
        self.list.currentItemChanged.connect(lambda *_: self._update_buttons())
        layout.addWidget(self.list, 1)

        self.empty_label = QLabel("Saqlangan suhbatlar yo'q.")
        self.empty_label.setObjectName("muted")
        layout.addWidget(self.empty_label)

        row = QHBoxLayout()
        self.status = QLabel("")
        self.status.setObjectName("muted")
        row.addWidget(self.status)
        row.addStretch(1)

        self.open_button = QPushButton("Ochish")
        self.open_button.setToolTip("Tanlangan suhbatni chatga yuklash")
        self.open_button.clicked.connect(self._open_selected)
        row.addWidget(self.open_button)

        self.delete_button = QPushButton("O'chirish")
        self.delete_button.setObjectName("secondary")
        self.delete_button.setToolTip("Tanlangan suhbatni bazadan o'chirish")
        self.delete_button.clicked.connect(self._delete_selected)
        row.addWidget(self.delete_button)

        refresh_button = QPushButton("Yangilash")
        refresh_button.setObjectName("secondary")
        refresh_button.clicked.connect(self.refresh_requested.emit)
        row.addWidget(refresh_button)

        layout.addLayout(row)
        self._update_buttons()

    # --- Ma'lumot -------------------------------------------------------
    def set_conversations(self, conversations: list[Conversation]) -> None:
        selected = self.selected_id()
        self.list.clear()
        for conversation in conversations:
            item = QListWidgetItem(
                f"{conversation.title}\n"
                f"{conversation.message_count} xabar  ·  {_format_time(conversation.updated_at)}"
            )
            item.setData(Qt.ItemDataRole.UserRole, conversation.id)
            self.list.addItem(item)
            if conversation.id == selected:
                item.setSelected(True)
        self.empty_label.setVisible(not conversations)
        self.status.setText(
            f"{len(conversations)} ta suhbat saqlangan." if conversations else ""
        )
        self._update_buttons()

    def selected_id(self) -> str | None:
        item = self.list.currentItem()
        if item is None:
            return None
        return item.data(Qt.ItemDataRole.UserRole)

    def _update_buttons(self) -> None:
        has_selection = self.selected_id() is not None
        self.open_button.setEnabled(has_selection)
        self.delete_button.setEnabled(has_selection)

    def _open_selected(self) -> None:
        conversation_id = self.selected_id()
        if conversation_id:
            self.open_requested.emit(conversation_id)

    def _delete_selected(self) -> None:
        conversation_id = self.selected_id()
        if conversation_id:
            self.delete_requested.emit(conversation_id)
