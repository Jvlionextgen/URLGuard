from __future__ import annotations

import ssl
from collections.abc import Callable
from urllib.parse import urlparse

import httpx

from urlguard.domain import (
    IndicatorType,
    RiskLevel,
    ThreatIndicator,
    URLComponents,
)
from urlguard.infrastructure.connectivity import is_online

_MAX_REDIRECTS = 10
_REDIRECT_THRESHOLD = 3
_TIMEOUT = 10.0


class HttpNetworkChecker:
    def __init__(self, online: Callable[[], bool] = is_online) -> None:
        self._online = online

    def check(self, url: URLComponents) -> list[ThreatIndicator]:
        if not self._online():
            return []
        indicators: list[ThreatIndicator] = []
        indicators.extend(self._check_ssl(url))
        indicators.extend(self._check_redirects(url))
        return indicators

    def _check_ssl(self, url: URLComponents) -> list[ThreatIndicator]:
        if url.scheme != "https":
            return []
        try:
            with httpx.Client(verify=True, timeout=_TIMEOUT) as client:
                client.head(url.raw_url)
        except ssl.SSLCertVerificationError:
            return [
                ThreatIndicator(
                    indicator_type=IndicatorType.SSL_INVALID,
                    severity=RiskLevel.CRITICAL,
                    weight=40,
                    description="SSL certificate verification failed",
                )
            ]
        except httpx.ConnectError:
            return [
                ThreatIndicator(
                    indicator_type=IndicatorType.SSL_INVALID,
                    severity=RiskLevel.HIGH,
                    weight=30,
                    description="Could not establish secure connection",
                )
            ]
        except (httpx.TimeoutException, httpx.HTTPError):
            return []
        return []

    def _check_redirects(self, url: URLComponents) -> list[ThreatIndicator]:
        indicators: list[ThreatIndicator] = []
        try:
            with httpx.Client(
                follow_redirects=True,
                max_redirects=_MAX_REDIRECTS,
                timeout=_TIMEOUT,
                verify=False,
            ) as client:
                response = client.get(url.raw_url)

            redirect_count = len(response.history)
            if redirect_count >= _REDIRECT_THRESHOLD:
                indicators.append(
                    ThreatIndicator(
                        indicator_type=IndicatorType.REDIRECT_CHAIN,
                        severity=RiskLevel.HIGH,
                        weight=min(15 + redirect_count * 5, 35),
                        description=f"Excessive redirects ({redirect_count} hops)",
                    )
                )

            if response.history:
                final_host = urlparse(str(response.url)).hostname or ""
                original_host = url.host
                if final_host != original_host:
                    indicators.append(
                        ThreatIndicator(
                            indicator_type=IndicatorType.SUSPICIOUS_REDIRECT,
                            severity=RiskLevel.HIGH,
                            weight=25,
                            description=(
                                f"Redirects to different domain: {original_host} -> {final_host}"
                            ),
                        )
                    )

        except httpx.TooManyRedirects:
            indicators.append(
                ThreatIndicator(
                    indicator_type=IndicatorType.REDIRECT_CHAIN,
                    severity=RiskLevel.CRITICAL,
                    weight=40,
                    description=f"Redirect loop detected (>{_MAX_REDIRECTS} redirects)",
                )
            )
        except (httpx.TimeoutException, httpx.HTTPError):
            pass

        return indicators
