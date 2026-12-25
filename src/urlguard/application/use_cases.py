from __future__ import annotations

from urlguard.domain import (
    AnalysisRepository,
    AnalysisResult,
    PhishingAnalyzer,
    URLComponents,
)


class AnalyzeURL:
    def __init__(self, repository: AnalysisRepository | None = None) -> None:
        self._repository = repository

    def execute(self, raw_url: str) -> AnalysisResult:
        url = URLComponents.from_string(raw_url)
        result = PhishingAnalyzer.analyze(url)
        if self._repository is not None:
            self._repository.save(result)
        return result


class GetAnalysisHistory:
    def __init__(self, repository: AnalysisRepository) -> None:
        self._repository = repository

    def execute(self) -> list[AnalysisResult]:
        return self._repository.find_all()
