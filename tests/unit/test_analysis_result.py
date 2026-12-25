from datetime import UTC, datetime

from urlguard.domain.entities import AnalysisResult
from urlguard.domain.enums import IndicatorType, RiskLevel
from urlguard.domain.value_objects import RiskScore, ThreatIndicator, URLComponents


class TestAnalysisResult:
    def test_creates_result(self) -> None:
        url = URLComponents.from_string("https://example.com")
        indicators: list[ThreatIndicator] = []
        score = RiskScore(value=0)
        result = AnalysisResult(
            url=url,
            indicators=indicators,
            score=score,
        )
        assert result.url == url
        assert result.indicators == []
        assert result.score.value == 0
        assert isinstance(result.analyzed_at, datetime)

    def test_has_timestamp(self) -> None:
        url = URLComponents.from_string("https://example.com")
        before = datetime.now(UTC)
        result = AnalysisResult(
            url=url,
            indicators=[],
            score=RiskScore(value=0),
        )
        after = datetime.now(UTC)
        assert before <= result.analyzed_at <= after

    def test_is_safe_when_no_indicators(self) -> None:
        result = AnalysisResult(
            url=URLComponents.from_string("https://example.com"),
            indicators=[],
            score=RiskScore(value=0),
        )
        assert result.is_safe is True

    def test_is_not_safe_when_high_score(self) -> None:
        indicator = ThreatIndicator(
            indicator_type=IndicatorType.HOMOGLYPH,
            severity=RiskLevel.HIGH,
            weight=60,
            description="suspicious",
        )
        result = AnalysisResult(
            url=URLComponents.from_string("http://g00gle.com"),
            indicators=[indicator],
            score=RiskScore(value=60),
        )
        assert result.is_safe is False

    def test_indicator_count(self) -> None:
        indicators = [
            ThreatIndicator(
                indicator_type=IndicatorType.NO_HTTPS,
                severity=RiskLevel.MEDIUM,
                weight=20,
                description="no https",
            ),
            ThreatIndicator(
                indicator_type=IndicatorType.SUSPICIOUS_TLD,
                severity=RiskLevel.MEDIUM,
                weight=15,
                description="unusual tld",
            ),
        ]
        result = AnalysisResult(
            url=URLComponents.from_string("http://example.xyz"),
            indicators=indicators,
            score=RiskScore.from_indicators(indicators),
        )
        assert result.indicator_count == 2
