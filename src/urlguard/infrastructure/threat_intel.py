from __future__ import annotations

import httpx

from urlguard.domain import IndicatorType, RiskLevel, ThreatIndicator, URLComponents

_TIMEOUT = 10.0

_GSB_URL = "https://safebrowsing.googleapis.com/v4/threatMatches:find"

_VT_URL = "https://www.virustotal.com/api/v3/urls"

_VT_THREAT_LABELS: dict[str, tuple[RiskLevel, str]] = {
    "malicious": (RiskLevel.CRITICAL, "flagged as malicious"),
    "suspicious": (RiskLevel.HIGH, "flagged as suspicious"),
    "phishing": (RiskLevel.CRITICAL, "flagged as phishing"),
    "malware": (RiskLevel.CRITICAL, "flagged as malware"),
}


class GoogleSafeBrowsingProvider:
    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    def check(self, url: URLComponents) -> list[ThreatIndicator]:
        payload = {
            "client": {"clientId": "urlguard", "clientVersion": "1.0.0"},
            "threatInfo": {
                "threatTypes": [
                    "MALWARE",
                    "SOCIAL_ENGINEERING",
                    "UNWANTED_SOFTWARE",
                    "POTENTIALLY_HARMFUL_APPLICATION",
                ],
                "platformTypes": ["ANY_PLATFORM"],
                "threatEntryTypes": ["URL"],
                "threatEntries": [{"url": url.raw_url}],
            },
        }
        try:
            with httpx.Client(timeout=_TIMEOUT) as client:
                response = client.post(
                    _GSB_URL,
                    params={"key": self._api_key},
                    json=payload,
                )
                response.raise_for_status()
                data = response.json()
        except (httpx.HTTPError, ValueError):
            return []

        matches = data.get("matches", [])
        if not matches:
            return []

        threat_types = sorted({m.get("threatType", "UNKNOWN") for m in matches})
        return [
            ThreatIndicator(
                indicator_type=IndicatorType.GOOGLE_SAFE_BROWSING,
                severity=RiskLevel.CRITICAL,
                weight=50,
                description=(f"Google Safe Browsing: {', '.join(threat_types)}"),
            )
        ]


class VirusTotalProvider:
    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    def check(self, url: URLComponents) -> list[ThreatIndicator]:
        try:
            with httpx.Client(timeout=_TIMEOUT) as client:
                scan_response = client.post(
                    _VT_URL,
                    headers={"x-apikey": self._api_key},
                    data={"url": url.raw_url},
                )
                scan_response.raise_for_status()
                analysis_id = scan_response.json()["data"]["id"]

                result_response = client.get(
                    f"https://www.virustotal.com/api/v3/analyses/{analysis_id}",
                    headers={"x-apikey": self._api_key},
                )
                result_response.raise_for_status()
                data = result_response.json()
        except (httpx.HTTPError, KeyError, ValueError):
            return []

        stats = data.get("data", {}).get("attributes", {}).get("stats", {})
        malicious = stats.get("malicious", 0)
        suspicious = stats.get("suspicious", 0)

        if malicious == 0 and suspicious == 0:
            return []

        total_flags = malicious + suspicious
        if malicious >= 5:
            severity = RiskLevel.CRITICAL
            weight = 50
        elif malicious >= 1:
            severity = RiskLevel.HIGH
            weight = 40
        else:
            severity = RiskLevel.MEDIUM
            weight = 25

        return [
            ThreatIndicator(
                indicator_type=IndicatorType.VIRUSTOTAL,
                severity=severity,
                weight=weight,
                description=(
                    f"VirusTotal: {total_flags} engine(s) flagged this URL"
                    f" ({malicious} malicious, {suspicious} suspicious)"
                ),
            )
        ]
