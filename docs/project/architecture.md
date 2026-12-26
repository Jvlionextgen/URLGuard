# Architecture

## Overview

URLGuard is a cybersecurity tool that analyzes URLs and identifies phishing indicators. It decomposes URLs into components, runs multiple analysis techniques, and produces a risk assessment with detailed indicators.

## Layer model (DDD)

```
Interface        (PySide6 GUI)
     |
Application      (Use cases: AnalyzeURL, GetAnalysisHistory)
     |
Domain           (Entities, Value Objects, Domain Services, Repository Interfaces)
     |
Infrastructure   (storage, external threat APIs)
```

## Layers

### Domain (src/urlguard/domain/)

Pure business logic. Zero external dependencies — only Python stdlib.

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

### Infrastructure (src/urlguard/infrastructure/)

Implements `domain/` interfaces. All I/O lives here.

- **InMemoryAnalysisRepository**: in-memory implementation of `AnalysisRepository` — useful for tests and sessions without persistence
- **JsonFileAnalysisRepository**: JSON file implementation of `AnalysisRepository` — persists analysis history to disk with serialization/deserialization
- **HttpNetworkChecker**: implements `NetworkChecker` — verifies SSL certificates and detects suspicious redirect chains using `httpx`
- **External APIs**: threat intelligence integrations (future)

### Interface (src/urlguard/interface/)

Entry points that wire the layers together.

- **app.py**: application entry point — creates `QApplication`, wires use case + repository, launches main window
- **main_window.py**: `MainWindow` — PySide6 GUI orchestrating scan, history, and settings pages
- **page_builders.py**: builder functions for sidebar, scan page, history page, settings page
- **widgets.py**: reusable visual components — `ScoreGauge`, result cards, history rows, stat cards
- **icons.py**: custom QPainter widgets for brand identity (shield logo)
- **theme.py**: design system — color palette, risk color maps, global QSS stylesheet

## Dependency rules

- Interface depends on Application and Infrastructure (wiring only)
- Application depends on Domain interfaces
- Infrastructure implements Domain interfaces (dependency inversion)
- Domain has ZERO dependencies on other layers

## Data flow

### Single URL analysis

1. GUI receives URL string from user input
2. GUI calls `AnalyzeURL` use case
3. Use case parses URL into `URLComponents` value object
4. Use case passes components to `PhishingAnalyzer` domain service
5. Analyzer runs each technique, collects `ThreatIndicator` list
6. Analyzer computes `RiskScore` from indicators
7. Analyzer builds `AnalysisResult` entity
8. Use case runs `NetworkChecker` (if configured), merges network indicators and recalculates score
9. Use case saves result to repository (if configured)
9. GUI displays result card with score, risk level, and indicators
10. GUI calls `GetAnalysisHistory` to refresh history panel
