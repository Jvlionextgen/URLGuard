import pytest

from urlguard.application import AnalyzeURL
from urlguard.domain import AnalysisResult, InvalidURLError
from urlguard.domain.repositories import AnalysisRepository


class TestAnalyzeURLHappyPath:
    def test_returns_analysis_result_for_safe_url(self) -> None:
        use_case = AnalyzeURL()
        result = use_case.execute("https://google.com")

        assert result.url.host == "google.com"
        assert result.score.value >= 0
        assert result.is_safe is True

    def test_returns_high_score_for_phishing_url(self) -> None:
        use_case = AnalyzeURL()
        result = use_case.execute("http://g00gle-login.xyz/verify/account")

        assert result.score.value > 25
        assert result.is_safe is False
        assert result.indicator_count > 0


class TestAnalyzeURLErrors:
    def test_raises_on_empty_url(self) -> None:
        use_case = AnalyzeURL()
        with pytest.raises(InvalidURLError):
            use_case.execute("")

    def test_raises_on_invalid_scheme(self) -> None:
        use_case = AnalyzeURL()
        with pytest.raises(InvalidURLError):
            use_case.execute("ftp://example.com")


class FakeAnalysisRepository(AnalysisRepository):
    def __init__(self) -> None:
        self.saved: list[AnalysisResult] = []

    def save(self, result: AnalysisResult) -> None:
        self.saved.append(result)

    def find_all(self) -> list[AnalysisResult]:
        return list(self.saved)


class TestAnalyzeURLWithRepository:
    def test_saves_result_to_repository(self) -> None:
        repo = FakeAnalysisRepository()
        use_case = AnalyzeURL(repository=repo)
        use_case.execute("https://google.com")

        assert len(repo.saved) == 1
        assert repo.saved[0].url.host == "google.com"

    def test_works_without_repository(self) -> None:
        use_case = AnalyzeURL()
        result = use_case.execute("https://google.com")

        assert result.url.host == "google.com"

    def test_find_all_returns_saved_results(self) -> None:
        repo = FakeAnalysisRepository()
        use_case = AnalyzeURL(repository=repo)
        use_case.execute("https://google.com")
        use_case.execute("https://github.com")

        history = repo.find_all()
        assert len(history) == 2
