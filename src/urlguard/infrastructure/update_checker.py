from __future__ import annotations

import json
import urllib.request

from urlguard import __version__

_REPO = "Jvlionextgen/URLGuard"
_API_URL = f"https://api.github.com/repos/{_REPO}/releases/latest"


def check_for_update() -> tuple[str, str] | None:
    req = urllib.request.Request(_API_URL, headers={"User-Agent": "URLGuard"})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read())
            tag = data.get("tag_name", "").lstrip("v")
            if tag and tag != __version__:
                return tag, data.get("html_url", "")
    except Exception:
        return None
    return None
