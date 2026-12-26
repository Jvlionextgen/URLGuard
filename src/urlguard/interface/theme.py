from __future__ import annotations

from urlguard.domain import RiskLevel


class Colors:
    BG_PRIMARY = "#0b1120"
    BG_SECONDARY = "#111a2e"
    BG_TERTIARY = "#182238"
    BG_ELEVATED = "#1e2a42"
    SIDEBAR = "#070c18"
    SIDEBAR_HOVER = "#0e1626"
    SIDEBAR_ACTIVE = "#111e34"
    BORDER = "#1a2a42"
    BORDER_MUTED = "#12203a"
    BORDER_BRIGHT = "#243752"
    TEXT = "#e2e8f0"
    TEXT_SECONDARY = "#8896a8"
    TEXT_MUTED = "#576778"
    ACCENT = "#00d4ff"
    ACCENT_HOVER = "#33ddff"
    ACCENT_DIM = "#0099bb"
    ACCENT_SUBTLE = "#0a2535"
    SAFE = "#22c55e"
    WARNING = "#f59e0b"
    DANGER = "#ef4444"
    CRITICAL = "#dc2626"
    ERROR_BG = "#190808"
    ERROR_BORDER = "#3b1515"
    LOADING_BG = "#081828"
    LOADING_BORDER = "#0a3050"
    CARD_BG = "#0d1525"
    CARD_BORDER = "#162035"


RISK_COLORS: dict[RiskLevel, str] = {
    RiskLevel.LOW: Colors.SAFE,
    RiskLevel.MEDIUM: Colors.WARNING,
    RiskLevel.HIGH: Colors.DANGER,
    RiskLevel.CRITICAL: Colors.CRITICAL,
}

RISK_BG: dict[RiskLevel, str] = {
    RiskLevel.LOW: "#081a0d",
    RiskLevel.MEDIUM: "#1a1200",
    RiskLevel.HIGH: "#1a0808",
    RiskLevel.CRITICAL: "#1a0505",
}


def build_stylesheet() -> str:
    c = Colors
    return f"""
        QMainWindow, QWidget#central {{
            background-color: {c.BG_PRIMARY};
        }}
        QWidget {{
            color: {c.TEXT};
            font-family: "Segoe UI", "SF Pro Display", sans-serif;
            font-size: 13px;
        }}
        QLineEdit {{
            background-color: {c.BG_TERTIARY};
            border: 2px solid {c.BORDER};
            border-radius: 10px;
            padding: 12px 16px;
            color: {c.TEXT};
            font-family: "Cascadia Code", "Consolas", monospace;
            font-size: 13px;
            selection-background-color: {c.ACCENT_SUBTLE};
        }}
        QLineEdit:focus {{
            border-color: {c.ACCENT};
            background-color: {c.BG_ELEVATED};
        }}
        QLineEdit:disabled {{
            background-color: {c.BG_SECONDARY};
            color: {c.TEXT_MUTED};
        }}
        QPushButton#analyze_btn {{
            background-color: {c.ACCENT};
            color: #000000;
            border: 2px solid transparent;
            border-radius: 10px;
            padding: 12px 32px;
            font-weight: bold;
            font-size: 14px;
        }}
        QPushButton#analyze_btn:hover {{
            background-color: {c.ACCENT_HOVER};
        }}
        QPushButton#analyze_btn:disabled {{
            background-color: {c.BG_TERTIARY};
            color: {c.TEXT_MUTED};
            border-color: transparent;
        }}
        QPushButton#nav_btn {{
            background-color: transparent;
            border: none;
            border-left: 3px solid transparent;
            border-radius: 0px;
            padding: 14px 24px;
            text-align: left;
            color: {c.TEXT_MUTED};
            font-size: 13px;
        }}
        QPushButton#nav_btn:hover {{
            background-color: {c.SIDEBAR_HOVER};
            color: {c.TEXT};
        }}
        QScrollArea {{
            border: none;
            background: transparent;
        }}
        QScrollBar:vertical {{
            background-color: transparent;
            width: 6px;
            margin: 0;
        }}
        QScrollBar::handle:vertical {{
            background-color: {c.BORDER};
            border-radius: 3px;
            min-height: 30px;
        }}
        QScrollBar::handle:vertical:hover {{
            background-color: {c.TEXT_MUTED};
        }}
        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {{
            height: 0;
        }}
        QScrollBar::add-page:vertical,
        QScrollBar::sub-page:vertical {{
            background: none;
        }}
        QPushButton#action_btn {{
            background-color: {c.BG_TERTIARY};
            color: {c.TEXT};
            border: 1px solid {c.BORDER};
            border-radius: 8px;
            padding: 8px 20px;
            font-size: 12px;
        }}
        QPushButton#action_btn:hover {{
            background-color: {c.BG_ELEVATED};
            border-color: {c.BORDER_BRIGHT};
        }}
        QPushButton#danger_btn {{
            background-color: transparent;
            color: {c.DANGER};
            border: 1px solid {c.DANGER};
            border-radius: 8px;
            padding: 8px 20px;
            font-size: 12px;
        }}
        QPushButton#danger_btn:hover {{
            background-color: {c.ERROR_BG};
        }}
        QComboBox {{
            background-color: {c.BG_TERTIARY};
            border: 2px solid {c.BORDER};
            border-radius: 10px;
            padding: 8px 16px;
            color: {c.TEXT};
            font-size: 13px;
        }}
        QComboBox:focus {{
            border-color: {c.ACCENT};
        }}
        QComboBox::drop-down {{
            border: none;
            padding-right: 10px;
        }}
        QComboBox QAbstractItemView {{
            background-color: {c.BG_TERTIARY};
            border: 1px solid {c.BORDER};
            color: {c.TEXT};
            selection-background-color: {c.ACCENT_SUBTLE};
        }}
        QToolTip {{
            background-color: {c.BG_ELEVATED};
            color: {c.TEXT};
            border: 1px solid {c.BORDER};
            border-radius: 4px;
            padding: 6px 10px;
        }}
        QCheckBox {{
            color: {c.TEXT_SECONDARY};
            spacing: 8px;
        }}
        QCheckBox::indicator {{
            width: 18px; height: 18px;
            border: 2px solid {c.BORDER};
            border-radius: 4px;
            background-color: {c.BG_TERTIARY};
        }}
        QCheckBox::indicator:checked {{
            background-color: {c.ACCENT};
            border-color: {c.ACCENT};
        }}
        QStatusBar {{
            background-color: {c.BG_SECONDARY};
            color: {c.ACCENT};
            font-size: 12px;
            padding: 4px 12px;
        }}
    """
