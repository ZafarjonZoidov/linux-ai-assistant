"""Hali tayyor bo'lmagan bo'limlar uchun toza "placeholder" sahifalar.

Har bir sahifa nima rejalashtirilganini aniq aytadi — foydalanuvchi nima
ishlayotganini va nima hali yo'qligini biladi.
"""

from __future__ import annotations

from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class PlaceholderPage(QWidget):
    """Sarlavha, tavsif va rejalangan imkoniyatlar ro'yxati."""

    def __init__(
        self,
        title: str,
        description: str,
        features: tuple[str, ...],
        phase: str,
        parent=None,
    ) -> None:
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        heading = QLabel(title)
        heading.setObjectName("title")
        layout.addWidget(heading)

        subtitle = QLabel(description)
        subtitle.setWordWrap(True)
        subtitle.setObjectName("muted")
        layout.addWidget(subtitle)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 18, 20, 18)
        card_layout.setSpacing(8)

        phase_label = QLabel(f"🕓  Rejalashtirilgan: {phase}")
        phase_label.setStyleSheet("color: #fbbf24; font-weight: bold;")
        card_layout.addWidget(phase_label)

        for feature in features:
            item = QLabel(f"  •  {feature}")
            item.setWordWrap(True)
            card_layout.addWidget(item)

        card_layout.addSpacing(6)
        note = QLabel(
            "Bu bo'lim hali ishlamaydi. PHASE 1 da faqat poydevor va interfeys "
            "tayyorlanadi — har bir imkoniyat o'z bosqichida qo'shiladi."
        )
        note.setWordWrap(True)
        note.setObjectName("muted")
        card_layout.addWidget(note)

        layout.addWidget(card)
        layout.addStretch(1)


class ScreenVisionPage(PlaceholderPage):
    def __init__(self, parent=None) -> None:
        super().__init__(
            "Screen Vision",
            "Ekranda nima bo'layotganini tushunish va tushuntirish.",
            (
                "Ekran skrinshotini olish va oldindan ko'rish",
                "OCR orqali matnni ajratib olish",
                "Vision modelga rasm yuborib tahlil qilish",
                "Vizual yo'naltirish (kadrga annotatsiya)",
            ),
            "PHASE 4 — Screen Vision",
            parent,
        )


class ControlPage(PlaceholderPage):
    def __init__(self, parent=None) -> None:
        super().__init__(
            "Computer Control",
            "Sichqoncha, klaviatura, oyna va terminalni boshqarish.",
            (
                "Sichqoncha harakati va bosishlar",
                "Matn terish va klaviatura shortcutlari",
                "Dastur ishga tushirish va oynalarni boshqarish",
                "Har bir amal uchun foydalanuvchi tasdiqlashi",
            ),
            "PHASE 5 — Computer Control",
            parent,
        )


class AgentsPage(PlaceholderPage):
    def __init__(self, parent=None) -> None:
        super().__init__(
            "AI Agents",
            "Ko'p qadamli vazifalarni rejalashtirish va bajarish.",
            (
                "Vazifani qadamlarga bo'lish",
                "Vositalarni xavfsiz bajarish",
                "Jarayon holatini ko'rsatish",
                "Xatodan tiklash va tasdiqlash oqimi",
            ),
            "PHASE 7 — AI Agents",
            parent,
        )


class MemoryPage(PlaceholderPage):
    def __init__(self, parent=None) -> None:
        super().__init__(
            "Memory",
            "Suhbatlar tarixi, foydalanuvchi afzalliklari va vazifalar tarixi.",
            (
                "SQLite bazasida suhbatlarni saqlash",
                "Eski suhbatni davom ettirish",
                "Saqlangan suhbatlarni ko'rish va o'chirish",
                "Maxfiy ma'lumotlarni saqlamaslik",
            ),
            "PHASE 3 — Memory",
            parent,
        )


class AutomationPage(PlaceholderPage):
    def __init__(self, parent=None) -> None:
        super().__init__(
            "Automation",
            "Takrorlanuvchi ish stoli vazifalarini avtomatlashtirish.",
            (
                "Tasdiqlangan skriptlarni saqlash",
                "Jadval bo'yicha ishga tushirish",
                "Vazifa tarixini ko'rish",
                "Xavfli buyruqlarni bloklash",
            ),
            "PHASE 7 — AI Agents (keyinroq)",
            parent,
        )
