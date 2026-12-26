from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QStandardPaths, QThread, Signal
from PySide6.QtWidgets import QApplication

from urlguard.application import (
    AnalyzeURL,
    ClearHistory,
    DeleteAnalysis,
    ExportHistoryCSV,
    GetAnalysisHistory,
)
from urlguard.domain import ThreatIntelligenceProvider
from urlguard.infrastructure import (
    GoogleSafeBrowsingProvider,
    HttpNetworkChecker,
    JsonFileAnalysisRepository,
    JsonFileSettingsRepository,
    VirusTotalProvider,
    check_for_update,
)
from urlguard.interface.i18n import set_language
from urlguard.interface.main_window import MainWindow
from urlguard.interface.onboarding import OnboardingDialog
from urlguard.interface.theme import build_stylesheet


class _UpdateWorker(QThread):
    update_available = Signal(str, str)

    def run(self) -> None:
        result = check_for_update()
        if result:
            self.update_available.emit(result[0], result[1])


def _data_dir() -> Path:
    loc = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.AppLocalDataLocation,
    )
    if not loc:
        loc = str(Path.home() / ".urlguard")
    return Path(loc)


def _build_providers(
    settings: JsonFileSettingsRepository,
) -> list[ThreatIntelligenceProvider]:
    providers: list[ThreatIntelligenceProvider] = []
    gsb_key = settings.get("gsb_api_key")
    if gsb_key:
        providers.append(GoogleSafeBrowsingProvider(gsb_key))
    vt_key = settings.get("vt_api_key")
    if vt_key:
        providers.append(VirusTotalProvider(vt_key))
    return providers


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("URLGuard")
    app.setStyleSheet(build_stylesheet())

    base = _data_dir()
    repository = JsonFileAnalysisRepository(base / "history.json")
    settings = JsonFileSettingsRepository(base / "settings.json")
    set_language(settings.get("language") or "pt-br")

    if not settings.get("onboarding_complete"):
        dialog = OnboardingDialog()
        if dialog.exec():
            gsb, vt = dialog.api_keys()
            if gsb:
                settings.set("gsb_api_key", gsb)
            if vt:
                settings.set("vt_api_key", vt)
            settings.set("onboarding_complete", "true")

    network_checker = HttpNetworkChecker()
    providers = _build_providers(settings)

    analyze = AnalyzeURL(
        repository=repository,
        network_checker=network_checker,
        threat_intel_providers=providers,
    )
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
        settings_repository=settings,
    )
    window.show()

    updater = _UpdateWorker(parent=window)
    updater.update_available.connect(
        lambda v, _u: window.statusBar().showMessage(f"Update v{v} available"),
    )
    updater.start()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
