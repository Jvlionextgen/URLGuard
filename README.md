# URLGuard

[![CI](https://github.com/Jvlionextgen/URLGuard/actions/workflows/ci.yml/badge.svg)](https://github.com/Jvlionextgen/URLGuard/actions/workflows/ci.yml)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)
![Ruff](https://img.shields.io/badge/linter-ruff-yellow)
![Mypy strict](https://img.shields.io/badge/mypy-strict-blue)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)

A Windows desktop app that scores URLs for phishing risk. Paste a link, get a 0-100 risk score with a breakdown of what looks suspicious and why.

> **Note:** The app interface is in Brazilian Portuguese. English translations are provided in parentheses where UI text is referenced.

![URLGuard result screen showing a dangerous URL analysis](docs/images/result-dangerous.png)

## Table of Contents

- [Features](#features)
- [Screenshots](#screenshots)
- [Download](#download)
- [How scoring works](#how-scoring-works)
- [Limitations](#limitations)
- [Privacy](#privacy)
- [Built with](#built-with)
- [Run from source](#run-from-source)
- [Project structure](#project-structure)
- [Contributing](#contributing)
- [Security](#security)
- [License](#license)

## Features

- **Phishing analysis** - 13 checks covering URL structure, SSL certificates, and redirect behavior
- **Risk scoring** - Composite 0-100 score with four severity levels (Safe, Suspicious, Dangerous, Critical)
- **Analysis history** - Search, filter, and export past analyses to CSV
- **Threat intelligence** - Optional Google Safe Browsing and VirusTotal integration (bring your own API keys)
- **Clipboard detection** - Automatically detects links copied to the clipboard (can be disabled in settings)
- **Offline analysis** - Core URL checks work without an internet connection; network checks are skipped when offline
- **Update notifications** - Checks GitHub Releases on startup and notifies you when a new version is available

## Screenshots

| | |
|---|---|
| ![Scanner screen](docs/images/scanner.png) **Scanner** - Main screen where you paste or type a URL | ![Analysis in progress](docs/images/analyzing.png) **Analyzing** - Live progress as each check runs |
| ![Safe result](docs/images/result-safe.png) **Safe result** - Clean URL with no phishing indicators | ![History screen](docs/images/history.png) **History** - Past analyses with search and filters |
| ![Settings screen](docs/images/settings.png) **Settings** - API keys, clipboard detection, and privacy options | ![Dangerous result](docs/images/result-dangerous.png) **Dangerous result** - URL flagged with multiple phishing indicators |

## Download

There are no published releases yet. To run URLGuard, build it from source (see [Run from source](#run-from-source) below).

### Requirements

- Windows 10 or later
- [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/en-us/microsoft-edge/webview2/) (included in Windows 11; may need to be installed on Windows 10)

### SmartScreen warning

The `.exe` is not code-signed. When you first run it, Windows SmartScreen may show "Windows protected your PC." Click **More info** then **Run anyway**.

## How scoring works

### Risk levels

| Score | Level | UI label |
|-------|-------|----------|
| 0 - 29 | Safe | "Seguro" |
| 30 - 69 | Suspicious | "Suspeito" |
| 70 - 89 | Dangerous | "Perigoso" |
| 90 - 100 | Critical | "Muito Perigoso" |

### Signals

Each check that finds something suspicious adds weight to the total score. When multiple signals are found, an amplifier is applied: `1.0 + (count - 1) * 0.15` for each additional signal. The final score is capped at 100.

| Signal | What it detects | Weight | Needs internet |
|--------|----------------|--------|----------------|
| No HTTPS | URL uses `http://` instead of `https://` | 20 | No |
| IP address | Host is an IP address instead of a domain name | 25 | No |
| Suspicious keywords | Words like `login`, `verify`, `password` in the URL | 20 - 35 | No |
| Suspicious TLD | Domain extensions often used in phishing (`.xyz`, `.tk`, `.zip`, etc.) | 15 | No |
| Deep path | URL path has 4 or more levels | 10 | No |
| High entropy | Hostname looks randomly generated (entropy >= 3.5 bits) | 20 | No |
| Homoglyph | Characters that imitate letters (`0` for `o`, `1` for `l`, etc.) | 30 | No |
| Punycode | Internationalized domain name that may imitate a real domain | 30 | No |
| Excessive subdomains | 3 or more subdomains used to hide the real domain | 15 | No |
| URL shortener | Known shortener services (`bit.ly`, `t.co`, etc.) that hide the real destination | 20 | No |
| Invalid SSL | SSL certificate verification failed or connection refused | 30 - 40 | Yes |
| Redirect chain | 3 or more HTTP redirects | 30 - 40 | Yes |
| Suspicious redirect | Final destination is a different domain than the original URL | 25 | Yes |

<details>
<summary>Optional: Threat intelligence providers</summary>

If you add API keys in Settings ("Configurações"), two additional checks are enabled:

| Signal | Source | Weight |
|--------|--------|--------|
| Google Safe Browsing | Google Safe Browsing API v4 | 50 |
| VirusTotal | VirusTotal URL scan API v3 | 25 - 50 |

These checks send the URL to the respective service. Without API keys, they are not used and no data is sent to these services.

</details>

## Limitations

- **"Safe" does not mean the site is safe.** A score of 0 means no phishing indicators were found in the URL structure, not that the site is trustworthy. A well-crafted phishing page on a clean domain will score low.
- **No malware scanning.** URLGuard analyzes URL patterns. It does not download, scan, or sandbox the page content.
- **Static analysis only.** The app does not render the target page or analyze its HTML, JavaScript, or visual content.
- **Network checks depend on reachability.** SSL and redirect checks require the target server to respond within 10 seconds. When the device is offline these checks are skipped; when it is online but the server is unreachable, the SSL check reports the failed connection.
- **Windows only.** The app uses Win32 APIs (clipboard, window management) and WebView2, which are Windows-specific.
- **No browser extension.** Links must be pasted or typed into the app manually, or detected via clipboard.

## Privacy

### What stays on your computer

- **Analysis history** - Stored in `%LOCALAPPDATA%\URLGuard\history.json`. Cleared with the "Limpar" (Clear) button in History.
- **Settings** - Stored in `%LOCALAPPDATA%\URLGuard\settings.json`. Includes language preference and API keys (if entered).
- **No telemetry.** The app does not phone home, track usage, or send analytics.

### What is sent over the network

During analysis, **if the device is online**, the app makes HTTP requests to the target URL itself:

1. **SSL check** - An HTTPS HEAD request to verify the SSL certificate
2. **Redirect check** - An HTTP GET request (following up to 10 redirects) to detect redirect chains

These requests go directly to the URL being analyzed. The request identifies itself as an HTTP client (httpx), not as a browser.

If you configure **API keys** in Settings:
- The analyzed URL is sent to the **Google Safe Browsing API** (`safebrowsing.googleapis.com`)
- The analyzed URL is sent to the **VirusTotal API** (`virustotal.com`)

Without API keys, no data is sent to any third-party service.

### Connectivity check

On each analysis, the app checks if the device is online by opening a TCP connection to `8.8.8.8:53` (Google DNS). No data is sent in this connection.

### Update check

The app checks for new versions via the GitHub Releases API (`api.github.com`). This request contains no personal data.

### Clipboard detection

When enabled (default), the app checks the clipboard whenever the window gains focus (opened or brought to the front) to detect copied links. This happens locally through the Windows API; clipboard contents are never sent anywhere. To disable it, go to Settings > "Privacidade" (Privacy) and turn off "Detectar links copiados" (Detect copied links).

## Built with

| Technology | Purpose |
|------------|---------|
| [Python 3.12](https://www.python.org/) | Core language |
| [pywebview](https://pywebview.flowrl.com/) | Desktop window with embedded web UI |
| [httpx](https://www.python-httpx.org/) | HTTP client for SSL and redirect checks |
| [tldextract](https://github.com/john-googler/tldextract) | Domain parsing and TLD extraction |
| [PyInstaller](https://pyinstaller.org/) | Packaging into a standalone `.exe` |
| [Inno Setup](https://jrsoftware.org/isinfo.php) | Windows installer |
| [pytest](https://docs.pytest.org/) | Testing (127 unit + integration tests) |
| [ruff](https://docs.astral.sh/ruff/) | Linting and formatting |
| [mypy](https://mypy-lang.org/) | Static type checking (strict mode) |

## Run from source

### Prerequisites

- Python 3.12 or later
- pip
- git

### Clone

```bash
git clone https://github.com/Jvlionextgen/URLGuard.git
cd URLGuard
```

### Install

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[gui,dev]"
```

### Run

```bash
python -m urlguard.interface.app
```

### Test

```bash
pytest tests/unit          # 127 unit tests, no network
pytest                     # all tests (unit + integration)
```

### Lint

```bash
ruff check src/ tests/
ruff format --check src/ tests/
mypy src/
```

### Build the executable

```bash
pip install pyinstaller

# EXE only
python -m PyInstaller URLGuard.spec --noconfirm

# EXE + Windows installer (requires Inno Setup 6)
python scripts/build.py --installer
```

The output is `dist/URLGuard.exe` (and `dist/URLGuard-Setup.exe` when using `--installer`).

## Project structure

```
URLGuard/
├── src/urlguard/
│   ├── domain/           # Entities, value objects, enums, service rules
│   ├── application/      # Use cases (AnalyzeURL, GetHistory, ExportCSV, ...)
│   ├── infrastructure/   # JSON file storage, HTTP checks, threat intel APIs
│   └── interface/        # pywebview app, JS/HTML/CSS frontend, Python-JS bridge
├── tests/
│   ├── unit/             # Pure domain tests (no I/O)
│   └── integration/      # Repository and network tests
├── docs/
│   ├── project/          # Architecture and conventions
│   ├── adr/              # Architecture decision records
│   └── images/           # Screenshots for this README
├── installer/
│   └── urlguard.iss      # Inno Setup script for the Windows installer
├── scripts/
│   └── build.py          # Builds the EXE (and optionally the installer)
├── pyproject.toml        # Dependencies and tool config
├── URLGuard.spec         # PyInstaller build spec
└── CONTRIBUTING.md       # Branch workflow, PR rules, dev setup
```

The codebase follows Domain-Driven Design with four layers: `domain` (business rules, no dependencies) -> `application` (use cases) -> `infrastructure` (external integrations) -> `interface` (UI). Each layer depends only inward.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for branch workflow, PR requirements, and development setup.

## Security

URLGuard is a defensive tool for analyzing URLs. If you find a security vulnerability in the app itself, please open a GitHub issue.

### Out of scope

This project does not accept contributions related to phishing kit generation, credential harvesting, DDoS tooling, or exploit development.

## License

This project does not have a license yet. Without a license, the default copyright applies: the code can be viewed but not reused, modified, or distributed. If you want to add a license, common choices for open-source projects are:

- **MIT** - Permissive. Anyone can use, modify, and distribute with attribution. No warranty.
- **Apache 2.0** - Like MIT but includes an explicit patent grant and requires stating changes.
- **GPL 3.0** - Copyleft. Derivative works must also be open-source under GPL.
