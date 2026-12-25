from __future__ import annotations

from typing import Protocol

from urlguard.domain.value_objects import ThreatIndicator, URLComponents


class NetworkChecker(Protocol):
    def check(self, url: URLComponents) -> list[ThreatIndicator]: ...


class ThreatIntelligenceProvider(Protocol):
    def check(self, url: URLComponents) -> list[ThreatIndicator]: ...
