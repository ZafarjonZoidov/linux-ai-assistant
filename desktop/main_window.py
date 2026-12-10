"""Asosiy oyna: sidebar + sahifalar, sozlamalar bilan bog'lash.

PHASE 1: AI so'rovi yo'q, shuning uchun GUI hech qachon bloklanmaydi.
PHASE 2 da AI chaqiruvlari worker thread (QThread) orqali bo'ladi.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from core.config import APP_NAME, APP_VERSION, SUGGESTED_MODELS, Settings, SettingsStore
from desktop.chat_widget import ChatWidget
from desktop.pages import (
    AgentsPage,
    AutomationPage,
    ControlPage,
    MemoryPage,
    ScreenVisionPage,
)
from desktop.settings_page import SettingsPage
from desktop.sidebar import Sidebar

PAGE_TITLES: dict[str, tuple[str, str]] = {
    "chat": ("Your AI Assistant", "Linux uchun aqlli yordamchi"),
    "vision": ("Screen Vision", "Ekranda nima bo'layotganini tushunish"),
    "control": ("Computer Control", "Sichqoncha va klaviatura boshqaruvi"),
    "agents": ("AI Agents", "Ko'p qadamli vazifalar"),
    "memory": ("Memory", "Suhbatlar va afzalliklar"),
    "automation": ("Automation", "Takrorlanuvchi vazifalar"),
    "settings": ("Settings", "Ilova sozlamalari"),
}


class MainWindow(QMainWindow):
    def __init__(self, settings_store: SettingsStore | None = None, parent=None) -> None:
        super().__init__(parent)
        self._store = settings_store or SettingsStore()
        self.settings: Settings = self._store.load()

        self.setWindowTitle(f"{APP_NAME} {APP_VERSION}")
        self.resize(1100, 720)
        self.setMinimumSize(860, 560)

        root = QWidget()
        self.setCentralWidget(root)
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.page_selected.connect(self.show_page)
        self.sidebar.new_conversation_requested.connect(self.new_conversation)
        layout.addWidget(self.sidebar)

        self.pages = QStackedWidget()
        layout.addWidget(self.pages, 1)

        self.chat_page, self.chat = self._build_chat_page()
        self.settings_page = SettingsPage(self.settings, settings_path=str(self._store.path))
        self.settings_page.settings_saved.connect(self._on_settings_saved)

        # Sahifalar faqat bir marta yaratiladi va QStackedWidget ga qo'shiladi.
        self._page_widgets: dict[str, QWidget] = {
            "chat": self.chat_page,
            "vision": ScreenVisionPage(),
            "control": ControlPage(),
            "agents": AgentsPage(),
            "memory": MemoryPage(),
            "automation": AutomationPage(),
            "settings": self.settings_page,
        }
        for page_id in ("chat", "vision", "control", "agents", "memory", "automation", "settings"):
            self.pages.addWidget(self._page_widgets[page_id])

        self.show_page("chat")
        self._sync_connection_state()

    # --- Sahifalar ------------------------------------------------------
    def _page_widget(self, page_id: str) -> QWidget:
        return self._page_widgets[page_id]

    def _build_chat_page(self) -> tuple[QWidget, ChatWidget]:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 22, 28, 20)
        layout.setSpacing(14)

        header = QHBoxLayout()

        heading = QVBoxLayout()
        heading.setSpacing(2)
        self.title_label = QLabel(PAGE_TITLES["chat"][0])
        self.title_label.setObjectName("title")
        self.subtitle_label = QLabel(PAGE_TITLES["chat"][1])
        self.subtitle_label.setObjectName("subtitle")
        heading.addWidget(self.title_label)
        heading.addWidget(self.subtitle_label)
        header.addLayout(heading)
        header.addStretch(1)

        model_wrap = QVBoxLayout()
        model_wrap.setSpacing(2)
        model_label = QLabel("AI model")
        model_label.setObjectName("muted")
        model_label.setStyleSheet("font-size: 10px;")
        self.header_model_combo = QComboBox()
        self.header_model_combo.setEditable(True)
        self.header_model_combo.addItems(list(SUGGESTED_MODELS))
        self.header_model_combo.setMinimumWidth(240)
        self.header_model_combo.activated.connect(self._on_header_model_changed)
        model_wrap.addWidget(model_label, alignment=Qt.AlignmentFlag.AlignRight)
        model_wrap.addWidget(self.header_model_combo)
        header.addLayout(model_wrap)

        layout.addLayout(header)

        self.chat = ChatWidget()
        self.chat.message_submitted.connect(self._on_message_submitted)
        self.chat.voice_requested.connect(self._on_voice_requested)
        self.chat.screen_requested.connect(self._on_screen_requested)
        layout.addWidget(self.chat, 1)
        return page, self.chat

    def show_page(self, page_id: str) -> None:
        widget = self._page_widget(page_id)
        self.pages.setCurrentWidget(widget)
        self.sidebar.set_current(page_id)
        if page_id == "chat":
            self.title_label.setText(PAGE_TITLES["chat"][0])
            self.subtitle_label.setText(PAGE_TITLES["chat"][1])
        if page_id == "settings":
            self.settings_page.set_settings(self.settings)

    # --- Chat -----------------------------------------------------------
    def _on_message_submitted(self, text: str) -> None:
        """PHASE 1: javob faqat tushuntirish. PHASE 2 da AI javobi shu yerda."""
        self.chat.add_assistant_message(
            "AI modeli hali ulanmagan (PHASE 2 navbatda).\n"
            "Xabaringiz qabul qilindi, lekin hozircha javob bera olmayman. "
            "Modelni Settings bo'limida tanlashingiz mumkin."
        )

    def _on_voice_requested(self) -> None:
        self.chat.add_assistant_message(
            "Ovozli kiritish PHASE 6 da qo'shiladi. Hozircha matn orqali yozing."
        )

    def _on_screen_requested(self) -> None:
        self.chat.add_assistant_message(
            "Ekran tahlili PHASE 4 da qo'shiladi. Hozircha skrinshot yuborilmaydi."
        )

    def new_conversation(self) -> None:
        self.chat.clear()
        self.show_page("chat")

    # --- Sozlamalar -----------------------------------------------------
    def _on_settings_saved(self, settings: Settings) -> None:
        self.settings = settings
        self._store.save(settings)
        self.header_model_combo.setCurrentText(settings.model)
        self.settings_page.status.setText("✓  Sozlamalar saqlandi")
        self._sync_connection_state()

    def _on_header_model_changed(self) -> None:
        model = self.header_model_combo.currentText().strip()
        if not model:
            return
        self.settings.model = model
        self._store.save(self.settings)
        self.settings_page.set_settings(self.settings)

    def _sync_connection_state(self) -> None:
        # PHASE 1: haqiqiy ulanish tekshiruvi yo'q — halol holat ko'rsatiladi.
        self.sidebar.set_connection_state(False)
        self.header_model_combo.setCurrentText(self.settings.model)
