import pytest

from urlguard.domain.exceptions import InvalidURLError
from urlguard.domain.value_objects import URLComponents


class TestURLComponentsParsing:
    def test_parses_full_url(self) -> None:
        url = URLComponents.from_string("https://example.com/path?q=1#section")
        assert url.scheme == "https"
        assert url.host == "example.com"
        assert url.path == "/path"
        assert url.query == "q=1"
        assert url.fragment == "section"

    def test_parses_minimal_url(self) -> None:
        url = URLComponents.from_string("http://example.com")
        assert url.scheme == "http"
        assert url.host == "example.com"
        assert url.path == ""
        assert url.query == ""
        assert url.fragment == ""

    def test_parses_url_with_port(self) -> None:
        url = URLComponents.from_string("http://example.com:8080/api")
        assert url.host == "example.com"
        assert url.port == 8080

    def test_port_defaults_to_none(self) -> None:
        url = URLComponents.from_string("https://example.com")
        assert url.port is None

    def test_parses_subdomain(self) -> None:
        url = URLComponents.from_string("https://login.bank.example.com/auth")
        assert url.host == "login.bank.example.com"

    def test_extracts_registered_domain(self) -> None:
        url = URLComponents.from_string("https://login.example.com/auth")
        assert url.registered_domain == "example.com"

    def test_extracts_tld(self) -> None:
        url = URLComponents.from_string("https://example.xyz/page")
        assert url.tld == "xyz"

    def test_detects_ip_address_host(self) -> None:
        url = URLComponents.from_string("http://192.168.1.1/admin")
        assert url.is_ip_address is True

    def test_non_ip_host(self) -> None:
        url = URLComponents.from_string("https://example.com")
        assert url.is_ip_address is False

    def test_path_depth(self) -> None:
        url = URLComponents.from_string("https://example.com/a/b/c/d")
        assert url.path_depth == 4

    def test_path_depth_zero_for_root(self) -> None:
        url = URLComponents.from_string("https://example.com")
        assert url.path_depth == 0


class TestURLComponentsValidation:
    def test_rejects_empty_string(self) -> None:
        with pytest.raises(InvalidURLError):
            URLComponents.from_string("")

    def test_rejects_no_scheme(self) -> None:
        with pytest.raises(InvalidURLError):
            URLComponents.from_string("example.com")

    def test_rejects_no_host(self) -> None:
        with pytest.raises(InvalidURLError):
            URLComponents.from_string("https://")

    def test_rejects_non_http_scheme(self) -> None:
        with pytest.raises(InvalidURLError):
            URLComponents.from_string("ftp://example.com")


class TestURLComponentsImmutability:
    def test_is_frozen(self) -> None:
        url = URLComponents.from_string("https://example.com")
        with pytest.raises(AttributeError):
            url.host = "evil.com"  # type: ignore[misc]


class TestURLComponentsEquality:
    def test_same_url_is_equal(self) -> None:
        a = URLComponents.from_string("https://example.com/path")
        b = URLComponents.from_string("https://example.com/path")
        assert a == b

    def test_different_url_is_not_equal(self) -> None:
        a = URLComponents.from_string("https://example.com")
        b = URLComponents.from_string("https://evil.com")
        assert a != b
