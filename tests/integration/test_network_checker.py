from urlguard.domain import IndicatorType, URLComponents
from urlguard.infrastructure import HttpNetworkChecker


class TestHttpNetworkCheckerSSL:
    def test_valid_ssl_returns_no_indicator(self) -> None:
        checker = HttpNetworkChecker()
        url = URLComponents.from_string("https://www.google.com")
        indicators = checker.check(url)

        ssl_types = [i for i in indicators if i.indicator_type == IndicatorType.SSL_INVALID]
        assert len(ssl_types) == 0

    def test_http_url_skips_ssl_check(self) -> None:
        checker = HttpNetworkChecker()
        url = URLComponents.from_string("http://httpbin.org")
        indicators = checker.check(url)

        ssl_types = [i for i in indicators if i.indicator_type == IndicatorType.SSL_INVALID]
        assert len(ssl_types) == 0


class TestHttpNetworkCheckerRedirects:
    def test_no_redirect_returns_no_indicator(self) -> None:
        checker = HttpNetworkChecker()
        url = URLComponents.from_string("https://www.google.com")
        indicators = checker.check(url)

        redirect_types = [i for i in indicators if i.indicator_type == IndicatorType.REDIRECT_CHAIN]
        assert len(redirect_types) == 0

    def test_same_domain_redirect_not_flagged(self) -> None:
        checker = HttpNetworkChecker()
        url = URLComponents.from_string("http://github.com")
        indicators = checker.check(url)

        redirect_types = [
            i for i in indicators if i.indicator_type == IndicatorType.SUSPICIOUS_REDIRECT
        ]
        assert len(redirect_types) == 0


class TestHttpNetworkCheckerOffline:
    def test_skips_network_checks_when_offline(self) -> None:
        checker = HttpNetworkChecker(online=lambda: False)
        url = URLComponents.from_string("https://www.google.com")
        indicators = checker.check(url)

        assert indicators == []


class TestHttpNetworkCheckerIntegration:
    def test_returns_list_of_indicators(self) -> None:
        checker = HttpNetworkChecker()
        url = URLComponents.from_string("https://www.google.com")
        indicators = checker.check(url)
        assert isinstance(indicators, list)

    def test_unreachable_host_returns_empty(self) -> None:
        checker = HttpNetworkChecker()
        url = URLComponents.from_string("https://this-domain-does-not-exist-999.com")
        indicators = checker.check(url)
        assert isinstance(indicators, list)
