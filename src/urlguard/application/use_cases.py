from __future__ import annotations

import csv
import io
from datetime import datetime

from urlguard.domain import (
    AnalysisRepository,
    AnalysisResult,
    NetworkChecker,
    PhishingAnalyzer,
    RiskScore,
    ThreatIndicator,
    ThreatIntelligenceProvider,
    URLComponents,
)


class AnalyzeURL:
    def __init__(
        self,
        repository: AnalysisRepository | None = None,
        network_checker: NetworkChecker | None = None,
        threat_intel_providers: list[ThreatIntelligenceProvider] | None = None,
    ) -> None:
        self._repository = repository
        self._network_checker = network_checker
        self._threat_intel_providers = threat_intel_providers or []

    def execute(self, raw_url: str) -> AnalysisResult:
        url = URLComponents.from_string(raw_url)
        result = PhishingAnalyzer.analyze(url)

        extra: list[ThreatIndicator] = []

        if self._network_checker is not None:
            extra.extend(self._network_checker.check(url))

        for provider in self._threat_intel_providers:
            extra.extend(provider.check(url))

        if extra:
            all_indicators = list(result.indicators) + extra
            result = AnalysisResult(
                url=url,
                indicators=all_indicators,
                score=RiskScore.from_indicators(all_indicators),
                analyzed_at=result.analyzed_at,
            )

        if self._repository is not None:
            self._repository.save(result)
        return result


class GetAnalysisHistory:
    def __init__(self, repository: AnalysisRepository) -> None:
        self._repository = repository

    def execute(self) -> list[AnalysisResult]:
        return self._repository.find_all()


class DeleteAnalysis:
    def __init__(self, repository: AnalysisRepository) -> None:
        self._repository = repository

    def execute(self, analyzed_at: datetime) -> None:
        self._repository.delete(analyzed_at)


class ClearHistory:
    def __init__(self, repository: AnalysisRepository) -> None:
        self._repository = repository

    def execute(self) -> None:
        self._repository.clear()


_CSV_HEADER = ["URL", "Score", "Risk Level", "Indicators", "Analyzed At"]


class ExportHistoryCSV:
    def __init__(self, repository: AnalysisRepository) -> None:
        self._repository = repository

    def execute(self) -> str:
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(_CSV_HEADER)
        for result in self._repository.find_all():
            indicators = "; ".join(ind.description for ind in result.indicators)
            writer.writerow(
                [
                    result.url.raw_url,
                    result.score.value,
                    result.score.risk_level.label_en,
                    indicators,
                    result.analyzed_at.strftime("%Y-%m-%d %H:%M:%S"),
                ]
            )
        return buf.getvalue()
