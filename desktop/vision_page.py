"""Screen Vision sahifasi: skrinshot, oldindan ko'rish, OCR va AI tahlili.

Muhim: skrinshot hech qachon avtomatik yuborilmaydi. AI ga yuborishdan oldin
foydalanuvchi tasdiqlaydi (MainWindow dagi dialog).
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class ScreenVisionPage(QWidget):
    capture_requested = Signal()
    ocr_requested = Signal(str)
    analyze_requested = Signal(str, str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._pixmap: QPixmap | None = None
        self._screenshot_path: Path | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 22, 28, 20)
        layout.setSpacing(12)

        title = QLabel("Screen Vision")
        title.setObjectName("title")
        layout.addWidget(title)

        subtitle = QLabel(
            "Ekranni suratga oling, matnini ajratib oling yoki vision modeldan "
            "tushuntirish so'rang. Rasm faqat siz tasdiqlaganingizdan keyin yuboriladi."
        )
        subtitle.setObjectName("muted")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        self.preview = QLabel(
            "Skrinshot hali olinmagan.\n«Skrinshot olish» tugmasini bosing."
        )
        self.preview.setObjectName("preview")
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setWordWrap(True)
        self.preview.setMinimumHeight(240)
        self.preview.setSizePolicy(
            self.preview.sizePolicy().horizontalPolicy(), self.preview.sizePolicy().verticalPolicy()
        )
        layout.addWidget(self.preview, 1)

        info_row = QHBoxLayout()
        self.info_label = QLabel("")
        self.info_label.setObjectName("muted")
        info_row.addWidget(self.info_label)
        info_row.addStretch(1)

        self.ocr_status = QLabel("")
        self.ocr_status.setObjectName("statusWarn")
        info_row.addWidget(self.ocr_status)
        layout.addLayout(info_row)

        controls = QHBoxLayout()
        self.capture_button = QPushButton("Skrinshot olish")
        self.capture_button.setToolTip("Joriy ekranni PNG sifatida saqlaydi")
        self.capture_button.clicked.connect(self.capture_requested.emit)
        controls.addWidget(self.capture_button)

        self.ocr_button = QPushButton("Matnni ajratish (OCR)")
        self.ocr_button.setObjectName("secondary")
        self.ocr_button.setEnabled(False)
        self.ocr_button.setToolTip("Skrinshotdan matnni ajratib oladi (tesseract kerak)")
        self.ocr_button.clicked.connect(self._request_ocr)
        controls.addWidget(self.ocr_button)
        controls.addStretch(1)
        layout.addLayout(controls)

        self.ocr_output = QPlainTextEdit()
        self.ocr_output.setReadOnly(True)
        self.ocr_output.setPlaceholderText("OCR matni shu yerda chiqadi...")
        self.ocr_output.setMaximumHeight(110)
        self.ocr_output.hide()
        layout.addWidget(self.ocr_output)

        question_row = QHBoxLayout()
        self.question = QLineEdit()
        self.question.setText("Ekranda nima ko'rinmoqda? Qisqa va aniq tushuntir.")
        self.question.setPlaceholderText("Vision modelga savol...")
        question_row.addWidget(self.question, 1)

        self.analyze_button = QPushButton("AI ga yuborish")
        self.analyze_button.setEnabled(False)
        self.analyze_button.setToolTip("Rasmni tasdiqlagandan keyin vision modelga yuboradi")
        self.analyze_button.clicked.connect(self._request_analyze)
        question_row.addWidget(self.analyze_button)
        layout.addLayout(question_row)

        self.result_scroll = QScrollArea()
        self.result_scroll.setWidgetResizable(True)
        self.result_scroll.setMaximumHeight(180)
        self.result_scroll.hide()

        result_holder = QFrame()
        result_holder.setObjectName("card")
        result_layout = QVBoxLayout(result_holder)
        result_layout.setContentsMargins(14, 10, 14, 10)
        self.result_label = QLabel("")
        self.result_label.setWordWrap(True)
        self.result_label.setTextFormat(Qt.TextFormat.MarkdownText)
        self.result_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        result_layout.addWidget(self.result_label)
        self.result_scroll.setWidget(result_holder)
        layout.addWidget(self.result_scroll)

        self.set_ocr_available(False)

    # --- Holat ----------------------------------------------------------
    def set_ocr_available(self, available: bool, message: str = "") -> None:
        self._ocr_available = available
        if not available:
            self.ocr_button.setEnabled(False)
            self.ocr_status.setText("OCR: tesseract o'rnatilmagan")
            self.ocr_status.setToolTip(message)
        else:
            self.ocr_button.setEnabled(self._screenshot_path is not None)
            self.ocr_status.setText("OCR tayyor")

    def set_screenshot(self, path: Path, width: int, height: int) -> None:
        self._screenshot_path = Path(path)
        self._pixmap = QPixmap(str(path))
        self.result_scroll.hide()
        self.ocr_output.hide()
        self.ocr_output.clear()
        self._info_text = f"{Path(path).name}  ·  {width}×{height}  ·  saqlandi"
        self.info_label.setText(self._info_text)
        self.preview.setText("")
        self._update_preview()
        self.ocr_button.setEnabled(getattr(self, "_ocr_available", False))
        self.analyze_button.setEnabled(True)

    def set_ocr_text(self, text: str) -> None:
        self.ocr_output.show()
        self.ocr_output.setPlainText(text or "(matn topilmadi)")

    def show_result(self, markdown: str) -> None:
        self.result_label.setText(markdown)
        self.result_scroll.show()

    def show_error(self, message: str) -> None:
        self.result_label.setText(f"⚠ {message}")
        self.result_scroll.show()

    def set_busy(self, busy: bool) -> None:
        self.capture_button.setEnabled(not busy)
        self.analyze_button.setEnabled(not busy and self._screenshot_path is not None)
        self.ocr_button.setEnabled(
            not busy and self._screenshot_path is not None and getattr(self, "_ocr_available", False)
        )
        self.info_label.setText(
            "Bajarilmoqda..." if busy else getattr(self, "_info_text", "")
        )

    # --- Ichki ----------------------------------------------------------
    def _request_ocr(self) -> None:
        if self._screenshot_path is not None:
            self.ocr_requested.emit(str(self._screenshot_path))

    def _request_analyze(self) -> None:
        if self._screenshot_path is not None:
            self.analyze_requested.emit(
                str(self._screenshot_path), self.question.text().strip()
            )

    def _update_preview(self) -> None:
        if self._pixmap is None or self._pixmap.isNull():
            return
        size = self.preview.size()
        if size.width() <= 2 or size.height() <= 2:
            return
        self.preview.setPixmap(
            self._pixmap.scaled(
                size,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )

    def resizeEvent(self, event) -> None:  # noqa: N802 — Qt API
        super().resizeEvent(event)
        if self._pixmap is not None:
            self._update_preview()
