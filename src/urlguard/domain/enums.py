from enum import Enum

from urlguard.domain.exceptions import InvalidScoreError


class RiskLevel(Enum):
    LOW = ("Seguro", "Safe")
    MEDIUM = ("Suspeito", "Suspicious")
    HIGH = ("Perigoso", "Dangerous")
    CRITICAL = ("Muito Perigoso", "Critical")

    def __init__(self, label_pt: str, label_en: str) -> None:
        self.label_pt = label_pt
        self.label_en = label_en

    @staticmethod
    def from_score(score: int) -> "RiskLevel":
        if score < 0 or score > 100:
            raise InvalidScoreError(score)
        if score <= 29:
            return RiskLevel.LOW
        if score <= 69:
            return RiskLevel.MEDIUM
        if score <= 89:
            return RiskLevel.HIGH
        return RiskLevel.CRITICAL


class IndicatorType(Enum):
    ENTROPY = "entropy"
    IP_ADDRESS = "ip_address"
    HOMOGLYPH = "homoglyph"
    PATH_DEPTH = "path_depth"
    SUSPICIOUS_KEYWORD = "suspicious_keyword"
    SUSPICIOUS_TLD = "suspicious_tld"
    NO_HTTPS = "no_https"
    REDIRECT_CHAIN = "redirect_chain"
    SSL_INVALID = "ssl_invalid"
    SUSPICIOUS_REDIRECT = "suspicious_redirect"
    PUNYCODE = "punycode"
    EXCESSIVE_SUBDOMAINS = "excessive_subdomains"
    URL_SHORTENER = "url_shortener"
    GOOGLE_SAFE_BROWSING = "google_safe_browsing"
    VIRUSTOTAL = "virustotal"
