import pytest

from urlguard.domain import IndicatorType, InvalidScoreError, RiskLevel


class TestRiskLevel:
    def test_low_range(self) -> None:
        assert RiskLevel.from_score(0) == RiskLevel.LOW
        assert RiskLevel.from_score(25) == RiskLevel.LOW

    def test_medium_range(self) -> None:
        assert RiskLevel.from_score(26) == RiskLevel.MEDIUM
        assert RiskLevel.from_score(50) == RiskLevel.MEDIUM

    def test_high_range(self) -> None:
        assert RiskLevel.from_score(51) == RiskLevel.HIGH
        assert RiskLevel.from_score(80) == RiskLevel.HIGH

    def test_critical_range(self) -> None:
        assert RiskLevel.from_score(81) == RiskLevel.CRITICAL
        assert RiskLevel.from_score(100) == RiskLevel.CRITICAL

    def test_zero_is_low(self) -> None:
        assert RiskLevel.from_score(0) == RiskLevel.LOW

    def test_negative_score_raises(self) -> None:
        with pytest.raises(InvalidScoreError):
            RiskLevel.from_score(-1)

    def test_over_100_raises(self) -> None:
        with pytest.raises(InvalidScoreError):
            RiskLevel.from_score(101)

    def test_labels_pt_br(self) -> None:
        assert RiskLevel.LOW.label_pt == "Seguro"
        assert RiskLevel.MEDIUM.label_pt == "Suspeito"
        assert RiskLevel.HIGH.label_pt == "Perigoso"
        assert RiskLevel.CRITICAL.label_pt == "Muito Perigoso"

    def test_labels_en(self) -> None:
        assert RiskLevel.LOW.label_en == "Safe"
        assert RiskLevel.MEDIUM.label_en == "Suspicious"
        assert RiskLevel.HIGH.label_en == "Dangerous"
        assert RiskLevel.CRITICAL.label_en == "Critical"


class TestIndicatorType:
    def test_all_types_exist(self) -> None:
        expected = {
            "ENTROPY",
            "IP_ADDRESS",
            "HOMOGLYPH",
            "PATH_DEPTH",
            "SUSPICIOUS_KEYWORD",
            "SUSPICIOUS_TLD",
            "NO_HTTPS",
            "PUNYCODE",
            "REDIRECT_CHAIN",
            "SSL_INVALID",
            "SUSPICIOUS_REDIRECT",
            "EXCESSIVE_SUBDOMAINS",
            "URL_SHORTENER",
            "GOOGLE_SAFE_BROWSING",
            "VIRUSTOTAL",
        }
        actual = {member.name for member in IndicatorType}
        assert expected == actual
