from datetime import datetime

from urlguard.application import AnalyzeURL, ClearHistory, GetAnalysisHistory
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


class TestClearHistory:
    def test_clears_all_analyses(self) -> None:
        repo: AnalysisRepository = FakeAnalysisRepository()
        analyze = AnalyzeURL(repository=repo)
        analyze.execute("https://google.com")
        analyze.execute("https://github.com")

        ClearHistory(repo).execute()

        assert GetAnalysisHistory(repo).execute() == []

    def test_clear_empty_history_does_nothing(self) -> None:
        repo: AnalysisRepository = FakeAnalysisRepository()
        ClearHistory(repo).execute()
        assert GetAnalysisHistory(repo).execute() == []

    def test_can_save_after_clearing(self) -> None:
        repo: AnalysisRepository = FakeAnalysisRepository()
        analyze = AnalyzeURL(repository=repo)
        analyze.execute("https://google.com")

        ClearHistory(repo).execute()
        analyze.execute("https://github.com")

        results = GetAnalysisHistory(repo).execute()
        assert len(results) == 1
        assert results[0].url.host == "github.com"
