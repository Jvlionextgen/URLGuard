from datetime import datetime

from urlguard.application import AnalyzeURL
from urlguard.domain import (
    AnalysisResult,
    IndicatorType,
    RiskLevel,
    ThreatIndicator,
    URLComponents,
)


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


class FakeThreatIntelProvider:
    def __init__(self, indicators: list[ThreatIndicator] | None = None) -> None:
        self._indicators = indicators or []
        self.checked_urls: list[URLComponents] = []

    def check(self, url: URLComponents) -> list[ThreatIndicator]:
        self.checked_urls.append(url)
        return list(self._indicators)


class TestAnalyzeWithThreatIntel:
    def test_includes_threat_intel_indicators(self) -> None:
        threat_indicator = ThreatIndicator(
            indicator_type=IndicatorType.GOOGLE_SAFE_BROWSING,
            severity=RiskLevel.CRITICAL,
            weight=50,
            description="Google Safe Browsing: MALWARE",
        )
        provider = FakeThreatIntelProvider([threat_indicator])
        use_case = AnalyzeURL(threat_intel_providers=[provider])

        result = use_case.execute("https://evil.com")

        types = [i.indicator_type for i in result.indicators]
        assert IndicatorType.GOOGLE_SAFE_BROWSING in types

    def test_provider_receives_url(self) -> None:
        provider = FakeThreatIntelProvider()
        use_case = AnalyzeURL(threat_intel_providers=[provider])

        use_case.execute("https://example.com")

        assert len(provider.checked_urls) == 1
        assert provider.checked_urls[0].host == "example.com"

    def test_multiple_providers_combined(self) -> None:
        gsb = FakeThreatIntelProvider(
            [
                ThreatIndicator(
                    indicator_type=IndicatorType.GOOGLE_SAFE_BROWSING,
                    severity=RiskLevel.CRITICAL,
                    weight=50,
                    description="GSB hit",
                )
            ]
        )
        vt = FakeThreatIntelProvider(
            [
                ThreatIndicator(
                    indicator_type=IndicatorType.VIRUSTOTAL,
                    severity=RiskLevel.HIGH,
                    weight=40,
                    description="VT hit",
                )
            ]
        )
        use_case = AnalyzeURL(threat_intel_providers=[gsb, vt])

        result = use_case.execute("https://evil.com")

        types = [i.indicator_type for i in result.indicators]
        assert IndicatorType.GOOGLE_SAFE_BROWSING in types
        assert IndicatorType.VIRUSTOTAL in types

    def test_no_providers_works(self) -> None:
        use_case = AnalyzeURL()
        result = use_case.execute("https://google.com")
        assert result.url.host == "google.com"

    def test_provider_with_no_findings(self) -> None:
        provider = FakeThreatIntelProvider([])
        use_case = AnalyzeURL(threat_intel_providers=[provider])

        result = use_case.execute("https://google.com")

        types = [i.indicator_type for i in result.indicators]
        assert IndicatorType.GOOGLE_SAFE_BROWSING not in types
        assert IndicatorType.VIRUSTOTAL not in types

    def test_threat_intel_amplifies_score(self) -> None:
        threat_indicator = ThreatIndicator(
            indicator_type=IndicatorType.GOOGLE_SAFE_BROWSING,
            severity=RiskLevel.CRITICAL,
            weight=50,
            description="GSB hit",
        )
        without = AnalyzeURL()
        with_intel = AnalyzeURL(
            threat_intel_providers=[FakeThreatIntelProvider([threat_indicator])],
        )

        base_result = without.execute("https://google.com")
        intel_result = with_intel.execute("https://google.com")

        assert intel_result.score.value > base_result.score.value
