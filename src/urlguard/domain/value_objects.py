from __future__ import annotations

import ipaddress
import math
from collections import Counter
from dataclasses import dataclass
from urllib.parse import urlparse

from urlguard.domain.enums import IndicatorType, RiskLevel
from urlguard.domain.exceptions import InvalidURLError

_ALLOWED_SCHEMES = {"http", "https"}


@dataclass(frozen=True)
class URLComponents:
    scheme: str
    host: str
    path: str
    query: str
    fragment: str
    port: int | None
    raw_url: str

    @staticmethod
    def from_string(raw: str) -> URLComponents:
        if not raw:
            raise InvalidURLError("URL cannot be empty", raw_url=raw)

        parsed = urlparse(raw)

        if parsed.scheme not in _ALLOWED_SCHEMES:
            raise InvalidURLError(
                f"Scheme must be http or https, got '{parsed.scheme}'",
                raw_url=raw,
            )

        host = parsed.hostname or ""
        if not host:
            raise InvalidURLError("URL must have a host", raw_url=raw)

        return URLComponents(
            scheme=parsed.scheme,
            host=host,
            path=parsed.path,
            query=parsed.query,
            fragment=parsed.fragment,
            port=parsed.port,
            raw_url=raw,
        )

    @property
    def is_ip_address(self) -> bool:
        try:
            ipaddress.ip_address(self.host)
            return True
        except ValueError:
            return False

    @property
    def registered_domain(self) -> str:
        if self.is_ip_address:
            return self.host
        parts = self.host.split(".")
        if len(parts) >= 2:
            return ".".join(parts[-2:])
        return self.host

    @property
    def tld(self) -> str:
        if self.is_ip_address:
            return ""
        parts = self.host.split(".")
        return parts[-1] if parts else ""

    @property
    def path_depth(self) -> int:
        stripped = self.path.strip("/")
        if not stripped:
            return 0
        return len(stripped.split("/"))


@dataclass(frozen=True)
class ThreatIndicator:
    indicator_type: IndicatorType
    severity: RiskLevel
    weight: int
    description: str

    def __post_init__(self) -> None:
        if self.weight < 0 or self.weight > 100:
            raise ValueError(f"Weight must be 0-100, got {self.weight}")


@dataclass(frozen=True)
class RiskScore:
    value: int

    def __post_init__(self) -> None:
        if self.value < 0 or self.value > 100:
            raise ValueError(f"Score must be 0-100, got {self.value}")

    @property
    def risk_level(self) -> RiskLevel:
        return RiskLevel.from_score(self.value)

    @staticmethod
    def from_indicators(indicators: list[ThreatIndicator]) -> RiskScore:
        if not indicators:
            return RiskScore(value=0)

        base_sum = sum(i.weight for i in indicators)
        count = len(indicators)
        amplifier = 1.0 + (count - 1) * 0.15 if count > 1 else 1.0
        raw = base_sum * amplifier
        clamped = min(int(raw), 100)
        return RiskScore(value=clamped)

    @staticmethod
    def compute_entropy(text: str) -> float:
        if not text:
            return 0.0
        length = len(text)
        counts = Counter(text)
        return -sum(
            (c / length) * math.log2(c / length) for c in counts.values()
        )
