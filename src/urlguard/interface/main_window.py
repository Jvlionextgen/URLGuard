from __future__ import annotations

import contextlib

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from urlguard.application import (
    AnalyzeURL,
    ClearHistory,
    DeleteAnalysis,
    ExportHistoryCSV,
    GetAnalysisHistory,
)
from urlguard.domain import AnalysisResult, SettingsRepository, URLGuardError
from urlguard.interface.page_builders import (
    build_history_page,
    build_scan_page,
    build_settings_page,
    build_sidebar,
)
from urlguard.interface.theme import Colors
from urlguard.interface.widgets import build_history_row, build_result_card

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
        clear_history_use_case: ClearHistory,
        delete_analysis_use_case: DeleteAnalysis,
        export_csv_use_case: ExportHistoryCSV,
        settings_repository: SettingsRepository | None = None,
    ) -> None:
        super().__init__()
        self._use_case = use_case
        self._history_use_case = history_use_case
        self._clear_history_use_case = clear_history_use_case
        self._delete_analysis_use_case = delete_analysis_use_case
        self._export_csv_use_case = export_csv_use_case
        self._settings_repo = settings_repository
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

        scan_page, scan_refs = build_scan_page(self._on_analyze)
        self._url_input = scan_refs.url_input
        self._analyze_btn = scan_refs.analyze_btn
        self._result_area = scan_refs.result_area
        self._recent_layout = scan_refs.recent_layout

        self._stack = QStackedWidget()
        self._stack.addWidget(scan_page)
        history_page, history_refs = build_history_page(
            on_export=self._on_export_csv,
            on_clear=self._on_clear_history,
        )
        self._history_layout = history_refs.history_layout
        self._stack.addWidget(history_page)

        settings_page, settings_refs = build_settings_page(
            on_save=self._on_save_settings,
        )
        self._gsb_key_input = settings_refs.gsb_key_input
        self._vt_key_input = settings_refs.vt_key_input
        self._settings_status = settings_refs.status_label
        self._stack.addWidget(settings_page)
        root.addWidget(self._stack, 1)

        self._navigate(0)
        self._load_settings()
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
            btn.setStyleSheet(
                f"background-color: {Colors.SIDEBAR_ACTIVE}; color: {Colors.TEXT};"
                f" border-left: 3px solid {Colors.ACCENT};"
                " text-align: left; padding: 12px 20px; font-weight: bold;"
                if is_active
                else ""
            )
        if index == 1:
            self._refresh_history()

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

    def _load_settings(self) -> None:
        if self._settings_repo is None:
            return
        gsb = self._settings_repo.get("gsb_api_key") or ""
        vt = self._settings_repo.get("vt_api_key") or ""
        self._gsb_key_input.setText(gsb)
        self._vt_key_input.setText(vt)

    def _on_save_settings(self) -> None:
        if self._settings_repo is None:
            return
        keys = {"gsb_api_key": self._gsb_key_input, "vt_api_key": self._vt_key_input}
        with contextlib.suppress(OSError):
            for key, field in keys.items():
                val = field.text().strip()
                self._settings_repo.set(key, val) if val else self._settings_repo.delete(key)
        self._settings_status.setText("Settings saved!")

    def _on_clear_history(self) -> None:
        reply = QMessageBox.question(
            self,
            "Clear History",
            "Delete all analysis history? This cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        with contextlib.suppress(OSError):
            self._clear_history_use_case.execute()
        self._refresh_history()
        self._refresh_recent()

    def _on_export_csv(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export History",
            "urlguard_history.csv",
            "CSV Files (*.csv)",
        )
        if not path:
            return
        try:
            csv_data = self._export_csv_use_case.execute()
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(csv_data)
        except OSError:
            QMessageBox.warning(self, "Export Failed", "Could not write file.")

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
            ts = result.analyzed_at

            def on_delete(_checked: bool = False, t: object = ts) -> None:
                self._on_delete_entry(t)

            self._history_layout.addWidget(build_history_row(result, on_delete=on_delete))

    def _on_delete_entry(self, analyzed_at: object) -> None:
        from datetime import datetime as _dt

        if isinstance(analyzed_at, _dt):
            with contextlib.suppress(OSError):
                self._delete_analysis_use_case.execute(analyzed_at)
            self._refresh_history()
            self._refresh_recent()

    @staticmethod
    def _clear_layout(layout: QVBoxLayout) -> None:
        while (item := layout.takeAt(0)) is not None:
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
