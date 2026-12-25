import pytest

from urlguard.domain import (
    IndicatorType,
    InvalidWeightError,
    RiskLevel,
    ThreatIndicator,
)


class TestThreatIndicator:
    def test_creates_valid_indicator(self) -> None:
        indicator = ThreatIndicator(
            indicator_type=IndicatorType.HOMOGLYPH,
            severity=RiskLevel.HIGH,
            weight=30,
            description="g00gle imitates google",
        )
        assert indicator.indicator_type == IndicatorType.HOMOGLYPH
        assert indicator.severity == RiskLevel.HIGH
        assert indicator.weight == 30
        assert indicator.description == "g00gle imitates google"

    def test_rejects_negative_weight(self) -> None:
        with pytest.raises(InvalidWeightError):
            ThreatIndicator(
                indicator_type=IndicatorType.ENTROPY,
                severity=RiskLevel.LOW,
                weight=-1,
                description="bad weight",
            )

    def test_rejects_weight_over_100(self) -> None:
        with pytest.raises(InvalidWeightError):
            ThreatIndicator(
                indicator_type=IndicatorType.ENTROPY,
                severity=RiskLevel.LOW,
                weight=101,
                description="bad weight",
            )

    def test_is_frozen(self) -> None:
        indicator = ThreatIndicator(
            indicator_type=IndicatorType.NO_HTTPS,
            severity=RiskLevel.MEDIUM,
            weight=20,
            description="no https",
        )
        with pytest.raises(AttributeError):
            indicator.weight = 50  # type: ignore[misc]

    def test_equal_indicators(self) -> None:
        a = ThreatIndicator(
            indicator_type=IndicatorType.IP_ADDRESS,
            severity=RiskLevel.HIGH,
            weight=25,
            description="IP as host",
        )
        b = ThreatIndicator(
            indicator_type=IndicatorType.IP_ADDRESS,
            severity=RiskLevel.HIGH,
            weight=25,
            description="IP as host",
        )
        assert a == b
