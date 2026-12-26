from __future__ import annotations

import contextlib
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
from urlguard.domain import AnalysisResult, RiskLevel, SettingsRepository, URLGuardError
from urlguard.infrastructure import check_for_update, is_online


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
            dt = datetime.fromisoformat(iso_timestamp).replace(tzinfo=UTC)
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

    def get_settings(self) -> dict[str, Any]:
        return {
            "gsb_api_key": self._settings.get("gsb_api_key") or "",
            "vt_api_key": self._settings.get("vt_api_key") or "",
            "language": self._settings.get("language") or "pt-br",
            "default_detailed": self._settings.get("default_detailed") == "true",
            "onboarding_complete": self._settings.get("onboarding_complete") == "true",
        }

    def save_settings(self, data: dict[str, Any]) -> bool:
        with contextlib.suppress(OSError):
            for key in ("gsb_api_key", "vt_api_key", "language"):
                val = data.get(key, "")
                if val:
                    self._settings.set(key, str(val))
                else:
                    self._settings.delete(key)
            if data.get("default_detailed"):
                self._settings.set("default_detailed", "true")
            else:
                self._settings.delete("default_detailed")
            self._settings.set("onboarding_complete", "true")
            return True
        return False

    def check_online(self) -> bool:
        return is_online()

    def check_update(self) -> dict[str, str] | None:
        result = check_for_update()
        if result:
            return {"version": result[0], "url": result[1]}
        return None


def html_path() -> Path:
    if getattr(sys, "frozen", False):
        base = Path(sys._MEIPASS) / "urlguard" / "interface" / "web"  # type: ignore[attr-defined]
    else:
        base = Path(__file__).parent / "web"
    return base / "index.html"


_VERDICT: dict[RiskLevel, dict[str, str]] = {
    RiskLevel.LOW: {"key": "safe", "phrase": "Este link parece seguro"},
    RiskLevel.MEDIUM: {"key": "suspicious", "phrase": "Tenha cuidado com este link"},
    RiskLevel.HIGH: {"key": "dangerous", "phrase": "Não abra este link"},
    RiskLevel.CRITICAL: {"key": "dangerous", "phrase": "Não abra este link"},
}


def _serialize(result: AnalysisResult) -> dict[str, Any]:
    level = result.score.risk_level
    v = _VERDICT.get(level, _VERDICT[RiskLevel.LOW])
    url = result.url
    return {
        "url": {
            "raw": url.raw_url,
            "scheme": url.scheme,
            "host": url.host,
            "path": url.path,
            "registered_domain": url.registered_domain,
            "tld": url.tld,
        },
        "score": result.score.value,
        "risk_level": level.name,
        "risk_label": level.label_pt,
        "verdict": v["key"],
        "phrase": v["phrase"],
        "indicators": [
            {
                "type": ind.indicator_type.value,
                "severity": ind.severity.label_pt,
                "severity_level": ind.severity.name,
                "weight": ind.weight,
                "description": ind.description,
            }
            for ind in result.indicators
        ],
        "analyzed_at": result.analyzed_at.isoformat(),
        "is_safe": result.is_safe,
    }
