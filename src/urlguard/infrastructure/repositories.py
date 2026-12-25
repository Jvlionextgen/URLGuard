from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from urlguard.domain.entities import AnalysisResult
from urlguard.domain.enums import IndicatorType, RiskLevel
from urlguard.domain.value_objects import RiskScore, ThreatIndicator, URLComponents


class InMemoryAnalysisRepository:
    def __init__(self) -> None:
        self._results: list[AnalysisResult] = []

    def save(self, result: AnalysisResult) -> None:
        self._results.append(result)

    def find_all(self) -> list[AnalysisResult]:
        return list(self._results)


class JsonFileAnalysisRepository:
    def __init__(self, path: Path) -> None:
        self._path = path

    def save(self, result: AnalysisResult) -> None:
        results = self.find_all()
        results.append(result)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(
            json.dumps([_serialize(r) for r in results], indent=2),
            encoding="utf-8",
        )

    def find_all(self) -> list[AnalysisResult]:
        if not self._path.exists():
            return []
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, ValueError):
            return []
        return [_deserialize(entry) for entry in data]


def _serialize(result: AnalysisResult) -> dict[str, Any]:
    return {
        "url": result.url.raw_url,
        "score": result.score.value,
        "analyzed_at": result.analyzed_at.isoformat(),
        "indicators": [
            {
                "type": indicator.indicator_type.value,
                "severity": indicator.severity.name,
                "weight": indicator.weight,
                "description": indicator.description,
            }
            for indicator in result.indicators
        ],
    }


def _deserialize(data: dict[str, Any]) -> AnalysisResult:
    url = URLComponents.from_string(data["url"])
    indicators = [
        ThreatIndicator(
            indicator_type=IndicatorType(ind["type"]),
            severity=RiskLevel[ind["severity"]],
            weight=ind["weight"],
            description=ind["description"],
        )
        for ind in data["indicators"]
    ]
    score = RiskScore(value=data["score"])
    analyzed_at = datetime.fromisoformat(data["analyzed_at"])
    if analyzed_at.tzinfo is None:
        analyzed_at = analyzed_at.replace(tzinfo=UTC)
    return AnalysisResult(
        url=url,
        indicators=indicators,
        score=score,
        analyzed_at=analyzed_at,
    )
