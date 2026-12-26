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
        rect = QRectF(center_x - arc_size // 2, 10, arc_size, arc_size)

        bg_pen = QPen(QColor(Colors.BORDER_MUTED), 10)
        bg_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(bg_pen)
        painter.drawArc(rect, 225 * 16, -270 * 16)

        if self._score > 0:
            color = RISK_COLORS[self._risk_level]
            span = int(-270 * 16 * self._score / 100)
            glow_color = QColor(color)
            glow_color.setAlpha(40)
            glow_pen = QPen(glow_color, 18)
            glow_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(glow_pen)
            painter.drawArc(rect, 225 * 16, span)

            score_pen = QPen(QColor(color), 10)
            score_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(score_pen)
            painter.drawArc(rect, 225 * 16, span)

        painter.setPen(QColor(Colors.TEXT))
        painter.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        text_rect = QRectF(center_x - arc_size // 2, 20, arc_size, arc_size - 10)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, str(self._score))

        color = RISK_COLORS[self._risk_level]
        painter.setPen(QColor(color))
        painter.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        label_rect = QRectF(0, 10 + arc_size + 8, self.width(), 20)
        painter.drawText(
            label_rect,
            Qt.AlignmentFlag.AlignHCenter,
            self._risk_level.label_en.upper(),
        )
        painter.end()


def build_stat_card(
    label: str,
    value: str,
    color: str,
    top_color: str,
) -> tuple[QFrame, QLabel]:
    card = QFrame()
    uid = f"sc_{label.replace(' ', '_').lower()}"
    card.setObjectName(uid)
    card.setStyleSheet(
        f"#{uid} {{ background-color: {Colors.CARD_BG};"
        f" border: 1px solid {Colors.CARD_BORDER};"
        f" border-top: 3px solid {top_color}; border-radius: 10px; }}"
    )
    layout = QVBoxLayout(card)
    layout.setContentsMargins(18, 14, 18, 14)
    layout.setSpacing(6)
    lbl = QLabel(label)
    lbl.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 11px;")
    layout.addWidget(lbl)
    val = QLabel(value)
    val.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
    val.setStyleSheet(f"color: {color};")
    layout.addWidget(val)
    return card, val


def build_indicator_row(indicator: ThreatIndicator) -> QFrame:
    color = RISK_COLORS[indicator.severity]
    bg = RISK_BG[indicator.severity]
    row = QFrame()
    row.setObjectName("indicator_row")
    row.setStyleSheet(
        f"#indicator_row {{ background-color: {bg};"
        f" border-left: 3px solid {color}; border-radius: 8px; }}"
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


_SIMPLE_MESSAGES: dict[RiskLevel, str] = {
    RiskLevel.LOW: "This URL appears safe. No significant threats were found.",
    RiskLevel.MEDIUM: "This URL has some suspicious characteristics. Be cautious.",
    RiskLevel.HIGH: "This URL shows signs of danger. Avoid entering personal data.",
    RiskLevel.CRITICAL: "This URL is very dangerous. Do not interact with it.",
}


def build_result_card(
    result: AnalysisResult,
    detailed: bool = True,
    on_toggle: Callable[[], None] | None = None,
) -> QFrame:
    level = result.score.risk_level
    color = RISK_COLORS[level]

    card = QFrame()
    card.setObjectName("result_card")
    card.setStyleSheet(
        f"#result_card {{ background-color: {Colors.CARD_BG};"
        f" border: 1px solid {Colors.CARD_BORDER};"
        f" border-top: 3px solid {color}; border-radius: 12px; }}"
    )
    card_layout = QVBoxLayout(card)
    card_layout.setContentsMargins(24, 20, 24, 20)
    card_layout.setSpacing(16)

    top = QHBoxLayout()
    top.setSpacing(24)
    top.addWidget(ScoreGauge(result.score.value, level))

    info = QVBoxLayout()
    info.setSpacing(6)
    host = QLabel(result.url.host)
    host.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
    host.setStyleSheet(f"color: {Colors.TEXT};")
    info.addWidget(host)

    if detailed:
        url_label = QLabel(result.url.raw_url)
        url_label.setFont(QFont("Cascadia Code", 11))
        url_label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
        url_label.setWordWrap(True)
        info.addWidget(url_label)

    time_str = result.analyzed_at.strftime("%b %d, %Y at %H:%M")
    time_lbl = QLabel(time_str)
    time_lbl.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 11px;")
    info.addWidget(time_lbl)
    info.addSpacing(4)

    if detailed:
        n = result.indicator_count
        txt = f"{n} threat{'s' if n != 1 else ''} detected" if n else "No threats detected"
    else:
        txt = _SIMPLE_MESSAGES[level]
    summary = QLabel(txt)
    summary.setWordWrap(True)
    summary.setStyleSheet(f"color: {color}; font-weight: bold;")
    info.addWidget(summary)
    info.addStretch()
    top.addLayout(info, 1)
    card_layout.addLayout(top)

    if on_toggle is not None:
        toggle_btn = QPushButton("Show Details" if not detailed else "Show Summary")
        toggle_btn.setObjectName("action_btn")
        toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        toggle_btn.setMinimumHeight(32)
        toggle_btn.clicked.connect(on_toggle)
        card_layout.addWidget(toggle_btn)

    if detailed and result.indicators:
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


def build_history_row(
    result: AnalysisResult,
    on_delete: Callable[[], None] | None = None,
) -> QFrame:
    level = result.score.risk_level
    color = RISK_COLORS[level]
    bg = RISK_BG[level]

    row = QFrame()
    row.setObjectName("history_row")
    row.setStyleSheet(
        f"#history_row {{ background-color: {Colors.CARD_BG};"
        f" border: 1px solid {Colors.CARD_BORDER}; border-radius: 10px; }}"
    )
    layout = QHBoxLayout(row)
    layout.setContentsMargins(14, 12, 14, 12)
    layout.setSpacing(14)

    score_badge = QLabel(str(result.score.value))
    score_badge.setFixedSize(44, 44)
    score_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
    score_badge.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
    score_badge.setStyleSheet(f"background-color: {bg}; color: {color}; border-radius: 10px;")
    layout.addWidget(score_badge)

    info = QVBoxLayout()
    info.setSpacing(2)
    url_label = QLabel(result.url.raw_url)
    url_label.setFont(QFont("Cascadia Code", 11))
    url_label.setStyleSheet(f"color: {Colors.TEXT};")
    info.addWidget(url_label)

    ic = result.indicator_count
    meta = QLabel(
        f"{ic} indicator{'s' if ic != 1 else ''} \u00b7 {result.analyzed_at.strftime('%H:%M')}"
    )
    meta.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 11px;")
    info.addWidget(meta)
    layout.addLayout(info, 1)

    pill = QLabel(level.label_en.upper())
    pill.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
    pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
    pill.setFixedHeight(26)
    pill.setMinimumWidth(72)
    pill.setStyleSheet(
        f"background-color: {bg}; color: {color}; border-radius: 13px; padding: 0 10px;"
    )
    layout.addWidget(pill)

    if on_delete is not None:
        del_btn = QPushButton("\u00d7")
        del_btn.setObjectName("delete_row_btn")
        del_btn.setFixedSize(28, 28)
        del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        del_btn.setStyleSheet(
            f"color: {Colors.TEXT_MUTED}; background: transparent;"
            " border: none; font-size: 16px; font-weight: bold;"
        )
        del_btn.clicked.connect(on_delete)
        layout.addWidget(del_btn)

    return row


def build_loading_label() -> QLabel:
    label = QLabel("Analyzing URL \u2014 checking indicators...")
    label.setObjectName("loading_indicator")
    label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    label.setStyleSheet(
        f"color: {Colors.ACCENT}; background-color: {Colors.LOADING_BG};"
        f" border: 1px solid {Colors.LOADING_BORDER};"
        " border-radius: 10px; padding: 20px;"
    )
    return label


def build_error_label(message: str) -> QLabel:
    label = QLabel(f"Error: {message}")
    label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    label.setStyleSheet(
        f"color: {Colors.DANGER}; background-color: {Colors.ERROR_BG};"
        f" border: 1px solid {Colors.ERROR_BORDER};"
        " border-radius: 10px; padding: 20px;"
    )
    return label
