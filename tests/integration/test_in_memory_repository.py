from urlguard.domain import (
    AnalysisResult,
    IndicatorType,
    RiskLevel,
    RiskScore,
    ThreatIndicator,
    URLComponents,
)
from urlguard.infrastructure import InMemoryAnalysisRepository


def _make_result(host: str = "example.com") -> AnalysisResult:
    url = URLComponents.from_string(f"https://{host}")
    indicators = [
        ThreatIndicator(
            indicator_type=IndicatorType.NO_HTTPS,
            severity=RiskLevel.MEDIUM,
            weight=20,
            description="test indicator",
        )
    ]
    score = RiskScore.from_indicators(indicators)
    return AnalysisResult(url=url, indicators=indicators, score=score)


class TestInMemoryAnalysisRepository:
    def test_starts_empty(self) -> None:
        repo = InMemoryAnalysisRepository()
        assert repo.find_all() == []

    def test_saves_and_retrieves(self) -> None:
        repo = InMemoryAnalysisRepository()
        result = _make_result()
        repo.save(result)

        history = repo.find_all()
        assert len(history) == 1
        assert history[0].url.host == "example.com"

    def test_saves_multiple(self) -> None:
        repo = InMemoryAnalysisRepository()
        repo.save(_make_result("google.com"))
        repo.save(_make_result("github.com"))

        assert len(repo.find_all()) == 2

    def test_find_all_returns_copy(self) -> None:
        repo = InMemoryAnalysisRepository()
        repo.save(_make_result())

        history = repo.find_all()
        history.clear()
        assert len(repo.find_all()) == 1

    def test_save_stores_deepcopy(self) -> None:
        repo = InMemoryAnalysisRepository()
        result = _make_result()
        repo.save(result)

        result.indicators.clear()
        assert repo.find_all()[0].indicator_count == 1

    def test_find_all_returns_deepcopy(self) -> None:
        repo = InMemoryAnalysisRepository()
        repo.save(_make_result())

        repo.find_all()[0].indicators.clear()
        assert repo.find_all()[0].indicator_count == 1
