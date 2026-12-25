from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from urlguard.application import AnalyzeURL
from urlguard.infrastructure import JsonFileAnalysisRepository
from urlguard.interface.main_window import MainWindow

_HISTORY_DIR = Path.home() / "AppData" / "Local" / "URLGuard"
_HISTORY_FILE = _HISTORY_DIR / "history.json"


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("URLGuard")

    repository = JsonFileAnalysisRepository(_HISTORY_FILE)
    use_case = AnalyzeURL(repository=repository)

    window = MainWindow(use_case=use_case, repository=repository)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
