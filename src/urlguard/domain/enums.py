from enum import Enum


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
            raise ValueError(f"Score must be 0-100, got {score}")
        if score <= 25:
            return RiskLevel.LOW
        if score <= 50:
            return RiskLevel.MEDIUM
        if score <= 80:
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
