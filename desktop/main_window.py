"""Asosiy oyna: sidebar + sahifalar, AI javoblari, xotira va sozlamalar.

AI so'rovi `AiWorker` (QThread) da bajariladi — GUI hech qachon muzlamaydi.
Suhbatlar SQLite da saqlanadi (PHASE 3) va Memory sahifasidan tiklanadi.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from core.ai_engine import AiEngine
from core.config import APP_NAME, APP_VERSION, SUGGESTED_MODELS, Settings, SettingsStore
from core.memory import MemoryService
from core.model_manager import VERIFIED_CAPABILITIES
from core.provider_interface import Message
from desktop.ai_worker import AiWorker
from desktop.chat_widget import ChatWidget
from desktop.memory_page import MemoryPage
from desktop.ocr_worker import OcrWorker
from desktop.pages import AgentsPage, AutomationPage, ControlPage
from desktop.settings_page import SettingsPage
from desktop.sidebar import Sidebar
from desktop.vision_page import ScreenVisionPage
from storage.conversation_store import ConversationStore
from storage.database import Database
from vision import ocr as ocr_module
from vision.screenshot import ScreenCaptureError, capture_screen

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
    def __init__(
        self,
        settings_store: SettingsStore | None = None,
        ai_engine: AiEngine | None = None,
        memory: MemoryService | None = None,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self._store = settings_store or SettingsStore()
        self.settings: Settings = self._store.load()
        self.ai_engine = ai_engine or AiEngine()
        self.memory = memory or MemoryService(
            ConversationStore(Database()), enabled=self.settings.save_history
        )
        self._history: list[Message] = []
        self._conversation_id: str | None = None
        self._worker: AiWorker | None = None
        self._vision_worker: AiWorker | None = None
        self._ocr_worker: OcrWorker | None = None
        self._ai_connected = False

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
        self.sidebar.conversation_selected.connect(self.open_conversation)
        layout.addWidget(self.sidebar)

        self.pages = QStackedWidget()
        layout.addWidget(self.pages, 1)

        self.chat_page, self.chat = self._build_chat_page()

        self.settings_page = SettingsPage(
            self.settings,
            settings_path=str(self._store.path),
            model_manager=self.ai_engine.model_manager,
        )
        self.settings_page.settings_saved.connect(self._on_settings_saved)

        self.memory_page = MemoryPage()
        self.memory_page.open_requested.connect(self.open_conversation)
        self.memory_page.delete_requested.connect(self.delete_conversation)
        self.memory_page.refresh_requested.connect(self.refresh_memory)

        self.vision_page = ScreenVisionPage()
        self.vision_page.capture_requested.connect(self.capture_screen)
        self.vision_page.ocr_requested.connect(self.run_ocr)
        self.vision_page.analyze_requested.connect(self.analyze_screenshot)
        self.vision_page.set_ocr_available(ocr_module.is_available(), ocr_module.INSTALL_HINT)

        # Sahifalar faqat bir marta yaratiladi va QStackedWidget ga qo'shiladi.
        self._page_widgets: dict[str, QWidget] = {
            "chat": self.chat_page,
            "vision": self.vision_page,
            "control": ControlPage(),
            "agents": AgentsPage(),
            "memory": self.memory_page,
            "automation": AutomationPage(),
            "settings": self.settings_page,
        }
        for page_id in ("chat", "vision", "control", "agents", "memory", "automation", "settings"):
            self.pages.addWidget(self._page_widgets[page_id])

        self.show_page("chat")
        self._sync_connection_state()
        self.refresh_memory()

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
        self.ai_status_label = QLabel("AI ULANMAGAN")
        self.ai_status_label.setObjectName("statusWarn")
        self.ai_status_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        model_wrap.addWidget(model_label, alignment=Qt.AlignmentFlag.AlignRight)
        model_wrap.addWidget(self.header_model_combo)
        model_wrap.addWidget(self.ai_status_label, alignment=Qt.AlignmentFlag.AlignRight)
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
        elif page_id == "settings":
            self.settings_page.set_settings(self.settings)
        elif page_id == "memory":
            self.refresh_memory()
        elif page_id == "vision":
            self.vision_page.set_ocr_available(
                ocr_module.is_available(), ocr_module.INSTALL_HINT
            )

    # --- Chat va AI -----------------------------------------------------
    def _on_message_submitted(self, text: str) -> None:
        if self._worker is not None and self._worker.isRunning():
            return

        availability_error = self.ai_engine.availability_error()
        if availability_error:
            self.chat.add_assistant_message(f"⚠ {availability_error}")
            return

        if self.memory.enabled and self._conversation_id is None:
            self._conversation_id = self.memory.begin(text)
        self.memory.remember(self._conversation_id, "user", text)

        self._history.append(Message("user", text))
        messages = list(self._history)

        self.chat.set_busy(True)
        self._set_ai_status("●  AI javob bermoqda...", ok=True)

        self._worker = AiWorker(
            self.ai_engine, messages, self.settings.model, parent=self
        )
        self._worker.succeeded.connect(self._on_ai_success)
        self._worker.failed.connect(self._on_ai_failure)
        self._worker.finished.connect(self._on_ai_finished)
        self._worker.start()

    def _on_ai_success(self, answer: str) -> None:
        self._history.append(Message("assistant", answer))
        self.memory.remember(self._conversation_id, "assistant", answer)
        self.chat.add_assistant_message(answer)
        self._ai_connected = True
        self._sync_connection_state()
        self.refresh_memory()

    def _on_ai_failure(self, message: str) -> None:
        # Xato yashirilmaydi: chatda tushunarli matn, terminalda to'liq iz.
        self.chat.add_assistant_message(f"⚠ AI xatosi:\n{message}")
        self._set_ai_status("●  AI xatosi", ok=False)

    def _on_ai_finished(self) -> None:
        self.chat.set_busy(False)
        if self._worker is not None:
            self._worker.deleteLater()
            self._worker = None
        if self._ai_connected:
            self._sync_connection_state()

    def _on_voice_requested(self) -> None:
        self.chat.add_assistant_message(
            "Ovozli kiritish PHASE 6 da qo'shiladi. Hozircha matn orqali yozing."
        )

    def _on_screen_requested(self) -> None:
        self.show_page("vision")

    # --- Screen Vision ---------------------------------------------------
    def capture_screen(self) -> None:
        """Skrinshot oladi va oldindan ko'rsatadi. AI ga yubormaydi."""
        try:
            screenshot = capture_screen()
        except ScreenCaptureError as exc:
            self.vision_page.show_error(exc.user_text())
            return
        self.vision_page.set_screenshot(screenshot.path, screenshot.width, screenshot.height)

    def run_ocr(self, path: str) -> None:
        if not ocr_module.is_available():
            self.vision_page.show_error(ocr_module.INSTALL_HINT)
            return
        if self._ocr_worker is not None and self._ocr_worker.isRunning():
            return
        self.vision_page.set_busy(True)
        self._ocr_worker = OcrWorker(Path(path), self)
        self._ocr_worker.succeeded.connect(self._on_ocr_success)
        self._ocr_worker.failed.connect(self._on_ocr_failure)
        self._ocr_worker.finished.connect(self._on_ocr_finished)
        self._ocr_worker.start()

    def _on_ocr_success(self, text: str) -> None:
        self.vision_page.set_ocr_text(text)

    def _on_ocr_failure(self, message: str) -> None:
        self.vision_page.show_error(message)

    def _on_ocr_finished(self) -> None:
        self.vision_page.set_busy(False)
        if self._ocr_worker is not None:
            self._ocr_worker.deleteLater()
            self._ocr_worker = None

    def _vision_model(self) -> str | None:
        if self.ai_engine.model_manager.capabilities(self.settings.model).vision:
            return self.settings.model
        for model, caps in VERIFIED_CAPABILITIES.items():
            if caps.vision:
                return model
        return None

    def analyze_screenshot(self, path: str, question: str, confirm: bool = True) -> None:
        """Skrinshotni tasdiqlangandan keyin vision modelga yuboradi."""
        if not self.settings.send_screenshot_to_ai:
            QMessageBox.information(
                self,
                "Ruxsat kerak",
                "Skrinshotni AI ga yuborish o'chirilgan.\n\n"
                "Settings → «Skrinshotni AI ga yuborishga ruxsat» ni yoqing.",
            )
            return

        image_path = Path(path)
        if not image_path.exists():
            self.vision_page.show_error(f"Skrinshot topilmadi: {image_path}")
            return

        model = self._vision_model()
        if model is None:
            self.vision_page.show_error(
                "Vision qobiliyatli model topilmadi. Settings da "
                "`opencode/nemotron-3.5-super-vl-free` ni tanlang."
            )
            return

        if confirm:
            answer = QMessageBox.question(
                self,
                "Rasmni yuborish",
                "Quyidagi skrinshot AI modelga yuboriladi:\n\n"
                f"Fayl: {image_path.name}\nModel: {model}\n\n"
                "Rasmda maxfiy ma'lumot bo'lsa, bekor qiling. Davom etasizmi?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return

        if self._vision_worker is not None and self._vision_worker.isRunning():
            return

        prompt = question or "Ekranda nima ko'rinmoqda? Qisqa va aniq tushuntir."
        self.vision_page.set_busy(True)
        self._vision_worker = AiWorker(
            self.ai_engine,
            [Message("user", prompt)],
            model,
            attachments=[image_path],
            parent=self,
        )
        self._vision_worker.succeeded.connect(self._on_vision_success)
        self._vision_worker.failed.connect(self._on_vision_failure)
        self._vision_worker.finished.connect(self._on_vision_finished)
        self._vision_worker.start()

    def _on_vision_success(self, answer: str) -> None:
        self.vision_page.show_result(answer)
        self._ai_connected = True
        self._sync_connection_state()

    def _on_vision_failure(self, message: str) -> None:
        self.vision_page.show_error(message)

    def _on_vision_finished(self) -> None:
        self.vision_page.set_busy(False)
        if self._vision_worker is not None:
            self._vision_worker.deleteLater()
            self._vision_worker = None

    def new_conversation(self) -> None:
        if self._worker is not None and self._worker.isRunning():
            return
        self._history.clear()
        self._conversation_id = None
        self.chat.clear()
        self.show_page("chat")

    # --- Xotira ---------------------------------------------------------
    def refresh_memory(self) -> None:
        conversations = self.memory.conversations()
        self.memory_page.set_conversations(conversations)
        self.sidebar.set_recent_conversations(
            [(c.id, c.title) for c in conversations[:4]]
        )

    def open_conversation(self, conversation_id: str) -> None:
        if self._worker is not None and self._worker.isRunning():
            return
        messages = self.memory.load(conversation_id)
        if not messages:
            self.memory_page.status.setText("Bu suhbatda xabar topilmadi.")
            return

        self._history = list(messages)
        self._conversation_id = conversation_id
        self.chat.clear()
        for message in messages:
            if message.role == "user":
                self.chat.add_user_message(message.content)
            elif message.role == "assistant":
                self.chat.add_assistant_message(message.content)
        self.show_page("chat")

    def delete_conversation(self, conversation_id: str, confirm: bool = True) -> None:
        if confirm:
            answer = QMessageBox.question(
                self,
                "Suhbatni o'chirish",
                "Bu suhbat bazadan butunlay o'chiriladi. Davom etasizmi?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return
        deleted = self.memory.delete(conversation_id)
        if self._conversation_id == conversation_id:
            self._conversation_id = None
            self._history.clear()
            self.chat.clear()
        self.refresh_memory()
        self.memory_page.status.setText(
            "Suhbat o'chirildi." if deleted else "Suhbat topilmadi."
        )

    # --- Sozlamalar -----------------------------------------------------
    def _on_settings_saved(self, settings: Settings) -> None:
        self.settings = settings
        self.memory.enabled = settings.save_history
        self._store.save(settings)
        self.header_model_combo.setCurrentText(settings.model)
        self._sync_connection_state()
        self.refresh_memory()

    def _on_header_model_changed(self) -> None:
        model = self.header_model_combo.currentText().strip()
        if not model:
            return
        self.settings.model = model
        self._store.save(self.settings)
        self.settings_page.set_settings(self.settings)

    def _set_ai_status(self, text: str, ok: bool) -> None:
        self.ai_status_label.setText(text)
        self.ai_status_label.setObjectName("statusOk" if ok else "statusWarn")
        self.ai_status_label.style().unpolish(self.ai_status_label)
        self.ai_status_label.style().polish(self.ai_status_label)

    def _sync_connection_state(self) -> None:
        if self._ai_connected:
            self._set_ai_status("●  AI ULANDI", ok=True)
            self.sidebar.set_connection_state(True, self.settings.model)
        else:
            self._set_ai_status("AI ULANMAGAN", ok=False)
            self.sidebar.set_connection_state(False)
        self.header_model_combo.setCurrentText(self.settings.model)
