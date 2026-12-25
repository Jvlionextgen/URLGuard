from datetime import UTC, datetime

from urlguard.application import DeleteAnalysis, GetAnalysisHistory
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


class TestDeleteAnalysis:
    def _make_result(self, url: str, timestamp: datetime) -> AnalysisResult:
        from urlguard.domain import PhishingAnalyzer, URLComponents

        parsed = URLComponents.from_string(url)
        result = PhishingAnalyzer.analyze(parsed)
        return AnalysisResult(
            url=result.url,
            indicators=result.indicators,
            score=result.score,
            analyzed_at=timestamp,
        )

    def test_deletes_matching_entry(self) -> None:
        repo: AnalysisRepository = FakeAnalysisRepository()
        t1 = datetime(2024, 1, 1, 10, 0, 0, tzinfo=UTC)
        t2 = datetime(2024, 1, 1, 11, 0, 0, tzinfo=UTC)
        repo.save(self._make_result("https://google.com", t1))
        repo.save(self._make_result("https://github.com", t2))

        DeleteAnalysis(repo).execute(t1)

        remaining = GetAnalysisHistory(repo).execute()
        assert len(remaining) == 1
        assert remaining[0].url.host == "github.com"

    def test_delete_nonexistent_does_nothing(self) -> None:
        repo: AnalysisRepository = FakeAnalysisRepository()
        t1 = datetime(2024, 1, 1, 10, 0, 0, tzinfo=UTC)
        repo.save(self._make_result("https://google.com", t1))

        fake_time = datetime(2000, 1, 1, tzinfo=UTC)
        DeleteAnalysis(repo).execute(fake_time)

        assert len(GetAnalysisHistory(repo).execute()) == 1

    def test_delete_last_entry_leaves_empty(self) -> None:
        repo: AnalysisRepository = FakeAnalysisRepository()
        t1 = datetime(2024, 1, 1, 10, 0, 0, tzinfo=UTC)
        repo.save(self._make_result("https://google.com", t1))

        DeleteAnalysis(repo).execute(t1)

        assert GetAnalysisHistory(repo).execute() == []
