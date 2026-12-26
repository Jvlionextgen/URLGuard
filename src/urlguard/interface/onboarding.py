from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)

from urlguard.interface.icons import ShieldLogo
from urlguard.interface.theme import Colors


class OnboardingDialog(QDialog):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("URLGuard")
        self.setFixedSize(480, 520)
        self.setStyleSheet(f"background-color: {Colors.BG_PRIMARY}; color: {Colors.TEXT};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 36, 40, 36)
        layout.setSpacing(12)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        logo = ShieldLogo(56)
        layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(8)

        title = QLabel("Welcome to URLGuard")
        title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        desc = QLabel(
            "URLGuard analyzes URLs and detects phishing indicators,\n"
            "suspicious patterns, and security threats to keep you safe."
        )
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 13px;")
        desc.setWordWrap(True)
        layout.addWidget(desc)
        layout.addSpacing(16)

        hint = QLabel("For enhanced protection, add API keys (optional):")
        hint.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 12px;")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(hint)
        layout.addSpacing(4)

        gsb_lbl = QLabel("Google Safe Browsing API Key")
        gsb_lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        layout.addWidget(gsb_lbl)
        self._gsb = QLineEdit()
        self._gsb.setPlaceholderText("Paste your API key here...")
        self._gsb.setMinimumHeight(40)
        self._gsb.setEchoMode(QLineEdit.EchoMode.Password)
        self._gsb.setStyleSheet(
            f"background-color: {Colors.BG_TERTIARY}; border: 1px solid {Colors.BORDER};"
            f" border-radius: 8px; padding: 8px 12px; color: {Colors.TEXT};"
        )
        layout.addWidget(self._gsb)

        vt_lbl = QLabel("VirusTotal API Key")
        vt_lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        layout.addWidget(vt_lbl)
        self._vt = QLineEdit()
        self._vt.setPlaceholderText("Paste your API key here...")
        self._vt.setMinimumHeight(40)
        self._vt.setEchoMode(QLineEdit.EchoMode.Password)
        self._vt.setStyleSheet(
            f"background-color: {Colors.BG_TERTIARY}; border: 1px solid {Colors.BORDER};"
            f" border-radius: 8px; padding: 8px 12px; color: {Colors.TEXT};"
        )
        layout.addWidget(self._vt)
        layout.addSpacing(20)

        btn = QPushButton("Get Started")
        btn.setMinimumHeight(44)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet(
            f"background-color: {Colors.ACCENT}; color: #000000;"
            " border-radius: 10px; font-weight: bold; font-size: 14px;"
        )
        btn.clicked.connect(self.accept)
        layout.addWidget(btn)

    def api_keys(self) -> tuple[str, str]:
        return self._gsb.text().strip(), self._vt.text().strip()
