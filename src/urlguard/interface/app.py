from __future__ import annotations

from pathlib import Path

import webview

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
)
from urlguard.interface.bridge import Bridge, html_path
from urlguard.interface.i18n import set_language


def _data_dir() -> Path:
    base = Path.home() / "AppData" / "Local" / "URLGuard"
    if not base.exists():
        base.mkdir(parents=True, exist_ok=True)
    return base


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


def _patch_frameless() -> None:
    try:
        import ctypes

        hwnd = ctypes.windll.user32.FindWindowW(None, "URLGuard")
        if not hwnd:
            return
        style = ctypes.windll.user32.GetWindowLongW(hwnd, -16)
        ws_thickframe = 0x00040000
        style |= ws_thickframe
        ctypes.windll.user32.SetWindowLongW(hwnd, -16, style)
        ctypes.windll.user32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, 0x0027)
        dark = 0x000A0909
        ref = ctypes.byref(ctypes.c_int(dark))
        ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 34, ref, 4)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 35, ref, 4)
    except Exception:
        pass


def main() -> None:
    base = _data_dir()
    repository = JsonFileAnalysisRepository(base / "history.json")
    settings = JsonFileSettingsRepository(base / "settings.json")
    set_language(settings.get("language") or "pt-br")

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

    bridge = Bridge(
        analyze=analyze,
        history=history,
        clear=clear_history,
        delete=delete_analysis,
        export=export_csv,
        settings=settings,
    )

    window = webview.create_window(
        "URLGuard",
        str(html_path()),
        js_api=bridge,
        width=1200,
        height=760,
        min_size=(800, 600),
        background_color="#09090A",
        frameless=True,
    )
    if window is not None:
        bridge.set_window(window)
    webview.start(func=_patch_frameless)


if __name__ == "__main__":
    main()
