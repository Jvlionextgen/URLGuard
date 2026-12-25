from datetime import datetime

from urlguard.application import AnalyzeURL, GetAnalysisHistory
from urlguard.domain import AnalysisRepository, AnalysisResult


class FakeAnalysisRepository:
    def __init__(self) -> None:
        self.saved: list[AnalysisResult] = []

    def save(self, result: AnalysisResult) -> None:
        self.saved.append(result)

    def find_all(self) -> list[AnalysisResult]:
        return list(self.saved)

    def clear(self) -> None:
        self.saved.clear()

    def delete(self, analyzed_at: datetime) -> None:
        self.saved = [r for r in self.saved if r.analyzed_at != analyzed_at]


class TestGetAnalysisHistory:
    def test_returns_empty_when_no_analyses(self) -> None:
        repo: AnalysisRepository = FakeAnalysisRepository()
        history = GetAnalysisHistory(repo)
        assert history.execute() == []

    def test_returns_saved_analyses(self) -> None:
        repo: AnalysisRepository = FakeAnalysisRepository()
        analyze = AnalyzeURL(repository=repo)
        history = GetAnalysisHistory(repo)

        analyze.execute("https://google.com")
        analyze.execute("https://github.com")

        results = history.execute()
        assert len(results) == 2
        assert results[0].url.host == "google.com"
        assert results[1].url.host == "github.com"
