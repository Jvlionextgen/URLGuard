from __future__ import annotations

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QCloseEvent, QFont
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
from urlguard.domain import AnalysisResult, URLGuardError
from urlguard.interface.theme import Colors
from urlguard.interface.widgets import build_history_row, build_result_card, build_sidebar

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
        except Exception as e:
            self.failed.emit(f"Unexpected error: {e}")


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

        self.setWindowTitle("URLGuard")
        self.setMinimumSize(900, 600)

        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        sidebar, self._nav_buttons = build_sidebar(self._navigate)
        root.addWidget(sidebar)

        self._stack = QStackedWidget()
        self._stack.addWidget(self._build_scan_page())
        self._stack.addWidget(self._build_history_page())
        root.addWidget(self._stack, 1)

        self._navigate(0)
        self._refresh_recent()

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802
        if self._worker is not None and self._worker.isRunning():
            self._worker.wait(5000)
        event.accept()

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
        if not isinstance(result, AnalysisResult):
            return
        self._result_area.addWidget(build_result_card(result))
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
            indicator = QLabel("Analyzing URL \u2014 checking network indicators...")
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
        try:
            history = self._history_use_case.execute()
        except OSError:
            history = []
        if not history:
            empty = QLabel("No analyses yet. Enter a URL above to get started.")
            empty.setStyleSheet(f"color: {Colors.TEXT_MUTED}; padding: 12px;")
            self._recent_layout.addWidget(empty)
            return
        for result in reversed(history[-_MAX_RECENT:]):
            self._recent_layout.addWidget(build_history_row(result))

    def _refresh_history(self) -> None:
        self._clear_layout(self._history_layout)
        try:
            history = self._history_use_case.execute()
        except OSError:
            history = []
        if not history:
            empty = QLabel("No analyses yet.")
            empty.setStyleSheet(f"color: {Colors.TEXT_MUTED}; padding: 12px;")
            self._history_layout.addWidget(empty)
            return
        for result in reversed(history):
            self._history_layout.addWidget(build_history_row(result))

    @staticmethod
    def _clear_layout(layout: QVBoxLayout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            if item is None:
                continue
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
