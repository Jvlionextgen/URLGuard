from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime

from urlguard.domain.value_objects import RiskScore, ThreatIndicator, URLComponents

_SAFE_THRESHOLD = 29


@dataclass
class AnalysisResult:
    url: URLComponents
    indicators: list[ThreatIndicator]
    score: RiskScore
    analyzed_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    @property
    def is_safe(self) -> bool:
        return self.score.value <= _SAFE_THRESHOLD

    @property
    def indicator_count(self) -> int:
        return len(self.indicators)
