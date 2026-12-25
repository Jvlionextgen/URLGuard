from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPaintEvent, QPen
from PySide6.QtWidgets import QWidget

from urlguard.domain import RiskLevel
from urlguard.interface.theme import RISK_COLORS, Colors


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
