from __future__ import annotations

import re

from urlguard.domain.entities import AnalysisResult
from urlguard.domain.enums import IndicatorType, RiskLevel
from urlguard.domain.value_objects import RiskScore, ThreatIndicator, URLComponents

_SUSPICIOUS_KEYWORDS = {
    "login",
    "signin",
    "sign-in",
    "verify",
    "secure",
    "account",
    "update",
    "confirm",
    "password",
    "credential",
    "banking",
    "wallet",
    "suspend",
    "expire",
    "urgent",
    "authenticate",
}

_SUSPICIOUS_TLDS = {
    "xyz",
    "tk",
    "ml",
    "ga",
    "cf",
    "gq",
    "top",
    "buzz",
    "club",
    "work",
    "click",
    "link",
    "info",
    "zip",
    "mov",
}

_ENTROPY_THRESHOLD = 3.5
_PATH_DEPTH_THRESHOLD = 4

_HOMOGLYPH_MAP: dict[str, str] = {
    "0": "o",
    "1": "l",
    "3": "e",
    "4": "a",
    "5": "s",
    "7": "t",
    "8": "b",
    "@": "a",
    "!": "i",
}

_HOMOGLYPH_PATTERN = re.compile(r"[" + re.escape("".join(_HOMOGLYPH_MAP.keys())) + r"]")

_SUBDOMAIN_THRESHOLD = 3

_URL_SHORTENERS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "is.gd",
    "v.gd",
    "ow.ly",
    "buff.ly",
    "rb.gy",
    "shorturl.at",
    "cutt.ly",
}


class PhishingAnalyzer:
    @staticmethod
    def analyze(url: URLComponents) -> AnalysisResult:
        indicators: list[ThreatIndicator] = []

        indicators.extend(_check_no_https(url))
        indicators.extend(_check_ip_address(url))
        indicators.extend(_check_suspicious_keywords(url))
        indicators.extend(_check_suspicious_tld(url))
        indicators.extend(_check_path_depth(url))
        indicators.extend(_check_entropy(url))
        indicators.extend(_check_homoglyphs(url))
        indicators.extend(_check_punycode(url))
        indicators.extend(_check_excessive_subdomains(url))
        indicators.extend(_check_url_shortener(url))

        score = RiskScore.from_indicators(indicators)

        return AnalysisResult(url=url, indicators=indicators, score=score)


def _check_no_https(url: URLComponents) -> list[ThreatIndicator]:
    if url.scheme != "https":
        return [
            ThreatIndicator(
                indicator_type=IndicatorType.NO_HTTPS,
                severity=RiskLevel.MEDIUM,
                weight=20,
                description=f"Connection is not encrypted (using {url.scheme})",
            )
        ]
    return []


def _check_ip_address(url: URLComponents) -> list[ThreatIndicator]:
    if url.is_ip_address:
        return [
            ThreatIndicator(
                indicator_type=IndicatorType.IP_ADDRESS,
                severity=RiskLevel.HIGH,
                weight=25,
                description=f"Host is an IP address ({url.host}) instead of a domain name",
            )
        ]
    return []


def _check_suspicious_keywords(url: URLComponents) -> list[ThreatIndicator]:
    text = f"{url.host}/{url.path}".lower()
    found = [kw for kw in _SUSPICIOUS_KEYWORDS if kw in text]
    if found:
        return [
            ThreatIndicator(
                indicator_type=IndicatorType.SUSPICIOUS_KEYWORD,
                severity=RiskLevel.MEDIUM,
                weight=min(15 + len(found) * 5, 35),
                description=f"Suspicious keywords found: {', '.join(sorted(found))}",
            )
        ]
    return []


def _check_suspicious_tld(url: URLComponents) -> list[ThreatIndicator]:
    if url.tld.lower() in _SUSPICIOUS_TLDS:
        return [
            ThreatIndicator(
                indicator_type=IndicatorType.SUSPICIOUS_TLD,
                severity=RiskLevel.MEDIUM,
                weight=15,
                description=f"Uncommon TLD '.{url.tld}' often used in phishing",
            )
        ]
    return []


def _check_path_depth(url: URLComponents) -> list[ThreatIndicator]:
    if url.path_depth >= _PATH_DEPTH_THRESHOLD:
        return [
            ThreatIndicator(
                indicator_type=IndicatorType.PATH_DEPTH,
                severity=RiskLevel.LOW,
                weight=10,
                description=f"Deep URL path ({url.path_depth} levels) may hide malicious content",
            )
        ]
    return []


def _check_entropy(url: URLComponents) -> list[ThreatIndicator]:
    hostname_without_tld = url.host.rsplit(".", 1)[0] if "." in url.host else url.host
    entropy = RiskScore.compute_entropy(hostname_without_tld)
    if entropy >= _ENTROPY_THRESHOLD:
        return [
            ThreatIndicator(
                indicator_type=IndicatorType.ENTROPY,
                severity=RiskLevel.MEDIUM,
                weight=20,
                description=(
                    f"High entropy in hostname ({entropy:.1f} bits)"
                    " suggests random/generated domain"
                ),
            )
        ]
    return []


def _check_homoglyphs(url: URLComponents) -> list[ThreatIndicator]:
    hostname_without_tld = url.host.rsplit(".", 1)[0] if "." in url.host else url.host
    if _HOMOGLYPH_PATTERN.search(hostname_without_tld):
        return [
            ThreatIndicator(
                indicator_type=IndicatorType.HOMOGLYPH,
                severity=RiskLevel.HIGH,
                weight=30,
                description=(
                    f"Hostname '{url.host}' contains characters"
                    " that imitate letters (homoglyph attack)"
                ),
            )
        ]
    return []


def _check_punycode(url: URLComponents) -> list[ThreatIndicator]:
    if url.is_ip_address:
        return []
    labels = url.host.split(".")
    if any(label.startswith("xn--") for label in labels):
        return [
            ThreatIndicator(
                indicator_type=IndicatorType.PUNYCODE,
                severity=RiskLevel.HIGH,
                weight=30,
                description=(
                    f"Domain '{url.host}' uses punycode"
                    " (internationalized characters that may imitate real domains)"
                ),
            )
        ]
    return []


def _check_excessive_subdomains(url: URLComponents) -> list[ThreatIndicator]:
    if url.is_ip_address:
        return []
    rd = url.registered_domain
    prefix = url.host[: -len(rd) - 1] if url.host.endswith(rd) and len(url.host) > len(rd) else ""
    subdomain_count = len(prefix.split(".")) if prefix else 0
    if subdomain_count >= _SUBDOMAIN_THRESHOLD:
        return [
            ThreatIndicator(
                indicator_type=IndicatorType.EXCESSIVE_SUBDOMAINS,
                severity=RiskLevel.MEDIUM,
                weight=15,
                description=(f"Excessive subdomains ({subdomain_count}) may hide the real domain"),
            )
        ]
    return []


def _check_url_shortener(url: URLComponents) -> list[ThreatIndicator]:
    if url.host.lower() in _URL_SHORTENERS:
        return [
            ThreatIndicator(
                indicator_type=IndicatorType.URL_SHORTENER,
                severity=RiskLevel.MEDIUM,
                weight=20,
                description=(f"URL shortener '{url.host}' hides the real destination"),
            )
        ]
    return []
