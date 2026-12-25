from __future__ import annotations

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from urlguard.application import AnalyzeURL, GetAnalysisHistory
from urlguard.domain import (
    AnalysisResult,
    ThreatIndicator,
    URLGuardError,
)
from urlguard.interface.theme import RISK_BG, RISK_COLORS, Colors
from urlguard.interface.widgets import ScoreGauge

_MAX_RECENT = 5


class _AnalysisWorker(QThread):
    finished = Signal(object)
    failed = Signal(str)

    def __init__(self, use_case: AnalyzeURL, raw_url: str) -> None:
        super().__init__()
        self._use_case = use_case
        self._raw_url = raw_url

    def run(self) -> None:
        try:
            result = self._use_case.execute(self._raw_url)
            self.finished.emit(result)
        except URLGuardError as e:
            self.failed.emit(str(e))
        except OSError as e:
            self.failed.emit(f"Storage error: {e}")


class MainWindow(QMainWindow):
    def __init__(
        self,
        use_case: AnalyzeURL,
        history_use_case: GetAnalysisHistory,
    ) -> None:
        super().__init__()
        self._use_case = use_case
        self._history_use_case = history_use_case
        self._worker: _AnalysisWorker | None = None
        self._nav_buttons: list[QPushButton] = []

        self.setWindowTitle("URLGuard")
        self.setMinimumSize(900, 600)

        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_sidebar())

        self._stack = QStackedWidget()
        self._stack.addWidget(self._build_scan_page())
        self._stack.addWidget(self._build_history_page())
        root.addWidget(self._stack, 1)

        self._navigate(0)
        self._refresh_recent()

    # ── Sidebar ──────────────────────────────────────────

    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setFixedWidth(220)
        sidebar.setStyleSheet(f"background-color: {Colors.SIDEBAR};")

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        brand = self._build_brand()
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
            btn.clicked.connect(lambda checked, i=index: self._navigate(i))
            self._nav_buttons.append(btn)
            layout.addWidget(btn)

        layout.addStretch()

        version = QLabel("v1.0.0")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 11px; padding: 16px;")
        layout.addWidget(version)

        return sidebar

    def _build_brand(self) -> QWidget:
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(20, 24, 20, 20)
        layout.setSpacing(12)

        logo = QLabel("U")
        logo.setFixedSize(38, 38)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setStyleSheet(
            f"background-color: {Colors.ACCENT}; color: #000000;"
            " border-radius: 8px; font-size: 18px; font-weight: bold;"
        )
        layout.addWidget(logo)

        text_col = QVBoxLayout()
        text_col.setSpacing(0)
        name = QLabel("URLGuard")
        name.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        name.setStyleSheet(f"color: {Colors.TEXT};")
        text_col.addWidget(name)

        tagline = QLabel("Security Analysis")
        tagline.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 10px;")
        text_col.addWidget(tagline)
        layout.addLayout(text_col)
        layout.addStretch()

        return container

    def _navigate(self, index: int) -> None:
        self._stack.setCurrentIndex(index)
        for i, btn in enumerate(self._nav_buttons):
            is_active = i == index
            btn.setProperty("active", is_active)
            if is_active:
                btn.setStyleSheet(
                    f"background-color: {Colors.SIDEBAR_ACTIVE};"
                    f" color: {Colors.TEXT};"
                    f" border-left: 3px solid {Colors.ACCENT};"
                    " text-align: left; padding: 12px 20px;"
                    " font-weight: bold;"
                )
            else:
                btn.setStyleSheet("")
        if index == 1:
            self._refresh_history()

    # ── Scan Page ────────────────────────────────────────

    def _build_scan_page(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        content.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(20)

        title = QLabel("URL Scanner")
        title.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        layout.addWidget(title)

        subtitle = QLabel("Analyze URLs for phishing indicators and security threats")
        subtitle.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
        layout.addWidget(subtitle)
        layout.addSpacing(4)

        input_row = QHBoxLayout()
        input_row.setSpacing(10)
        self._url_input = QLineEdit()
        self._url_input.setPlaceholderText("Enter URL to analyze...")
        self._url_input.setMinimumHeight(44)
        self._url_input.returnPressed.connect(self._on_analyze)
        input_row.addWidget(self._url_input)

        self._analyze_btn = QPushButton("Scan")
        self._analyze_btn.setObjectName("analyze_btn")
        self._analyze_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._analyze_btn.setMinimumHeight(44)
        self._analyze_btn.setMinimumWidth(100)
        self._analyze_btn.clicked.connect(self._on_analyze)
        input_row.addWidget(self._analyze_btn)
        layout.addLayout(input_row)

        self._result_area = QVBoxLayout()
        self._result_area.setSpacing(10)
        layout.addLayout(self._result_area)

        self._recent_section = QWidget()
        recent_layout = QVBoxLayout(self._recent_section)
        recent_layout.setContentsMargins(0, 0, 0, 0)
        recent_layout.setSpacing(8)
        recent_header = QLabel("Recent Analyses")
        recent_header.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        recent_header.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
        recent_layout.addWidget(recent_header)
        self._recent_layout = QVBoxLayout()
        self._recent_layout.setSpacing(6)
        recent_layout.addLayout(self._recent_layout)
        layout.addWidget(self._recent_section)

        layout.addStretch()
        scroll.setWidget(content)
        return scroll

    # ── Analysis Flow ────────────────────────────────────

    def _on_analyze(self) -> None:
        raw_url = self._url_input.text().strip()
        if not raw_url:
            return
        self._clear_result()
        self._set_loading(True)
        self._worker = _AnalysisWorker(self._use_case, raw_url)
        self._worker.finished.connect(self._on_analysis_done)
        self._worker.failed.connect(self._on_analysis_failed)
        self._worker.start()

    def _on_analysis_done(self, result: object) -> None:
        self._set_loading(False)
        assert isinstance(result, AnalysisResult)
        self._show_result(result)
        self._refresh_recent()
        self._url_input.clear()

    def _on_analysis_failed(self, message: str) -> None:
        self._set_loading(False)
        self._show_error(message)

    def _set_loading(self, loading: bool) -> None:
        self._analyze_btn.setEnabled(not loading)
        self._url_input.setEnabled(not loading)
        if loading:
            self._analyze_btn.setText("Scanning...")
            indicator = QLabel("Analyzing URL — checking network indicators...")
            indicator.setObjectName("loading_indicator")
            indicator.setAlignment(Qt.AlignmentFlag.AlignCenter)
            indicator.setStyleSheet(
                f"color: {Colors.ACCENT};"
                f" background-color: {Colors.LOADING_BG};"
                f" border: 1px solid {Colors.LOADING_BORDER};"
                " border-radius: 8px; padding: 16px;"
            )
            self._result_area.addWidget(indicator)
        else:
            self._analyze_btn.setText("Scan")
            self._clear_result()

    def _show_result(self, result: AnalysisResult) -> None:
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
                card_layout.addWidget(self._build_indicator_row(ind))

        self._result_area.addWidget(card)

    def _build_indicator_row(self, indicator: ThreatIndicator) -> QFrame:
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

    def _show_error(self, message: str) -> None:
        error = QLabel(f"Error: {message}")
        error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        error.setStyleSheet(
            f"color: {Colors.DANGER};"
            f" background-color: {Colors.ERROR_BG};"
            f" border: 1px solid {Colors.ERROR_BORDER};"
            " border-radius: 8px; padding: 16px;"
        )
        self._result_area.addWidget(error)

    def _clear_result(self) -> None:
        while self._result_area.count():
            item = self._result_area.takeAt(0)
            if item is None:
                continue
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    # ── History Page ─────────────────────────────────────

    def _build_history_page(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        content.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(20)

        title = QLabel("Analysis History")
        title.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        layout.addWidget(title)

        subtitle = QLabel("All past URL analyses")
        subtitle.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
        layout.addWidget(subtitle)

        self._history_layout = QVBoxLayout()
        self._history_layout.setSpacing(6)
        layout.addLayout(self._history_layout)
        layout.addStretch()

        scroll.setWidget(content)
        return scroll

    def _refresh_recent(self) -> None:
        self._clear_layout(self._recent_layout)
        history = self._history_use_case.execute()
        if not history:
            empty = QLabel("No analyses yet. Enter a URL above to get started.")
            empty.setStyleSheet(f"color: {Colors.TEXT_MUTED}; padding: 12px;")
            self._recent_layout.addWidget(empty)
            return
        for result in reversed(history[-_MAX_RECENT:]):
            self._recent_layout.addWidget(self._build_history_row(result))

    def _refresh_history(self) -> None:
        self._clear_layout(self._history_layout)
        history = self._history_use_case.execute()
        if not history:
            empty = QLabel("No analyses yet.")
            empty.setStyleSheet(f"color: {Colors.TEXT_MUTED}; padding: 12px;")
            self._history_layout.addWidget(empty)
            return
        for result in reversed(history):
            self._history_layout.addWidget(self._build_history_row(result))

    def _build_history_row(self, result: AnalysisResult) -> QFrame:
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

    @staticmethod
    def _clear_layout(layout: QVBoxLayout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            if item is None:
                continue
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
