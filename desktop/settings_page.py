"""Sozlamalar sahifasi: model, til, xavfsizlik, ma'lumot yo'li.

PHASE 1: sozlamalar JSON faylga saqlanadi. Model tanlovi PHASE 2 da
haqiqiy provayder bilan bog'lanadi.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from core.config import LANGUAGES, SUGGESTED_MODELS, Settings
from core.model_manager import ModelManager


class SettingsPage(QWidget):
    """Sozlamalarni tahrirlash va saqlash."""

    settings_saved = Signal(object)  # Settings

    def __init__(
        self,
        settings: Settings,
        settings_path: str = "",
        model_manager: ModelManager | None = None,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self._settings = settings
        self._settings_path = settings_path
        self._model_manager = model_manager or ModelManager()

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        # Kichik oynada ham hamma sozlama ko'rinishi uchun skroll.
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        outer.addWidget(self.scroll)

        inner = QWidget()
        self.scroll.setWidget(inner)

        layout = QVBoxLayout(inner)
        layout.setContentsMargins(28, 22, 28, 20)
        layout.setSpacing(14)

        title = QLabel("Settings")
        title.setObjectName("title")
        layout.addWidget(title)

        subtitle = QLabel("Ilova sozlamalari. O'zgarishlar saqlangandan keyin kuchga kiradi.")
        subtitle.setObjectName("muted")
        layout.addWidget(subtitle)

        layout.addWidget(self._build_ai_card())
        layout.addWidget(self._build_security_card())
        layout.addWidget(self._build_about_card())

        footer = QHBoxLayout()
        self.status = QLabel("")
        self.status.setObjectName("statusOk")
        footer.addWidget(self.status)
        footer.addStretch(1)

        reset_btn = QPushButton("Bekor qilish")
        reset_btn.setObjectName("secondary")
        reset_btn.clicked.connect(self.reload)
        footer.addWidget(reset_btn)

        save_btn = QPushButton("Saqlash")
        save_btn.clicked.connect(self.save)
        footer.addWidget(save_btn)
        layout.addLayout(footer)

        layout.addStretch(1)

    # --- UI qurish ------------------------------------------------------
    def _card(self, heading: str) -> tuple[QFrame, QFormLayout]:
        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 16, 20, 16)
        card_layout.setSpacing(10)

        header = QLabel(heading)
        header.setObjectName("sectionTitle")
        card_layout.addWidget(header)

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        form.setHorizontalSpacing(24)
        form.setVerticalSpacing(10)
        card_layout.addLayout(form)
        return card, form

    def _build_ai_card(self) -> QFrame:
        card, form = self._card("AI model")

        self.provider_combo = QComboBox()
        self.provider_combo.addItems(["opencode"])
        form.addRow("Provayder", self.provider_combo)

        self.model_combo = QComboBox()
        self.model_combo.setEditable(True)
        self.model_combo.addItems(list(SUGGESTED_MODELS))
        self.model_combo.currentTextChanged.connect(self._update_capability_hint)
        form.addRow("Model", self.model_combo)

        self.capability_label = QLabel("")
        self.capability_label.setObjectName("muted")
        self.capability_label.setStyleSheet("font-size: 11px;")
        form.addRow("Imkoniyatlar", self.capability_label)

        self.language_combo = QComboBox()
        for code, label in LANGUAGES.items():
            self.language_combo.addItem(label, code)
        form.addRow("Interfeys tili", self.language_combo)

        hint = QLabel(
            "Model ro'yxati hali tekshirilmagan. PHASE 2 da qaysi model haqiqatan "
            "ishlashi aniqlanadi. Kalit va tokenlar bu faylga saqlanmaydi."
        )
        hint.setWordWrap(True)
        hint.setObjectName("muted")
        form.addRow("", hint)
        return card

    def _build_security_card(self) -> QFrame:
        card, form = self._card("Xavfsizlik va ma'lumot")

        self.confirm_check = QCheckBox("Xavfli amallardan oldin tasdiqlash so'ralsin")
        form.addRow("", self.confirm_check)

        self.shell_check = QCheckBox("AI tasdiqlangan Linux buyruqlarini bajarishi mumkin")
        form.addRow("", self.shell_check)

        self.history_check = QCheckBox("Suhbat tarixi saqlansin")
        form.addRow("", self.history_check)

        self.screenshot_check = QCheckBox(
            "Skrinshotni AI ga yuborishga ruxsat (har safar tasdiq so'raladi)"
        )
        form.addRow("", self.screenshot_check)

        self.voice_check = QCheckBox("Ovozli rejim yoqilsin (PHASE 6)")
        form.addRow("", self.voice_check)
        return card

    def _build_about_card(self) -> QFrame:
        card, form = self._card("Ma'lumotlar")
        self.path_label = QLabel(self._settings_path or "—")
        self.path_label.setWordWrap(True)
        self.path_label.setObjectName("muted")
        self.path_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        form.addRow("Sozlamalar fayli", self.path_label)
        return card

    # --- Holat ----------------------------------------------------------
    def set_settings(self, settings: Settings) -> None:
        self._settings = settings
        self.reload()

    def reload(self) -> None:
        s = self._settings
        self.model_combo.setCurrentText(s.model)
        idx = self.language_combo.findData(s.language)
        self.language_combo.setCurrentIndex(max(idx, 0))
        self.confirm_check.setChecked(s.require_confirmation)
        self.shell_check.setChecked(s.allow_shell_commands)
        self.history_check.setChecked(s.save_history)
        self.screenshot_check.setChecked(s.send_screenshot_to_ai)
        self.voice_check.setChecked(s.voice_enabled)
        self.status.setText("")
        self._update_capability_hint(s.model)

    def _update_capability_hint(self, model: str) -> None:
        if not model.strip():
            self.capability_label.setText("Model tanlanmagan.")
            return
        self.capability_label.setText(self._model_manager.describe(model))

    def collect(self) -> Settings:
        """Formadagi qiymatlardan yangi Settings yasaydi."""
        return Settings(
            provider=self.provider_combo.currentText() or "opencode",
            model=self.model_combo.currentText().strip(),
            language=self.language_combo.currentData() or "uz",
            theme=self._settings.theme,
            voice_enabled=self.voice_check.isChecked(),
            save_history=self.history_check.isChecked(),
            require_confirmation=self.confirm_check.isChecked(),
            allow_shell_commands=self.shell_check.isChecked(),
            send_screenshot_to_ai=self.screenshot_check.isChecked(),
        )

    def save(self) -> None:
        settings = self.collect()
        if not settings.model:
            self.status.setObjectName("statusWarn")
            self.status.setText("Model nomi bo'sh bo'lmasligi kerak.")
            self._restyle_status()
            return
        self._settings = settings
        self.status.setObjectName("statusOk")
        self.status.setText("✓  Sozlamalar saqlandi")
        self._restyle_status()
        self.settings_saved.emit(settings)

    def _restyle_status(self) -> None:
        self.status.style().unpolish(self.status)
        self.status.style().polish(self.status)
