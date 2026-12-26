from __future__ import annotations

import contextlib
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import webview

from urlguard.application import (
    AnalyzeURL,
    ClearHistory,
    DeleteAnalysis,
    ExportHistoryCSV,
    GetAnalysisHistory,
)
from urlguard.domain import (
    AnalysisResult,
    RiskLevel,
    SettingsRepository,
    ThreatIndicator,
    URLGuardError,
)
from urlguard.infrastructure import check_for_update, is_online
from urlguard.interface.i18n import INDICATOR_PT, SEVERITY_PT


class Bridge:
    def __init__(
        self,
        analyze: AnalyzeURL,
        history: GetAnalysisHistory,
        clear: ClearHistory,
        delete: DeleteAnalysis,
        export: ExportHistoryCSV,
        settings: SettingsRepository,
    ) -> None:
        self._analyze = analyze
        self._history = history
        self._clear = clear
        self._delete = delete
        self._export = export
        self._settings = settings
        self._window: webview.Window | None = None

    def set_window(self, window: webview.Window) -> None:
        self._window = window

    def analyze(self, raw_url: str) -> dict[str, Any]:
        try:
            online = is_online()
            result = self._analyze.execute(raw_url)
            data = _serialize(result)
            data["was_online"] = online
            return data
        except URLGuardError as exc:
            return {"error": str(exc)}
        except Exception as exc:
            return {"error": f"Erro inesperado: {exc}"}

    def get_history(self) -> list[dict[str, Any]]:
        with contextlib.suppress(OSError):
            return [_serialize(r) for r in self._history.execute()]
        return []

    def delete_entry(self, iso_timestamp: str) -> None:
        with contextlib.suppress(OSError, ValueError):
            dt = datetime.fromisoformat(iso_timestamp).astimezone(UTC)
            self._delete.execute(dt)

    def clear_history(self) -> bool:
        with contextlib.suppress(OSError):
            self._clear.execute()
            return True
        return False

    def export_csv(self) -> bool:
        if self._window is None:
            return False
        result = self._window.create_file_dialog(
            webview.SAVE_DIALOG,
            save_filename="urlguard_history.csv",
            file_types=("CSV Files (*.csv)",),
        )
        if not result:
            return False
        path = result if isinstance(result, str) else result[0]
        try:
            csv_data = self._export.execute()
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(csv_data)
            return True
        except OSError:
            return False

    def read_clipboard(self) -> str:
        try:
            import ctypes

            u, k = ctypes.windll.user32, ctypes.windll.kernel32  # type: ignore[attr-defined]
            if not u.OpenClipboard(0):
                return ""
            try:
                h = u.GetClipboardData(13)
                if not h:
                    return ""
                p = k.GlobalLock(h)
                if not p:
                    return ""
                try:
                    return ctypes.wstring_at(p)  # type: ignore[attr-defined]
                finally:
                    k.GlobalUnlock(h)
            finally:
                u.CloseClipboard()
        except Exception:
            return ""

    def get_settings(self) -> dict[str, Any]:
        return {
            "gsb_api_key": self._settings.get("gsb_api_key") or "",
            "vt_api_key": self._settings.get("vt_api_key") or "",
            "language": self._settings.get("language") or "pt-br",
            "clipboard_detect": self._settings.get("clipboard_detect") != "false",
        }

    def save_settings(self, data: dict[str, Any]) -> bool:
        with contextlib.suppress(OSError):
            for key in ("gsb_api_key", "vt_api_key", "language", "clipboard_detect"):
                val = data.get(key, "")
                s = str(val).lower() if isinstance(val, bool) else str(val)
                self._settings.set(key, s) if s else self._settings.delete(key)
            return True
        return False

    def check_online(self) -> bool:
        return is_online()

    def check_update(self) -> dict[str, str] | None:
        r = check_for_update()
        return {"version": r[0], "url": r[1]} if r else None

    def get_version(self) -> str:
        try:
            from importlib.metadata import version

            return version("urlguard")
        except Exception:
            return "0.1.0"

    def win_action(self, action: str) -> bool:
        try:
            import ctypes

            if action in ("minimize", "close") and self._window:
                getattr(self._window, {"minimize": "minimize", "close": "destroy"}[action])()
                return True
            if action not in ("maximize", "query"):
                return False
            u = ctypes.windll.user32  # type: ignore[attr-defined]
            h = u.FindWindowW(None, "URLGuard")
            if not h:
                return False
            z = bool(u.IsZoomed(h))
            if action == "query":
                return z
            u.ShowWindow(h, 9 if z else 3)
            return not z
        except Exception:
            return False


def html_path() -> Path:
    if getattr(sys, "frozen", False):
        base = Path(sys._MEIPASS) / "urlguard" / "interface" / "web"  # type: ignore[attr-defined]
    else:
        base = Path(__file__).parent / "web"
    return base / "index.html"


def _get_verdict(score: int, n_indicators: int) -> dict[str, str]:
    level = RiskLevel.from_score(score)
    if level == RiskLevel.LOW:
        if n_indicators == 0:
            return {"key": "safe", "phrase": "Nenhum sinal de phishing encontrado"}
        return {"key": "safe", "phrase": "Poucos sinais de risco"}
    if level == RiskLevel.MEDIUM:
        return {"key": "suspicious", "phrase": "Confira antes de abrir"}
    return {"key": "dangerous", "phrase": "Não abra este link"}


def _format_proof(ind: ThreatIndicator) -> str:
    desc, t = ind.description, ind.indicator_type.value
    if t == "entropy" and (m := re.search(r"([\d.]+)\s*bits", desc)):
        return f"Entropia: {m.group(1).replace('.', ',')} bits"
    if t == "suspicious_redirect" and (m := re.search(r":\s*(\S+)\s*->\s*(\S+)", desc)):
        return f"Redireciona de {m.group(1)} para {m.group(2)}"
    m = re.search(r"(\d+)", desc)
    if m and t == "path_depth":
        return f"Profundidade: {m.group(1)} níveis"
    if m and t == "redirect_chain":
        return f"{m.group(1)} redirecionamentos"
    if m and t == "excessive_subdomains":
        return f"{m.group(1)} subdomínios"
    return desc


def _get_verdict(score: int, n_indicators: int) -> dict[str, str]:
    if score <= 29:
        if n_indicators == 0:
            return {"key": "safe", "phrase": "Nenhum sinal de phishing encontrado"}
        return {"key": "safe", "phrase": "Poucos sinais de risco"}
    if score <= 69:
        return {"key": "suspicious", "phrase": "Confira antes de abrir"}
    return {"key": "dangerous", "phrase": "Não abra este link"}


def _format_proof(ind: ThreatIndicator) -> str:
    desc = ind.description
    t = ind.indicator_type.value
    if t == "entropy":
        m = re.search(r"([\d.]+)\s*bits", desc)
        if m:
            return f"Entropia: {m.group(1).replace('.', ',')} bits"
    if t == "suspicious_redirect":
        m = re.search(r":\s*(\S+)\s*->\s*(\S+)", desc)
        if m:
            return f"Redireciona de {m.group(1)} para {m.group(2)}"
    m = re.search(r"(\d+)", desc)
    if m and t == "path_depth":
        return f"Profundidade: {m.group(1)} níveis"
    if m and t == "redirect_chain":
        return f"{m.group(1)} redirecionamentos"
    if m and t == "excessive_subdomains":
        return f"{m.group(1)} subdomínios"
    return desc


def _serialize(result: AnalysisResult) -> dict[str, Any]:
    score, indicators, url = result.score.value, result.indicators, result.url
    v = _get_verdict(score, len(indicators))
    if not indicators:
        summary = "Nenhum sinal encontrado"
    else:
        pt = INDICATOR_PT.get(indicators[0].indicator_type.value)
        first_title = pt[0] if pt else indicators[0].description
        extra = len(indicators) - 1
        summary = f"{first_title} e +{extra}" if extra else first_title

    return {
        "url": {
            "raw": url.raw_url,
            "scheme": url.scheme,
            "host": url.host,
            "path": url.path,
            "registered_domain": url.registered_domain,
            "tld": url.tld,
        },
        "score": score,
        "verdict": v["key"],
        "phrase": v["phrase"],
        "summary": summary,
        "indicators": [
            {
                "type": ind.indicator_type.value,
                "severity_label": SEVERITY_PT.get(ind.severity.name, "Média"),
                "severity_level": ind.severity.name,
                "weight": ind.weight,
                "title": INDICATOR_PT.get(ind.indicator_type.value, (ind.description, ""))[0],
                "explanation": INDICATOR_PT.get(ind.indicator_type.value, ("", ""))[1],
                "proof": _format_proof(ind),
            }
            for ind in indicators
        ],
        "analyzed_at": result.analyzed_at.isoformat(),
        "is_safe": result.is_safe,
    }
