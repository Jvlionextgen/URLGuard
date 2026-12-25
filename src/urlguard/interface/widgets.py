from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPaintEvent, QPen
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from urlguard.domain import AnalysisResult, RiskLevel, ThreatIndicator
from urlguard.interface.theme import RISK_BG, RISK_COLORS, Colors


class ScoreGauge(QWidget):
    def __init__(
        self,
        score: int,
        risk_level: RiskLevel,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._score = score
        self._risk_level = risk_level
        self.setFixedSize(160, 180)

    def paintEvent(self, event: QPaintEvent) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        center_x = self.width() // 2
        arc_size = 120
        arc_x = center_x - arc_size // 2
        arc_y = 10
        rect = QRectF(arc_x, arc_y, arc_size, arc_size)

        bg_pen = QPen(QColor(Colors.BORDER), 10)
        bg_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(bg_pen)
        painter.drawArc(rect, 225 * 16, -270 * 16)

        if self._score > 0:
            color = RISK_COLORS[self._risk_level]
            score_pen = QPen(QColor(color), 10)
            score_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(score_pen)
            span = int(-270 * 16 * self._score / 100)
            painter.drawArc(rect, 225 * 16, span)

        painter.setPen(QColor(Colors.TEXT))
        number_font = QFont("Segoe UI", 28, QFont.Weight.Bold)
        painter.setFont(number_font)
        text_rect = QRectF(arc_x, arc_y + 10, arc_size, arc_size - 10)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, str(self._score))

        color = RISK_COLORS[self._risk_level]
        painter.setPen(QColor(color))
        label_font = QFont("Segoe UI", 10, QFont.Weight.Bold)
        painter.setFont(label_font)
        label_rect = QRectF(0, arc_y + arc_size + 8, self.width(), 20)
        painter.drawText(
            label_rect,
            Qt.AlignmentFlag.AlignHCenter,
            self._risk_level.label_en.upper(),
        )

        painter.end()


def build_indicator_row(indicator: ThreatIndicator) -> QFrame:
    color = RISK_COLORS[indicator.severity]
    bg = RISK_BG[indicator.severity]

    row = QFrame()
    row.setObjectName("indicator_row")
    row.setStyleSheet(
        f"#indicator_row {{ background-color: {bg};"
        f" border-left: 3px solid {color};"
        " border-radius: 6px; }}"
    )
    layout = QHBoxLayout(row)
    layout.setContentsMargins(14, 10, 14, 10)

    desc = QLabel(indicator.description)
    desc.setStyleSheet(f"color: {Colors.TEXT};")
    desc.setWordWrap(True)
    layout.addWidget(desc, 1)

    weight = QLabel(f"+{indicator.weight}")
    weight.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
    weight.setStyleSheet(f"color: {color};")
    weight.setFixedWidth(40)
    weight.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    layout.addWidget(weight)

    return row


def build_result_card(result: AnalysisResult) -> QFrame:
    level = result.score.risk_level
    color = RISK_COLORS[level]

    card = QFrame()
    card.setObjectName("result_card")
    card.setStyleSheet(
        f"#result_card {{ background-color: {Colors.BG_SECONDARY};"
        f" border: 1px solid {Colors.BORDER};"
        " border-radius: 12px; }}"
    )
    card_layout = QVBoxLayout(card)
    card_layout.setContentsMargins(24, 20, 24, 20)
    card_layout.setSpacing(16)

    top = QHBoxLayout()
    top.setSpacing(24)

    gauge = ScoreGauge(result.score.value, level)
    top.addWidget(gauge)

    details = QVBoxLayout()
    details.setSpacing(6)

    host = QLabel(result.url.host)
    host.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
    host.setStyleSheet(f"color: {Colors.TEXT};")
    details.addWidget(host)

    url_label = QLabel(result.url.raw_url)
    url_label.setFont(QFont("Cascadia Code", 11))
    url_label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
    url_label.setWordWrap(True)
    details.addWidget(url_label)

    time_str = result.analyzed_at.strftime("%b %d, %Y at %H:%M")
    time_label = QLabel(time_str)
    time_label.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 11px;")
    details.addWidget(time_label)

    details.addSpacing(4)

    if result.indicators:
        n = result.indicator_count
        count_text = f"{n} threat{'s' if n != 1 else ''} detected"
    else:
        count_text = "No threats detected"
    count_label = QLabel(count_text)
    count_label.setStyleSheet(f"color: {color}; font-weight: bold;")
    details.addWidget(count_label)
    details.addStretch()

    top.addLayout(details, 1)
    card_layout.addLayout(top)

    if result.indicators:
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background-color: {Colors.BORDER_MUTED};")
        card_layout.addWidget(sep)

        ind_header = QLabel(f"Threat Indicators ({result.indicator_count})")
        ind_header.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        ind_header.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
        card_layout.addWidget(ind_header)

        for ind in result.indicators:
            card_layout.addWidget(build_indicator_row(ind))

    return card


def build_history_row(result: AnalysisResult) -> QFrame:
    level = result.score.risk_level
    color = RISK_COLORS[level]
    bg = RISK_BG[level]

    row = QFrame()
    row.setObjectName("history_row")
    row.setStyleSheet(
        f"#history_row {{ background-color: {Colors.BG_SECONDARY};"
        f" border: 1px solid {Colors.BORDER_MUTED};"
        " border-radius: 8px; }}"
    )
    layout = QHBoxLayout(row)
    layout.setContentsMargins(14, 10, 14, 10)
    layout.setSpacing(14)

    score_badge = QLabel(str(result.score.value))
    score_badge.setFixedSize(40, 40)
    score_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
    score_badge.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
    score_badge.setStyleSheet(f"background-color: {bg}; color: {color}; border-radius: 8px;")
    layout.addWidget(score_badge)

    info = QVBoxLayout()
    info.setSpacing(2)
    url_label = QLabel(result.url.raw_url)
    url_label.setFont(QFont("Cascadia Code", 11))
    url_label.setStyleSheet(f"color: {Colors.TEXT};")
    info.addWidget(url_label)

    indicator_count = result.indicator_count
    meta_parts = [
        f"{indicator_count} indicator{'s' if indicator_count != 1 else ''}",
        result.analyzed_at.strftime("%H:%M"),
    ]
    meta = QLabel(" · ".join(meta_parts))
    meta.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 11px;")
    info.addWidget(meta)
    layout.addLayout(info, 1)

    badge = QLabel(level.label_en)
    badge.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
    badge.setStyleSheet(f"color: {color};")
    badge.setFixedWidth(80)
    badge.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    layout.addWidget(badge)

    return row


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
    brand_layout.setContentsMargins(20, 24, 20, 20)
    brand_layout.setSpacing(12)

    logo = QLabel("U")
    logo.setFixedSize(38, 38)
    logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
    logo.setStyleSheet(
        f"background-color: {Colors.ACCENT}; color: #000000;"
        " border-radius: 8px; font-size: 18px; font-weight: bold;"
    )
    brand_layout.addWidget(logo)

    text_col = QVBoxLayout()
    text_col.setSpacing(0)
    name = QLabel("URLGuard")
    name.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
    name.setStyleSheet(f"color: {Colors.TEXT};")
    text_col.addWidget(name)
    tagline = QLabel("Security Analysis")
    tagline.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 10px;")
    text_col.addWidget(tagline)
    brand_layout.addLayout(text_col)
    brand_layout.addStretch()

    layout.addWidget(brand)

    sep = QFrame()
    sep.setFixedHeight(1)
    sep.setStyleSheet(f"background-color: {Colors.BORDER_MUTED};")
    layout.addWidget(sep)
    layout.addSpacing(12)

    for text, index in [("Scanner", 0), ("History", 1)]:
        btn = QPushButton(f"    {text}")
        btn.setObjectName("nav_btn")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(lambda checked, i=index: on_navigate(i))
        nav_buttons.append(btn)
        layout.addWidget(btn)

    layout.addStretch()

    version = QLabel("v1.0.0")
    version.setAlignment(Qt.AlignmentFlag.AlignCenter)
    version.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 11px; padding: 16px;")
    layout.addWidget(version)

    return sidebar, nav_buttons
