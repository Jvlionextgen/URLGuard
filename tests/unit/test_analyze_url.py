from datetime import datetime

import pytest

from urlguard.application import AnalyzeURL
from urlguard.domain import (
    AnalysisRepository,
    AnalysisResult,
    IndicatorType,
    InvalidURLError,
    NetworkChecker,
    RiskLevel,
    ThreatIndicator,
    URLComponents,
)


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

    def clear(self) -> None:
        self.saved.clear()

    def delete(self, analyzed_at: datetime) -> None:
        self.saved = [r for r in self.saved if r.analyzed_at != analyzed_at]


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


class FakeNetworkChecker:
    def __init__(self, indicators: list[ThreatIndicator] | None = None) -> None:
        self._indicators = indicators or []
        self.checked_urls: list[URLComponents] = []

    def check(self, url: URLComponents) -> list[ThreatIndicator]:
        self.checked_urls.append(url)
        return list(self._indicators)


class TestAnalyzeURLWithNetworkChecker:
    def test_merges_network_indicators(self) -> None:
        network_indicator = ThreatIndicator(
            indicator_type=IndicatorType.REDIRECT_CHAIN,
            severity=RiskLevel.HIGH,
            weight=25,
            description="Too many redirects (5)",
        )
        checker: NetworkChecker = FakeNetworkChecker(indicators=[network_indicator])
        use_case = AnalyzeURL(network_checker=checker)
        result = use_case.execute("https://google.com")

        types = [ind.indicator_type for ind in result.indicators]
        assert IndicatorType.REDIRECT_CHAIN in types

    def test_score_includes_network_indicators(self) -> None:
        network_indicator = ThreatIndicator(
            indicator_type=IndicatorType.SSL_INVALID,
            severity=RiskLevel.CRITICAL,
            weight=40,
            description="SSL certificate is invalid",
        )
        checker: NetworkChecker = FakeNetworkChecker(indicators=[network_indicator])
        use_case = AnalyzeURL(network_checker=checker)

        with_network = use_case.execute("https://google.com")
        without_network = AnalyzeURL().execute("https://google.com")

        assert with_network.score.value > without_network.score.value

    def test_works_without_network_checker(self) -> None:
        use_case = AnalyzeURL()
        result = use_case.execute("https://google.com")
        assert result.url.host == "google.com"

    def test_no_network_indicators_keeps_original_result(self) -> None:
        checker: NetworkChecker = FakeNetworkChecker(indicators=[])
        use_case = AnalyzeURL(network_checker=checker)

        with_checker = use_case.execute("https://google.com")
        without_checker = AnalyzeURL().execute("https://google.com")

        assert with_checker.score.value == without_checker.score.value

    def test_network_checker_receives_parsed_url(self) -> None:
        checker = FakeNetworkChecker()
        use_case = AnalyzeURL(network_checker=checker)
        use_case.execute("https://google.com/path")

        assert len(checker.checked_urls) == 1
        assert checker.checked_urls[0].host == "google.com"
