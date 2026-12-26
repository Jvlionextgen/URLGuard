# Architecture

## Overview

URLGuard is a cybersecurity tool that analyzes URLs and identifies phishing indicators. It decomposes URLs into components, runs multiple analysis techniques, and produces a risk assessment with detailed indicators.

## Layer model (DDD)

```
Interface        (pywebview + HTML/CSS/JS)
     |
Application      (Use cases: AnalyzeURL, history use cases)
     |
Domain           (Entities, Value Objects, Domain Services, Repository Interfaces)
     |
Infrastructure   (storage, external threat APIs)
```

## Layers

### Domain (src/urlguard/domain/)

Pure business logic. Only Python stdlib, except `tldextract` for Public Suffix List lookups (required for correct domain parsing of multi-part TLDs like `.com.br`, `.co.uk`).

- **Entities**: `AnalysisResult` — the aggregate root produced by analyzing a URL
- **Value Objects**: `URLComponents` (scheme, host, path, query, fragment), `ThreatIndicator` (type, severity, description), `RiskScore` (0-100 with risk level)
- **Domain Services**: `PhishingAnalyzer` — orchestrates analysis techniques against parsed URL components
- **Repository Interfaces**: `AnalysisRepository` protocol — defines `save()` and `find_all()` for history persistence, implemented by `infrastructure/`
- **Protocols**: `NetworkChecker` — defines `check(url)` → list of `ThreatIndicator` for network-based checks (SSL, redirects), implemented by `infrastructure/`
- **Exceptions**: domain-specific errors (`InvalidURLError`, `InvalidScoreError`, `InvalidWeightError`, `AnalysisError`)

### Application (src/urlguard/application/)

Use case orchestration. Depends on `domain/` interfaces, never on `infrastructure/` directly.

- **AnalyzeURL**: single URL analysis use case — parses raw URL, runs `PhishingAnalyzer`, optionally merges network check indicators, optionally saves result via `AnalysisRepository`
- **GetAnalysisHistory**: retrieves all past analysis results from the repository
- **ClearHistory** / **DeleteAnalysis**: removes all history or a single analysis
- **ExportHistoryCSV**: serializes the full history to a CSV file

### Infrastructure (src/urlguard/infrastructure/)

Implements `domain/` interfaces. All I/O lives here.

- **InMemoryAnalysisRepository**: in-memory implementation of `AnalysisRepository` — useful for tests and sessions without persistence
- **JsonFileAnalysisRepository**: JSON file implementation of `AnalysisRepository` — persists analysis history to disk with serialization/deserialization
- **HttpNetworkChecker**: implements `NetworkChecker` — verifies SSL certificates and detects suspicious redirect chains using `httpx`; returns no indicators when the device is offline (connectivity check injected via `is_online`, so the skip is testable without real network state)
- **Connectivity**: `is_online()` — TCP probe to `8.8.8.8:53` used to decide whether network checks run at all
- **Threat intelligence**: `GoogleSafeBrowsingProvider` and `VirusTotalProvider` — optional external API checks enabled when API keys are configured in settings
- **Update checker**: `check_for_update()` — compares the running version against the latest GitHub Release and notifies the UI
- **Settings**: `JsonFileSettingsRepository` — persists API keys, language, and clipboard detection flag to `%LOCALAPPDATA%\URLGuard\settings.json`

### Interface (src/urlguard/interface/)

Entry points that wire the layers together.

- **app.py**: application entry point — creates pywebview window, wires use cases + repositories, starts the event loop
- **bridge.py**: `Bridge` class exposed via `window.pywebview.api` — translates JS calls to use case executions, serializes domain entities to JSON, and exposes settings, update checks, and native Win32 clipboard reads
- **web/index.html**: GHOST UI — monochromatic HTML/CSS/JS interface with cursor-following light effect, glassmorphism cards, all 4 screens (Scanner, Result, History, Settings)
- **i18n.py**: translation system for Portuguese/English support

## Dependency rules

- Interface depends on Application and Infrastructure (wiring only)
- Application depends on Domain interfaces
- Infrastructure implements Domain interfaces (dependency inversion)
- Domain has ZERO dependencies on other layers

## Data flow

### Single URL analysis

1. HTML frontend receives URL string from user input
2. JS calls `window.pywebview.api.analyze(url)` which invokes `Bridge.analyze()`
3. Bridge calls `AnalyzeURL` use case
3. Use case parses URL into `URLComponents` value object
4. Use case passes components to `PhishingAnalyzer` domain service
5. Analyzer runs each technique, collects `ThreatIndicator` list
6. Analyzer computes `RiskScore` from indicators
7. Analyzer builds `AnalysisResult` entity
8. Use case runs `NetworkChecker` (if configured; skipped entirely when offline), merges network indicators and recalculates score
9. Use case saves result to repository (if configured)
10. Bridge serializes `AnalysisResult` to dict, returns to JS
11. JS renders result screen with score, risk level, and indicators
12. JS calls `window.pywebview.api.get_history()` to refresh recent analyses
