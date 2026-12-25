from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPaintEvent,
)
from PySide6.QtWidgets import QWidget

from urlguard.interface.theme import Colors


class ShieldLogo(QWidget):
    def __init__(self, size: int = 38, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedSize(size, size)
        self._size = size

    def paintEvent(self, event: QPaintEvent) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        s = float(self._size)
        m = 2.0
        cx = s / 2.0

        path = QPainterPath()
        path.moveTo(m + 4, m)
        path.lineTo(s - m - 4, m)
        path.quadTo(s - m, m, s - m, m + 4)
        path.lineTo(s - m, s * 0.52)
        path.quadTo(s - m, s * 0.78, cx, s - m)
        path.quadTo(m, s * 0.78, m, s * 0.52)
        path.lineTo(m, m + 4)
        path.quadTo(m, m, m + 4, m)

        grad = QLinearGradient(0, 0, 0, s)
        grad.setColorAt(0.0, QColor(Colors.ACCENT))
        grad.setColorAt(1.0, QColor(Colors.ACCENT_DIM))
        p.setBrush(grad)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawPath(path)

        p.setPen(QColor("#000000"))
        p.setFont(QFont("Segoe UI", int(s * 0.38), QFont.Weight.Bold))
        p.drawText(QRectF(0, -1, s, s), Qt.AlignmentFlag.AlignCenter, "U")
        p.end()
