from __future__ import annotations

from collections.abc import Callable
from typing import NamedTuple

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from urlguard.interface.icons import ShieldLogo
from urlguard.interface.theme import Colors
from urlguard.interface.widgets import build_stat_card


class ScanPageRefs(NamedTuple):
    url_input: QLineEdit
    analyze_btn: QPushButton
    result_area: QVBoxLayout
    recent_layout: QVBoxLayout
    stat_total: QLabel
    stat_threats: QLabel
    stat_safe: QLabel


class HistoryPageRefs(NamedTuple):
    history_layout: QVBoxLayout


class SettingsPageRefs(NamedTuple):
    gsb_key_input: QLineEdit
    vt_key_input: QLineEdit
    save_btn: QPushButton
    status_label: QLabel
    detailed_check: QCheckBox


def build_sidebar(
    on_navigate: Callable[[int], None],
) -> tuple[QWidget, list[QPushButton]]:
    nav_buttons: list[QPushButton] = []
    sidebar = QWidget()
    sidebar.setFixedWidth(220)
    sidebar.setStyleSheet(f"background-color: {Colors.SIDEBAR};")
    layout = QVBoxLayout(sidebar)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(0)

    brand = QWidget()
    brand_layout = QHBoxLayout(brand)
    brand_layout.setContentsMargins(20, 24, 20, 24)
    brand_layout.setSpacing(12)
    brand_layout.addWidget(ShieldLogo(38))
    text_col = QVBoxLayout()
    text_col.setSpacing(0)
    name = QLabel("URLGuard")
    name.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
    name.setStyleSheet(f"color: {Colors.TEXT};")
    text_col.addWidget(name)
    tagline = QLabel("Security Scanner")
    tagline.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 10px;")
    text_col.addWidget(tagline)
    brand_layout.addLayout(text_col)
    brand_layout.addStretch()
    layout.addWidget(brand)

    sep = QFrame()
    sep.setFixedHeight(1)
    sep.setStyleSheet(f"background-color: {Colors.BORDER_MUTED};")
    layout.addWidget(sep)
    layout.addSpacing(16)

    nav_lbl = QLabel("    NAVIGATION")
    nav_lbl.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 10px; font-weight: bold;")
    layout.addWidget(nav_lbl)
    layout.addSpacing(8)

    for text, index in [("Scanner", 0), ("History", 1), ("Settings", 2)]:
        btn = QPushButton(f"    {text}")
        btn.setObjectName("nav_btn")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(lambda checked, i=index: on_navigate(i))
        nav_buttons.append(btn)
        layout.addWidget(btn)

    layout.addStretch()
    footer = QLabel("URLGuard v1.0.0")
    footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
    footer.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 10px; padding: 16px;")
    layout.addWidget(footer)
    return sidebar, nav_buttons


def build_scan_page(on_analyze: Callable[[], None]) -> tuple[QWidget, ScanPageRefs]:
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    content = QWidget()
    content.setStyleSheet("background: transparent;")
    layout = QVBoxLayout(content)
    layout.setContentsMargins(32, 28, 32, 28)
    layout.setSpacing(20)

    stats_row = QHBoxLayout()
    stats_row.setSpacing(16)
    c1, stat_total = build_stat_card("Total Scans", "0", Colors.ACCENT, Colors.ACCENT)
    stats_row.addWidget(c1)
    c2, stat_threats = build_stat_card(
        "Threats Detected",
        "0",
        Colors.DANGER,
        Colors.DANGER,
    )
    stats_row.addWidget(c2)
    c3, stat_safe = build_stat_card("Safety Rate", "0%", Colors.SAFE, Colors.SAFE)
    stats_row.addWidget(c3)
    layout.addLayout(stats_row)
    layout.addSpacing(8)

    title = QLabel("URL Scanner")
    title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
    layout.addWidget(title)
    subtitle = QLabel("Check any URL for phishing indicators and security threats")
    subtitle.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 13px;")
    layout.addWidget(subtitle)
    layout.addSpacing(4)

    input_row = QHBoxLayout()
    input_row.setSpacing(10)
    url_input = QLineEdit()
    url_input.setPlaceholderText("Enter URL to analyze (e.g. https://example.com)")
    url_input.setMinimumHeight(48)
    url_input.returnPressed.connect(on_analyze)
    input_row.addWidget(url_input)

    analyze_btn = QPushButton("Scan")
    analyze_btn.setObjectName("analyze_btn")
    analyze_btn.setCursor(Qt.CursorShape.PointingHandCursor)
    analyze_btn.setMinimumHeight(48)
    analyze_btn.setMinimumWidth(120)
    analyze_btn.clicked.connect(on_analyze)
    input_row.addWidget(analyze_btn)
    layout.addLayout(input_row)

    result_area = QVBoxLayout()
    result_area.setSpacing(10)
    layout.addLayout(result_area)

    recent_section = QWidget()
    recent_wrapper = QVBoxLayout(recent_section)
    recent_wrapper.setContentsMargins(0, 0, 0, 0)
    recent_wrapper.setSpacing(8)
    recent_header = QLabel("Recent Analyses")
    recent_header.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
    recent_header.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
    recent_wrapper.addWidget(recent_header)
    recent_layout = QVBoxLayout()
    recent_layout.setSpacing(6)
    recent_wrapper.addLayout(recent_layout)
    layout.addWidget(recent_section)
    layout.addStretch()
    scroll.setWidget(content)
    return scroll, ScanPageRefs(
        url_input=url_input,
        analyze_btn=analyze_btn,
        result_area=result_area,
        recent_layout=recent_layout,
        stat_total=stat_total,
        stat_threats=stat_threats,
        stat_safe=stat_safe,
    )


def build_history_page(
    on_export: Callable[[], None],
    on_clear: Callable[[], None],
) -> tuple[QWidget, HistoryPageRefs]:
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    content = QWidget()
    content.setStyleSheet("background: transparent;")
    layout = QVBoxLayout(content)
    layout.setContentsMargins(32, 28, 32, 28)
    layout.setSpacing(20)

    title = QLabel("Analysis History")
    title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
    layout.addWidget(title)

    header_row = QHBoxLayout()
    subtitle = QLabel("All past URL analyses")
    subtitle.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
    header_row.addWidget(subtitle, 1)
    export_btn = QPushButton("Export CSV")
    export_btn.setObjectName("action_btn")
    export_btn.setCursor(Qt.CursorShape.PointingHandCursor)
    export_btn.setMinimumHeight(36)
    export_btn.clicked.connect(on_export)
    header_row.addWidget(export_btn)
    clear_btn = QPushButton("Clear All")
    clear_btn.setObjectName("danger_btn")
    clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
    clear_btn.setMinimumHeight(36)
    clear_btn.clicked.connect(on_clear)
    header_row.addWidget(clear_btn)
    layout.addLayout(header_row)

    history_layout = QVBoxLayout()
    history_layout.setSpacing(8)
    layout.addLayout(history_layout)
    layout.addStretch()
    scroll.setWidget(content)
    return scroll, HistoryPageRefs(history_layout=history_layout)


def _build_key_field(label_text: str, parent: QVBoxLayout) -> QLineEdit:
    label = QLabel(label_text)
    label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
    parent.addWidget(label)
    field = QLineEdit()
    field.setPlaceholderText("Paste your API key here...")
    field.setMinimumHeight(44)
    field.setEchoMode(QLineEdit.EchoMode.Password)
    parent.addWidget(field)
    parent.addSpacing(16)
    return field


def build_settings_page(
    on_save: Callable[[], None],
) -> tuple[QWidget, SettingsPageRefs]:
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    content = QWidget()
    content.setStyleSheet("background: transparent;")
    layout = QVBoxLayout(content)
    layout.setContentsMargins(32, 28, 32, 28)
    layout.setSpacing(20)

    title = QLabel("Settings")
    title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
    layout.addWidget(title)
    layout.addSpacing(8)
    detailed_cb = QCheckBox("Default to detailed result view")
    layout.addWidget(detailed_cb)
    layout.addSpacing(8)

    card = QFrame()
    card.setObjectName("settings_card")
    card.setStyleSheet(
        f"#settings_card {{ background-color: {Colors.CARD_BG};"
        f" border: 1px solid {Colors.CARD_BORDER}; border-radius: 12px; }}"
    )
    cl = QVBoxLayout(card)
    cl.setContentsMargins(24, 20, 24, 20)
    cl.setSpacing(8)
    ct = QLabel("Threat Intelligence APIs")
    ct.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
    cl.addWidget(ct)
    ch = QLabel("Optional. Enables checking URLs against known threat databases.")
    ch.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 11px;")
    ch.setWordWrap(True)
    cl.addWidget(ch)
    cl.addSpacing(8)
    gsb_input = _build_key_field("Google Safe Browsing API Key", cl)
    vt_input = _build_key_field("VirusTotal API Key", cl)
    btn_row = QHBoxLayout()
    save_btn = QPushButton("Save Settings")
    save_btn.setObjectName("analyze_btn")
    save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
    save_btn.setMinimumHeight(44)
    save_btn.setMinimumWidth(140)
    save_btn.clicked.connect(on_save)
    btn_row.addWidget(save_btn)
    btn_row.addStretch()
    cl.addLayout(btn_row)
    status_label = QLabel("")
    status_label.setStyleSheet(f"color: {Colors.SAFE};")
    cl.addWidget(status_label)
    layout.addWidget(card)
    layout.addStretch()
    scroll.setWidget(content)
    return scroll, SettingsPageRefs(
        gsb_key_input=gsb_input,
        vt_key_input=vt_input,
        save_btn=save_btn,
        status_label=status_label,
        detailed_check=detailed_cb,
    )
