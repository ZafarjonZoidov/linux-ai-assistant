"""Ilovaning yagona qorong'i (dark) mavzusi.

Ranglar markazlashtirilgan — keyingi bosqichlarda yorug' mavzu qo'shish oson.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QApplication

ARROW_ICON = (Path(__file__).resolve().parent / "assets" / "arrow_down.svg").as_posix()

# Asosiy palitra
BG = "#10131c"
PANEL = "#171b28"
PANEL_ALT = "#202638"
BORDER = "#292e40"
ACCENT = "#7656d6"
ACCENT_HOVER = "#9274ed"
ACCENT_SOFT = "#a78bfa"
TEXT = "#e8eaf2"
MUTED = "#9299ad"
SUCCESS = "#4ade80"
WARNING = "#fbbf24"
DANGER = "#f87171"

DARK_QSS = f"""
QWidget {{
    background: {BG};
    color: {TEXT};
    font-family: 'DejaVu Sans', 'Noto Sans', sans-serif;
    font-size: 13px;
}}
QMainWindow {{ background: {BG}; }}
/* Label'lar panel fonini to'sib qo'ymasligi uchun shaffof */
QLabel {{ background: transparent; }}

QFrame#sidebar {{
    background: {PANEL};
    border-right: 1px solid {BORDER};
}}
QWidget#recentBox {{ background: transparent; }}
QLabel#logo {{ font-size: 17px; font-weight: bold; color: {ACCENT_SOFT}; }}
QLabel#title {{ font-size: 22px; font-weight: bold; color: {TEXT}; }}
QLabel#subtitle {{ color: {MUTED}; font-size: 12px; }}
QLabel#sectionTitle {{ font-size: 15px; font-weight: bold; color: {TEXT}; }}
QLabel#muted {{ color: {MUTED}; }}
QLabel#bubbleRole {{ color: {ACCENT_SOFT}; font-size: 11px; font-weight: bold; }}
QLabel#bubbleUserRole {{ color: {SUCCESS}; font-size: 11px; font-weight: bold; }}
QLabel#statusOk {{ color: {SUCCESS}; font-size: 11px; }}
QLabel#statusWarn {{ color: {WARNING}; font-size: 11px; }}

QFrame#userBubble {{
    background: {PANEL_ALT};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}
QFrame#assistantBubble {{
    background: {PANEL};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}
QFrame#card {{
    background: {PANEL};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}

QLabel#preview {{
    background: #0c0f16;
    border: 1px dashed {BORDER};
    border-radius: 12px;
    color: {MUTED};
    padding: 8px;
}}

QPushButton {{
    background: {ACCENT};
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 16px;
    font-weight: bold;
}}
QPushButton:hover {{ background: {ACCENT_HOVER}; }}
QPushButton:disabled {{ background: #232838; color: #5c6479; }}

QPushButton#nav {{
    background: transparent;
    color: #c4c9d8;
    text-align: left;
    padding: 9px 12px;
    font-weight: normal;
    border-radius: 8px;
}}
QPushButton#nav:hover {{ background: {PANEL_ALT}; }}
QPushButton#nav:checked {{
    background: {PANEL_ALT};
    color: {ACCENT_SOFT};
    font-weight: bold;
}}

QPushButton#secondary {{ background: {PANEL_ALT}; color: #d5d8e5; }}

QPushButton#recent {{
    background: transparent;
    color: #c4c9d8;
    text-align: left;
    padding: 5px 8px;
    font-size: 11px;
    font-weight: normal;
    border-radius: 6px;
}}
QPushButton#recent:hover {{ background: {PANEL_ALT}; color: {TEXT}; }}

QLineEdit, QComboBox, QPlainTextEdit {{
    background: {PANEL_ALT};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 9px 12px;
    color: {TEXT};
    selection-background-color: {ACCENT};
}}
QLineEdit:focus, QComboBox:focus {{ border: 1px solid {ACCENT}; }}

QComboBox::drop-down {{
    background: transparent;
    border: none;
    width: 26px;
}}
QComboBox::down-arrow {{
    image: url({ARROW_ICON});
    width: 12px;
    height: 12px;
}}
QComboBox QAbstractItemView {{
    background: {PANEL_ALT};
    border: 1px solid {BORDER};
    selection-background-color: {ACCENT};
}}

QScrollArea {{ border: none; background: transparent; }}
QScrollBar:vertical {{
    background: transparent; width: 10px; margin: 0;
}}
QScrollBar::handle:vertical {{
    background: #2f3648; border-radius: 5px; min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{ background: #3d4559; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}

QCheckBox {{
    color: {TEXT};
    spacing: 8px;
    background: transparent;
    padding: 2px 0;
}}
QCheckBox::indicator {{
    width: 16px; height: 16px;
    border-radius: 4px;
    border: 1px solid {BORDER};
    background: {PANEL_ALT};
}}
QCheckBox::indicator:checked {{ background: {ACCENT}; border: 1px solid {ACCENT}; }}

QSplitter::handle {{ background: {BORDER}; width: 1px; }}
"""


def apply_theme(app: QApplication) -> None:
    app.setStyle("Fusion")
    app.setStyleSheet(DARK_QSS)
