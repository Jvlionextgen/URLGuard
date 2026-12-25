from urlguard.domain import IndicatorType, PhishingAnalyzer, RiskLevel, URLComponents


def _analyze(raw_url: str) -> list[IndicatorType]:
    components = URLComponents.from_string(raw_url)
    result = PhishingAnalyzer.analyze(components)
    return [i.indicator_type for i in result.indicators]


class TestNoHTTPS:
    def test_flags_http(self) -> None:
        assert IndicatorType.NO_HTTPS in _analyze("http://example.com")

    def test_does_not_flag_https(self) -> None:
        assert IndicatorType.NO_HTTPS not in _analyze("https://example.com")


class TestIPAddress:
    def test_flags_ip_host(self) -> None:
        assert IndicatorType.IP_ADDRESS in _analyze("http://192.168.1.1/login")

    def test_does_not_flag_domain(self) -> None:
        assert IndicatorType.IP_ADDRESS not in _analyze("https://example.com")


class TestSuspiciousKeywords:
    def test_flags_login_in_path(self) -> None:
        assert IndicatorType.SUSPICIOUS_KEYWORD in _analyze("https://example.com/login/verify")

    def test_flags_signin_in_host(self) -> None:
        assert IndicatorType.SUSPICIOUS_KEYWORD in _analyze("https://signin-example.com/page")

    def test_flags_account_update(self) -> None:
        assert IndicatorType.SUSPICIOUS_KEYWORD in _analyze("https://example.com/account/update")

    def test_does_not_flag_clean_url(self) -> None:
        assert IndicatorType.SUSPICIOUS_KEYWORD not in _analyze("https://example.com/about")


class TestSuspiciousTLD:
    def test_flags_xyz(self) -> None:
        assert IndicatorType.SUSPICIOUS_TLD in _analyze("https://example.xyz")

    def test_flags_tk(self) -> None:
        assert IndicatorType.SUSPICIOUS_TLD in _analyze("https://example.tk")

    def test_does_not_flag_com(self) -> None:
        assert IndicatorType.SUSPICIOUS_TLD not in _analyze("https://example.com")

    def test_does_not_flag_org(self) -> None:
        assert IndicatorType.SUSPICIOUS_TLD not in _analyze("https://example.org")


class TestPathDepth:
    def test_flags_deep_path(self) -> None:
        assert IndicatorType.PATH_DEPTH in _analyze("https://example.com/a/b/c/d/e/login")

    def test_does_not_flag_shallow_path(self) -> None:
        assert IndicatorType.PATH_DEPTH not in _analyze("https://example.com/about")


class TestEntropy:
    def test_flags_high_entropy_host(self) -> None:
        assert IndicatorType.ENTROPY in _analyze("https://x7k9m2p4q8r1s3t5.com/page")

    def test_does_not_flag_normal_host(self) -> None:
        assert IndicatorType.ENTROPY not in _analyze("https://google.com")


class TestHomoglyph:
    def test_flags_zero_for_o(self) -> None:
        assert IndicatorType.HOMOGLYPH in _analyze("https://g00gle.com")

    def test_flags_one_for_l(self) -> None:
        assert IndicatorType.HOMOGLYPH in _analyze("https://paypa1.com")

    def test_does_not_flag_clean_domain(self) -> None:
        assert IndicatorType.HOMOGLYPH not in _analyze("https://example.com")


class TestPunycode:
    def test_flags_punycode_domain(self) -> None:
        assert IndicatorType.PUNYCODE in _analyze("https://xn--pypal-4ve.com")

    def test_does_not_flag_normal_domain(self) -> None:
        assert IndicatorType.PUNYCODE not in _analyze("https://google.com")

    def test_flags_punycode_subdomain(self) -> None:
        assert IndicatorType.PUNYCODE in _analyze("https://xn--ggle-0nda.example.com")


class TestExcessiveSubdomains:
    def test_flags_many_subdomains(self) -> None:
        assert IndicatorType.EXCESSIVE_SUBDOMAINS in _analyze("https://login.secure.bank.evil.com")

    def test_does_not_flag_www_subdomain(self) -> None:
        assert IndicatorType.EXCESSIVE_SUBDOMAINS not in _analyze("https://www.google.com")

    def test_does_not_flag_single_subdomain(self) -> None:
        assert IndicatorType.EXCESSIVE_SUBDOMAINS not in _analyze("https://mail.google.com")


class TestURLShortener:
    def test_flags_bitly(self) -> None:
        assert IndicatorType.URL_SHORTENER in _analyze("https://bit.ly/abc123")

    def test_flags_tinyurl(self) -> None:
        assert IndicatorType.URL_SHORTENER in _analyze("https://tinyurl.com/xyz")

    def test_does_not_flag_normal_domain(self) -> None:
        assert IndicatorType.URL_SHORTENER not in _analyze("https://google.com")


class TestCombinedAnalysis:
    def test_phishing_url_has_multiple_indicators(self) -> None:
        indicators = _analyze("http://g00gle-login.xyz/verify/account/secure/auth")
        assert IndicatorType.NO_HTTPS in indicators
        assert IndicatorType.HOMOGLYPH in indicators
        assert IndicatorType.SUSPICIOUS_KEYWORD in indicators
        assert IndicatorType.SUSPICIOUS_TLD in indicators

    def test_phishing_url_scores_high(self) -> None:
        components = URLComponents.from_string("http://g00gle-login.xyz/verify/account/secure/auth")
        result = PhishingAnalyzer.analyze(components)
        assert result.score.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL)

    def test_safe_url_scores_low(self) -> None:
        components = URLComponents.from_string("https://google.com")
        result = PhishingAnalyzer.analyze(components)
        assert result.score.risk_level == RiskLevel.LOW

    def test_analysis_result_has_url(self) -> None:
        components = URLComponents.from_string("https://example.com")
        result = PhishingAnalyzer.analyze(components)
        assert result.url == components
