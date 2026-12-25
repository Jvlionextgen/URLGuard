from __future__ import annotations

from urlguard.domain import (
    AnalysisRepository,
    AnalysisResult,
    NetworkChecker,
    PhishingAnalyzer,
    RiskScore,
    URLComponents,
)


class AnalyzeURL:
    def __init__(
        self,
        repository: AnalysisRepository | None = None,
        network_checker: NetworkChecker | None = None,
    ) -> None:
        self._repository = repository
        self._network_checker = network_checker

    def execute(self, raw_url: str) -> AnalysisResult:
        url = URLComponents.from_string(raw_url)
        result = PhishingAnalyzer.analyze(url)

        if self._network_checker is not None:
            network_indicators = self._network_checker.check(url)
            if network_indicators:
                all_indicators = list(result.indicators) + network_indicators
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
