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
    QVBoxLayout,
    QWidget,
)

from urlguard.application import AnalyzeURL, GetAnalysisHistory
from urlguard.domain import (
    AnalysisResult,
    RiskLevel,
    URLGuardError,
)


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


_RISK_COLORS = {
    RiskLevel.LOW: "#22c55e",
    RiskLevel.MEDIUM: "#f59e0b",
    RiskLevel.HIGH: "#ef4444",
    RiskLevel.CRITICAL: "#dc2626",
}


class MainWindow(QMainWindow):
    def __init__(
        self,
        use_case: AnalyzeURL,
        history_use_case: GetAnalysisHistory,
    ) -> None:
        super().__init__()
        self._use_case = use_case
        self._history_use_case = history_use_case

        self.setWindowTitle("URLGuard")
        self.setMinimumSize(700, 500)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        layout.addLayout(self._build_header())
        layout.addLayout(self._build_input_row())

        self._result_area = QVBoxLayout()
        layout.addLayout(self._result_area)

        layout.addWidget(self._build_separator())
        layout.addWidget(self._build_history_label())

        self._history_scroll = self._build_history_scroll()
        layout.addWidget(self._history_scroll)

        self._refresh_history()

    def _build_header(self) -> QVBoxLayout:
        layout = QVBoxLayout()
        title = QLabel("URLGuard")
        title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        layout.addWidget(title)

        subtitle = QLabel("Analyze URLs for phishing indicators")
        subtitle.setStyleSheet("color: #6b7280;")
        layout.addWidget(subtitle)
        return layout

    def _build_input_row(self) -> QHBoxLayout:
        layout = QHBoxLayout()

        self._url_input = QLineEdit()
        self._url_input.setPlaceholderText("https://example.com")
        self._url_input.setMinimumHeight(40)
        self._url_input.setFont(QFont("Consolas", 11))
        self._url_input.returnPressed.connect(self._on_analyze)
        layout.addWidget(self._url_input)

        self._analyze_btn = QPushButton("Analyze")
        self._analyze_btn.setMinimumHeight(40)
        self._analyze_btn.setMinimumWidth(100)
        self._analyze_btn.setStyleSheet(
            "QPushButton { background-color: #3b82f6; color: white; border: none;"
            " border-radius: 6px; font-weight: bold; font-size: 13px; }"
            "QPushButton:hover { background-color: #2563eb; }"
        )
        self._analyze_btn.clicked.connect(self._on_analyze)
        layout.addWidget(self._analyze_btn)

        return layout

    def _build_separator(self) -> QFrame:
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("color: #e5e7eb;")
        return line

    def _build_history_label(self) -> QLabel:
        label = QLabel("History")
        label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        return label

    def _build_history_scroll(self) -> QScrollArea:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        container = QWidget()
        self._history_layout = QVBoxLayout(container)
        self._history_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll.setWidget(container)
        return scroll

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
        self._refresh_history()
        self._url_input.clear()

    def _on_analysis_failed(self, message: str) -> None:
        self._set_loading(False)
        self._show_error(message)

    def _set_loading(self, loading: bool) -> None:
        self._analyze_btn.setEnabled(not loading)
        self._url_input.setEnabled(not loading)
        if loading:
            self._analyze_btn.setText("Analyzing...")
            loading_label = QLabel("Analyzing URL... (checking network)")
            loading_label.setObjectName("loading_indicator")
            loading_label.setStyleSheet(
                "color: #3b82f6; background-color: #eff6ff; border: 1px solid #bfdbfe;"
                " border-radius: 6px; padding: 12px;"
            )
            loading_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._result_area.addWidget(loading_label)
        else:
            self._analyze_btn.setText("Analyze")
            self._clear_result()

    def _show_result(self, result: AnalysisResult) -> None:
        card = QFrame()
        card.setStyleSheet(
            "QFrame { background-color: #f9fafb; border: 1px solid #e5e7eb;"
            " border-radius: 8px; padding: 16px; }"
        )
        card_layout = QVBoxLayout(card)

        level = result.score.risk_level
        color = _RISK_COLORS[level]

        header = QHBoxLayout()
        score_label = QLabel(f"Score: {result.score.value}/100")
        score_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        score_label.setStyleSheet(f"color: {color};")
        header.addWidget(score_label)

        risk_badge = QLabel(f"  {level.label_en}  ")
        risk_badge.setStyleSheet(
            f"background-color: {color}; color: white; border-radius: 4px;"
            " padding: 4px 12px; font-weight: bold;"
        )
        risk_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.addWidget(risk_badge)
        header.addStretch()

        card_layout.addLayout(header)

        url_label = QLabel(result.url.raw_url)
        url_label.setFont(QFont("Consolas", 10))
        url_label.setStyleSheet("color: #374151;")
        url_label.setWordWrap(True)
        card_layout.addWidget(url_label)

        if result.indicators:
            indicators_title = QLabel(f"Indicators ({result.indicator_count}):")
            indicators_title.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            indicators_title.setStyleSheet("color: #374151; margin-top: 8px;")
            card_layout.addWidget(indicators_title)

            for ind in result.indicators:
                ind_color = _RISK_COLORS[ind.severity]
                ind_label = QLabel(f"  \u2022 {ind.description} (weight: {ind.weight})")
                ind_label.setStyleSheet(f"color: {ind_color};")
                card_layout.addWidget(ind_label)

        self._result_area.addWidget(card)

    def _show_error(self, message: str) -> None:
        error_label = QLabel(f"Error: {message}")
        error_label.setStyleSheet(
            "color: #dc2626; background-color: #fef2f2; border: 1px solid #fecaca;"
            " border-radius: 6px; padding: 12px;"
        )
        self._result_area.addWidget(error_label)

    def _clear_result(self) -> None:
        while self._result_area.count():
            item = self._result_area.takeAt(0)
            if item is None:
                continue
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def _refresh_history(self) -> None:
        while self._history_layout.count():
            item = self._history_layout.takeAt(0)
            if item is None:
                continue
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        history = self._history_use_case.execute()
        if not history:
            empty = QLabel("No analyses yet.")
            empty.setStyleSheet("color: #9ca3af; padding: 12px;")
            self._history_layout.addWidget(empty)
            return

        for result in reversed(history):
            self._history_layout.addWidget(self._build_history_row(result))

    def _build_history_row(self, result: AnalysisResult) -> QFrame:
        row = QFrame()
        row.setStyleSheet(
            "QFrame { border: 1px solid #e5e7eb; border-radius: 6px;"
            " padding: 8px; margin-bottom: 4px; }"
        )
        row_layout = QHBoxLayout(row)

        level = result.score.risk_level
        color = _RISK_COLORS[level]

        dot = QLabel("\u25cf")
        dot.setStyleSheet(f"color: {color}; font-size: 16px;")
        dot.setFixedWidth(20)
        row_layout.addWidget(dot)

        url_label = QLabel(result.url.raw_url)
        url_label.setFont(QFont("Consolas", 10))
        url_label.setStyleSheet("color: #374151;")
        row_layout.addWidget(url_label, 1)

        score_label = QLabel(f"{result.score.value}")
        score_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        score_label.setStyleSheet(f"color: {color};")
        score_label.setFixedWidth(40)
        score_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        row_layout.addWidget(score_label)

        time_label = QLabel(result.analyzed_at.strftime("%H:%M"))
        time_label.setStyleSheet("color: #9ca3af;")
        time_label.setFixedWidth(50)
        time_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        row_layout.addWidget(time_label)

        return row
