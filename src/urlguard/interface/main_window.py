from __future__ import annotations

import contextlib

from PySide6.QtCore import QThread, Signal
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
from urlguard.domain import AnalysisResult, RiskLevel, SettingsRepository, URLGuardError
from urlguard.infrastructure import is_online
from urlguard.interface.i18n import get_language, tr
from urlguard.interface.page_builders import (
    build_history_page,
    build_scan_page,
    build_settings_page,
    build_sidebar,
)
from urlguard.interface.theme import Colors
from urlguard.interface.widgets import (
    build_error_label,
    build_history_row,
    build_loading_label,
    build_result_card,
)

_MAX_RECENT = 5
_NAV_ACTIVE = (
    f"background-color: {Colors.SIDEBAR_ACTIVE}; color: {Colors.TEXT};"
    f" border-left: 3px solid {Colors.ACCENT}; padding: 14px 24px; font-weight: bold;"
)


class _AnalysisWorker(QThread):
    finished = Signal(object)
    failed = Signal(str)

    def __init__(self, use_case: AnalyzeURL, raw_url: str) -> None:
        super().__init__()
        self._use_case = use_case
        self._raw_url = raw_url
        self.was_online = True

    def run(self) -> None:
        try:
            self.was_online = is_online()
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
        self._last_result: AnalysisResult | None = None
        self._detailed_mode = False
        self.setWindowTitle("URLGuard")
        self.setMinimumSize(960, 640)
        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        sidebar, self._nav_buttons = build_sidebar(self._navigate)
        root.addWidget(sidebar)

        scan_page, self._scan = build_scan_page(self._on_analyze)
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
        self._detailed_check = settings_refs.detailed_check
        self._settings_status = settings_refs.status_label
        self._lang_combo = settings_refs.language_combo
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
            btn.setProperty("active", i == index)
            btn.setStyleSheet(_NAV_ACTIVE if i == index else "")
        if index == 1:
            self._refresh_history()

    def _on_analyze(self) -> None:
        raw_url = self._scan.url_input.text().strip()
        if not raw_url:
            return
        self._clear_layout(self._scan.result_area)
        self._set_loading(True)
        self._worker = _AnalysisWorker(self._use_case, raw_url)
        self._worker.finished.connect(self._on_analysis_done)
        self._worker.failed.connect(self._on_analysis_failed)
        self._worker.start()

    def _on_analysis_done(self, result: object) -> None:
        self._set_loading(False)
        if not isinstance(result, AnalysisResult):
            return
        self._last_result = result
        self._detailed_mode = False
        if self._worker and not self._worker.was_online:
            w = QLabel(tr("offline_warning"))
            w.setStyleSheet(f"color: {Colors.WARNING}; padding: 10px;")
            self._scan.result_area.addWidget(w)
        self._show_result_card()
        self._refresh_recent()
        self._scan.url_input.clear()

    def _show_result_card(self) -> None:
        self._clear_layout(self._scan.result_area)
        if self._last_result is None:
            return
        card = build_result_card(
            self._last_result,
            detailed=self._detailed_mode,
            on_toggle=self._toggle_detail_mode,
        )
        self._scan.result_area.addWidget(card)

    def _toggle_detail_mode(self) -> None:
        self._detailed_mode = not self._detailed_mode
        self._show_result_card()

    def _on_analysis_failed(self, message: str) -> None:
        self._set_loading(False)
        self._scan.result_area.addWidget(build_error_label(message))

    def _set_loading(self, loading: bool) -> None:
        self._scan.analyze_btn.setEnabled(not loading)
        self._scan.url_input.setEnabled(not loading)
        if loading:
            self._scan.analyze_btn.setText(tr("scan_loading"))
            self._scan.result_area.addWidget(build_loading_label())
        else:
            self._scan.analyze_btn.setText(tr("scan_button"))
            self._clear_layout(self._scan.result_area)

    def _load_settings(self) -> None:
        if self._settings_repo is None:
            return
        gsb = self._settings_repo.get("gsb_api_key") or ""
        vt = self._settings_repo.get("vt_api_key") or ""
        self._gsb_key_input.setText(gsb)
        self._vt_key_input.setText(vt)
        self._detailed_mode = self._settings_repo.get("default_detailed") == "true"
        self._detailed_check.setChecked(self._detailed_mode)
        self._lang_combo.setCurrentIndex(max(0, self._lang_combo.findData(get_language())))

    def _on_save_settings(self) -> None:
        if self._settings_repo is None:
            return
        keys = {"gsb_api_key": self._gsb_key_input, "vt_api_key": self._vt_key_input}
        with contextlib.suppress(OSError):
            for key, field in keys.items():
                val = field.text().strip()
                self._settings_repo.set(key, val) if val else self._settings_repo.delete(key)
            if self._detailed_check.isChecked():
                self._settings_repo.set("default_detailed", "true")
            else:
                self._settings_repo.delete("default_detailed")
            if lang := self._lang_combo.currentData():
                self._settings_repo.set("language", lang)
        self._detailed_mode = self._detailed_check.isChecked()
        self._settings_status.setText(tr("settings_saved"))

    def _on_clear_history(self) -> None:
        reply = QMessageBox.question(
            self,
            tr("clear_title"),
            tr("clear_message"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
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
            tr("export_title"),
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
            QMessageBox.warning(self, tr("export_failed"), tr("export_error"))

    def _refresh_recent(self) -> None:
        self._clear_layout(self._scan.recent_layout)
        try:
            history = self._history_use_case.execute()
        except OSError:
            history = []
        n, t = len(history), sum(r.score.risk_level != RiskLevel.LOW for r in history)
        self._scan.stat_total.setText(str(n))
        self._scan.stat_threats.setText(str(t))
        self._scan.stat_safe.setText(f"{round((n - t) / n * 100)}%" if n else "0%")
        if not history:
            empty = QLabel(tr("scan_empty"))
            empty.setStyleSheet(f"color: {Colors.TEXT_MUTED}; padding: 12px;")
            self._scan.recent_layout.addWidget(empty)
            return
        for result in reversed(history[-_MAX_RECENT:]):
            self._scan.recent_layout.addWidget(build_history_row(result))

    def _refresh_history(self) -> None:
        self._clear_layout(self._history_layout)
        try:
            history = self._history_use_case.execute()
        except OSError:
            history = []
        if not history:
            empty = QLabel(tr("history_empty"))
            empty.setStyleSheet(f"color: {Colors.TEXT_MUTED}; padding: 12px;")
            self._history_layout.addWidget(empty)
            return
        for result in reversed(history):
            ts = result.analyzed_at
            cb = lambda _c=False, t=ts: self._on_delete_entry(t)  # noqa: E731
            self._history_layout.addWidget(build_history_row(result, on_delete=cb))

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
