from pathlib import Path

import pytest

from urlguard.domain import (
    AnalysisResult,
    IndicatorType,
    RiskLevel,
    RiskScore,
    ThreatIndicator,
    URLComponents,
)
from urlguard.infrastructure import JsonFileAnalysisRepository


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


@pytest.fixture()
def storage_path(tmp_path: Path) -> Path:
    return tmp_path / "history.json"


class TestJsonFileAnalysisRepository:
    def test_starts_empty(self, storage_path: Path) -> None:
        repo = JsonFileAnalysisRepository(storage_path)
        assert repo.find_all() == []

    def test_saves_and_retrieves(self, storage_path: Path) -> None:
        repo = JsonFileAnalysisRepository(storage_path)
        result = _make_result()
        repo.save(result)

        history = repo.find_all()
        assert len(history) == 1
        assert history[0].url.host == "example.com"

    def test_persists_across_instances(self, storage_path: Path) -> None:
        repo1 = JsonFileAnalysisRepository(storage_path)
        repo1.save(_make_result("google.com"))

        repo2 = JsonFileAnalysisRepository(storage_path)
        history = repo2.find_all()
        assert len(history) == 1
        assert history[0].url.host == "google.com"

    def test_saves_multiple(self, storage_path: Path) -> None:
        repo = JsonFileAnalysisRepository(storage_path)
        repo.save(_make_result("google.com"))
        repo.save(_make_result("github.com"))

        assert len(repo.find_all()) == 2

    def test_preserves_score(self, storage_path: Path) -> None:
        repo = JsonFileAnalysisRepository(storage_path)
        result = _make_result()
        repo.save(result)

        loaded = repo.find_all()[0]
        assert loaded.score.value == result.score.value

    def test_preserves_indicators(self, storage_path: Path) -> None:
        repo = JsonFileAnalysisRepository(storage_path)
        result = _make_result()
        repo.save(result)

        loaded = repo.find_all()[0]
        assert loaded.indicator_count == result.indicator_count
        assert loaded.indicators[0].indicator_type == IndicatorType.NO_HTTPS
        assert loaded.indicators[0].weight == 20

    def test_preserves_timestamp(self, storage_path: Path) -> None:
        repo = JsonFileAnalysisRepository(storage_path)
        result = _make_result()
        repo.save(result)

        loaded = repo.find_all()[0]
        assert loaded.analyzed_at == result.analyzed_at

    def test_creates_parent_directories(self, tmp_path: Path) -> None:
        deep_path = tmp_path / "sub" / "dir" / "history.json"
        repo = JsonFileAnalysisRepository(deep_path)
        repo.save(_make_result())

        assert deep_path.exists()
        assert len(repo.find_all()) == 1

    def test_handles_corrupted_json(self, storage_path: Path) -> None:
        storage_path.write_text("not valid json")
        repo = JsonFileAnalysisRepository(storage_path)
        assert repo.find_all() == []

    def test_handles_valid_json_wrong_schema(self, storage_path: Path) -> None:
        storage_path.write_text('[{"url": "https://x.com"}]')
        repo = JsonFileAnalysisRepository(storage_path)
        assert repo.find_all() == []

    def test_handles_json_object_instead_of_array(self, storage_path: Path) -> None:
        storage_path.write_text('{"key": "value"}')
        repo = JsonFileAnalysisRepository(storage_path)
        assert repo.find_all() == []

    def test_save_overwrites_corrupted_file(self, storage_path: Path) -> None:
        storage_path.write_text("not valid json")
        repo = JsonFileAnalysisRepository(storage_path)
        repo.save(_make_result())

        assert len(repo.find_all()) == 1
