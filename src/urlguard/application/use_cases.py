from __future__ import annotations

from urlguard.domain.entities import AnalysisResult
from urlguard.domain.repositories import AnalysisRepository
from urlguard.domain.services import PhishingAnalyzer
from urlguard.domain.value_objects import URLComponents


class AnalyzeURL:
    def __init__(self, repository: AnalysisRepository | None = None) -> None:
        self._repository = repository

    def execute(self, raw_url: str) -> AnalysisResult:
        url = URLComponents.from_string(raw_url)
        result = PhishingAnalyzer.analyze(url)
        if self._repository is not None:
            self._repository.save(result)
        return result
