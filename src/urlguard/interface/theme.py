from __future__ import annotations

from urlguard.domain import RiskLevel


class Colors:
    BG_PRIMARY = "#0d1117"
    BG_SECONDARY = "#161b22"
    BG_TERTIARY = "#21262d"
    SIDEBAR = "#010409"
    SIDEBAR_HOVER = "#161b22"
    SIDEBAR_ACTIVE = "#1c2128"
    BORDER = "#30363d"
    BORDER_MUTED = "#21262d"
    TEXT = "#e6edf3"
    TEXT_SECONDARY = "#8b949e"
    TEXT_MUTED = "#6e7681"
    ACCENT = "#00d4ff"
    ACCENT_HOVER = "#33ddff"
    ACCENT_SUBTLE = "#0d3040"
    SAFE = "#3fb950"
    WARNING = "#d29922"
    DANGER = "#f85149"
    CRITICAL = "#da3633"
    ERROR_BG = "#2d1215"
    ERROR_BORDER = "#5c2126"
    LOADING_BG = "#0d2535"
    LOADING_BORDER = "#0a4a6b"


RISK_COLORS: dict[RiskLevel, str] = {
    RiskLevel.LOW: Colors.SAFE,
    RiskLevel.MEDIUM: Colors.WARNING,
    RiskLevel.HIGH: Colors.DANGER,
    RiskLevel.CRITICAL: Colors.CRITICAL,
}

RISK_BG: dict[RiskLevel, str] = {
    RiskLevel.LOW: "#0d2818",
    RiskLevel.MEDIUM: "#2a1f06",
    RiskLevel.HIGH: "#2d1215",
    RiskLevel.CRITICAL: "#2d0f0f",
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
            border: 1px solid {c.BORDER};
            border-radius: 8px;
            padding: 10px 14px;
            color: {c.TEXT};
            font-family: "Cascadia Code", "Consolas", monospace;
            font-size: 13px;
            selection-background-color: {c.ACCENT_SUBTLE};
        }}
        QLineEdit:focus {{
            border-color: {c.ACCENT};
        }}
        QLineEdit:disabled {{
            background-color: {c.BG_SECONDARY};
            color: {c.TEXT_MUTED};
        }}
        QPushButton#analyze_btn {{
            background-color: {c.ACCENT};
            color: #000000;
            border: none;
            border-radius: 8px;
            padding: 10px 24px;
            font-weight: bold;
            font-size: 13px;
        }}
        QPushButton#analyze_btn:hover {{
            background-color: {c.ACCENT_HOVER};
        }}
        QPushButton#analyze_btn:disabled {{
            background-color: {c.BG_TERTIARY};
            color: {c.TEXT_MUTED};
        }}
        QPushButton#nav_btn {{
            background-color: transparent;
            border: none;
            border-left: 3px solid transparent;
            border-radius: 0px;
            padding: 12px 20px;
            text-align: left;
            color: {c.TEXT_SECONDARY};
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
            border-radius: 6px;
            padding: 6px 16px;
            font-size: 12px;
        }}
        QPushButton#action_btn:hover {{
            background-color: {c.BORDER};
        }}
        QPushButton#danger_btn {{
            background-color: transparent;
            color: {c.DANGER};
            border: 1px solid {c.DANGER};
            border-radius: 6px;
            padding: 6px 16px;
            font-size: 12px;
        }}
        QPushButton#danger_btn:hover {{
            background-color: {c.ERROR_BG};
        }}
    """
