from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QStandardPaths
from PySide6.QtWidgets import QApplication

from urlguard.application import (
    AnalyzeURL,
    ClearHistory,
    DeleteAnalysis,
    ExportHistoryCSV,
    GetAnalysisHistory,
)
from urlguard.infrastructure import HttpNetworkChecker, JsonFileAnalysisRepository
from urlguard.interface.main_window import MainWindow
from urlguard.interface.theme import build_stylesheet


def _history_path() -> Path:
    data_dir = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation)
    if not data_dir:
        data_dir = str(Path.home() / ".urlguard")
    return Path(data_dir) / "history.json"


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("URLGuard")
    app.setStyleSheet(build_stylesheet())

    repository = JsonFileAnalysisRepository(_history_path())
    network_checker = HttpNetworkChecker()
    analyze = AnalyzeURL(repository=repository, network_checker=network_checker)
    history = GetAnalysisHistory(repository=repository)
    clear_history = ClearHistory(repository=repository)
    delete_analysis = DeleteAnalysis(repository=repository)
    export_csv = ExportHistoryCSV(repository=repository)

    window = MainWindow(
        use_case=analyze,
        history_use_case=history,
        clear_history_use_case=clear_history,
        delete_analysis_use_case=delete_analysis,
        export_csv_use_case=export_csv,
    )
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
