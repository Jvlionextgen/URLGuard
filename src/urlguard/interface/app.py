from __future__ import annotations

import contextlib
import time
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


def _deny_permission(_sender: object, args: object) -> None:
    with contextlib.suppress(Exception):
        args.State = 2  # type: ignore[attr-defined]


def _block_webview_permissions(win: webview.Window) -> None:
    for _ in range(50):
        try:
            wv = win.gui.webview  # type: ignore[union-attr,attr-defined]
            if wv and wv.CoreWebView2:
                wv.CoreWebView2.PermissionRequested += _deny_permission
                wv.CoreWebView2.Settings.AreDefaultScriptDialogsEnabled = False
                return
        except Exception:
            pass
        time.sleep(0.1)


def _patch_frameless() -> None:
    try:
        import ctypes

        u32 = ctypes.windll.user32  # type: ignore[attr-defined]
        hwnd = u32.FindWindowW(None, "URLGuard")
        if not hwnd:
            return
        style = u32.GetWindowLongW(hwnd, -16)
        ws_thickframe = 0x00040000
        style |= ws_thickframe
        u32.SetWindowLongW(hwnd, -16, style)
        u32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, 0x0027)
        dark = 0x000A0909
        ref = ctypes.byref(ctypes.c_int(dark))
        dwm = ctypes.windll.dwmapi  # type: ignore[attr-defined]
        dwm.DwmSetWindowAttribute(hwnd, 34, ref, 4)
        dwm.DwmSetWindowAttribute(hwnd, 35, ref, 4)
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

    def _on_start() -> None:
        _patch_frameless()
        if window is not None:
            _block_webview_permissions(window)

    webview.start(func=_on_start)


if __name__ == "__main__":
    main()
