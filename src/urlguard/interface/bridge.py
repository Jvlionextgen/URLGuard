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

    def get_settings(self) -> dict[str, Any]:
        return {
            "gsb_api_key": self._settings.get("gsb_api_key") or "",
            "vt_api_key": self._settings.get("vt_api_key") or "",
            "language": self._settings.get("language") or "pt-br",
        }

    def save_settings(self, data: dict[str, Any]) -> bool:
        with contextlib.suppress(OSError):
            for key in ("gsb_api_key", "vt_api_key", "language"):
                val = data.get(key, "")
                if val:
                    self._settings.set(key, str(val))
                else:
                    self._settings.delete(key)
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


_SEVERITY_PT: dict[str, str] = {
    "LOW": "Baixa",
    "MEDIUM": "Média",
    "HIGH": "Alta",
    "CRITICAL": "Alta",
}

_INDICATOR_PT: dict[str, dict[str, str]] = {
    "entropy": {
        "title": "Endereço parece gerado ao acaso",
        "explain": "Sites falsos às vezes usam nomes aleatórios",
    },
    "ip_address": {
        "title": "Usa endereço IP em vez de domínio",
        "explain": "Sites legítimos raramente usam IP no endereço",
    },
    "homoglyph": {
        "title": "Letras trocadas para imitar outro site",
        "explain": "Caracteres parecidos substituem letras do domínio original",
    },
    "path_depth": {
        "title": "Caminho muito longo na URL",
        "explain": "URLs de phishing costumam ter caminhos profundos para enganar",
    },
    "suspicious_keyword": {
        "title": "Palavra suspeita na URL",
        "explain": "Termos como login, verify ou secure são comuns em golpes",
    },
    "suspicious_tld": {
        "title": "Extensão de domínio suspeita",
        "explain": "Alguns domínios são mais usados em sites fraudulentos",
    },
    "no_https": {
        "title": "Conexão não é segura",
        "explain": "O site não usa criptografia para proteger seus dados",
    },
    "redirect_chain": {
        "title": "Vários redirecionamentos detectados",
        "explain": "O link passa por vários sites antes do destino final",
    },
    "ssl_invalid": {
        "title": "Certificado de segurança inválido",
        "explain": "O certificado SSL do site está expirado ou é falso",
    },
    "suspicious_redirect": {
        "title": "Redirecionamento suspeito",
        "explain": "O link leva a um site diferente do esperado",
    },
    "punycode": {
        "title": "Domínio usa caracteres internacionais",
        "explain": "Caracteres especiais podem disfarçar o endereço real",
    },
    "excessive_subdomains": {
        "title": "Muitos subdomínios na URL",
        "explain": "Excesso de subdomínios é comum em URLs de phishing",
    },
    "url_shortener": {
        "title": "Link encurtado",
        "explain": "Encurtadores escondem o destino real do link",
    },
    "google_safe_browsing": {
        "title": "Listado no Google Safe Browsing",
        "explain": "O Google identificou este site como perigoso",
    },
    "virustotal": {
        "title": "Detectado pelo VirusTotal",
        "explain": "Mecanismos de segurança marcaram este site como ameaça",
    },
}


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


def _serialize(result: AnalysisResult) -> dict[str, Any]:
    score, indicators, url = result.score.value, result.indicators, result.url
    v = _get_verdict(score, len(indicators))
    if not indicators:
        summary = "Nenhum sinal encontrado"
    else:
        first_title = _INDICATOR_PT.get(indicators[0].indicator_type.value, {}).get(
            "title", indicators[0].description
        )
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
                "severity_label": _SEVERITY_PT.get(ind.severity.name, "Média"),
                "severity_level": ind.severity.name,
                "weight": ind.weight,
                "title": _INDICATOR_PT.get(ind.indicator_type.value, {}).get(
                    "title", ind.description
                ),
                "explanation": _INDICATOR_PT.get(ind.indicator_type.value, {}).get("explain", ""),
                "proof": _format_proof(ind),
            }
            for ind in indicators
        ],
        "analyzed_at": result.analyzed_at.isoformat(),
        "is_safe": result.is_safe,
    }
