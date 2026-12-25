import pytest

from urlguard.domain import (
    IndicatorType,
    InvalidScoreError,
    RiskLevel,
    RiskScore,
    ThreatIndicator,
)


def _indicator(weight: int, itype: IndicatorType = IndicatorType.ENTROPY) -> ThreatIndicator:
    return ThreatIndicator(
        indicator_type=itype,
        severity=RiskLevel.LOW,
        weight=weight,
        description="test",
    )


class TestRiskScore:
    def test_valid_score(self) -> None:
        score = RiskScore(value=50)
        assert score.value == 50

    def test_rejects_negative(self) -> None:
        with pytest.raises(InvalidScoreError):
            RiskScore(value=-1)

    def test_rejects_over_100(self) -> None:
        with pytest.raises(InvalidScoreError):
            RiskScore(value=101)

    def test_zero_is_valid(self) -> None:
        score = RiskScore(value=0)
        assert score.value == 0

    def test_hundred_is_valid(self) -> None:
        score = RiskScore(value=100)
        assert score.value == 100

    def test_risk_level_low(self) -> None:
        assert RiskScore(value=10).risk_level == RiskLevel.LOW

    def test_risk_level_medium(self) -> None:
        assert RiskScore(value=40).risk_level == RiskLevel.MEDIUM

    def test_risk_level_high(self) -> None:
        assert RiskScore(value=70).risk_level == RiskLevel.HIGH

    def test_risk_level_critical(self) -> None:
        assert RiskScore(value=90).risk_level == RiskLevel.CRITICAL

    def test_is_frozen(self) -> None:
        score = RiskScore(value=50)
        with pytest.raises(AttributeError):
            score.value = 60  # type: ignore[misc]


class TestRiskScoreFromIndicators:
    def test_no_indicators_gives_zero(self) -> None:
        score = RiskScore.from_indicators([])
        assert score.value == 0

    def test_single_indicator_no_amplification(self) -> None:
        score = RiskScore.from_indicators([_indicator(20)])
        assert score.value == 20

    def test_two_indicators_amplified(self) -> None:
        score = RiskScore.from_indicators([_indicator(20), _indicator(20)])
        assert score.value > 40

    def test_many_indicators_amplified_more(self) -> None:
        two = RiskScore.from_indicators([_indicator(15), _indicator(15)])
        four = RiskScore.from_indicators(
            [
                _indicator(15),
                _indicator(15),
                _indicator(15),
                _indicator(15),
            ]
        )
        assert four.value > two.value

    def test_capped_at_100(self) -> None:
        indicators = [_indicator(30) for _ in range(10)]
        score = RiskScore.from_indicators(indicators)
        assert score.value == 100

    def test_progressive_combination_example(self) -> None:
        ip_only = RiskScore.from_indicators(
            [
                _indicator(25, IndicatorType.IP_ADDRESS),
            ]
        )
        combined = RiskScore.from_indicators(
            [
                _indicator(25, IndicatorType.IP_ADDRESS),
                _indicator(20, IndicatorType.SUSPICIOUS_KEYWORD),
                _indicator(30, IndicatorType.HOMOGLYPH),
            ]
        )
        assert combined.value > ip_only.value + 50


class TestEntropy:
    def test_empty_string(self) -> None:
        assert RiskScore.compute_entropy("") == 0.0

    def test_single_char_repeated(self) -> None:
        assert RiskScore.compute_entropy("aaaa") == 0.0

    def test_high_entropy(self) -> None:
        entropy = RiskScore.compute_entropy("a1b2c3d4e5f6")
        assert entropy > 3.0

    def test_low_entropy(self) -> None:
        entropy = RiskScore.compute_entropy("google")
        assert entropy < 3.0

    def test_random_looking_string_has_high_entropy(self) -> None:
        entropy = RiskScore.compute_entropy("x7k9m2p4q8r1")
        assert entropy > 3.0
