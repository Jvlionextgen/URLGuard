# Architecture

## Overview

URLGuard is a cybersecurity tool that analyzes URLs and identifies phishing indicators. It decomposes URLs into components, runs multiple analysis techniques, and produces a risk assessment with detailed indicators.

## Layer model (DDD)

```
Interface        (CLI)
     |
Application      (Use cases: AnalyzeURL, BatchAnalysis)
     |
Domain           (Entities, Value Objects, Domain Services, Repository Interfaces)
     |
Infrastructure   (HTTP client, storage, external threat APIs)
```

## Layers

### Domain (src/urlguard/domain/)

Pure business logic. Zero external dependencies — only Python stdlib.

- **Entities**: `AnalysisResult` — the aggregate root produced by analyzing a URL
- **Value Objects**: `URLComponents` (scheme, host, path, query, fragment), `ThreatIndicator` (type, severity, description), `RiskScore` (0-100 with risk level)
- **Domain Services**: `PhishingAnalyzer` — orchestrates analysis techniques against parsed URL components
- **Repository Interfaces**: abstract base classes that `infrastructure/` implements
- **Exceptions**: domain-specific errors (`InvalidURLError`, `AnalysisError`)

### Application (src/urlguard/application/)

Use case orchestration. Depends on `domain/` interfaces, never on `infrastructure/` directly.

- **AnalyzeURL**: single URL analysis use case
- **BatchAnalysis**: multiple URLs in sequence

### Infrastructure (src/urlguard/infrastructure/)

Implements `domain/` interfaces. All I/O lives here.

- **URL resolver**: HTTP client for following redirects and checking liveness
- **Storage**: persistence for analysis results
- **External APIs**: threat intelligence integrations (future)

### Interface (src/urlguard/interface/)

Entry points that wire the layers together.

- **CLI**: command-line interface via argparse

## Dependency rules

- Interface depends on Application and Infrastructure (wiring only)
- Application depends on Domain interfaces
- Infrastructure implements Domain interfaces (dependency inversion)
- Domain has ZERO dependencies on other layers

## Data flow

### Single URL analysis

1. CLI receives URL string
2. CLI calls `AnalyzeURL` use case
3. Use case parses URL into `URLComponents` value object
4. Use case passes components to `PhishingAnalyzer` domain service
5. Analyzer runs each technique, collects `ThreatIndicator` list
6. Analyzer computes `RiskScore` from indicators
7. Use case builds `AnalysisResult` entity
8. CLI formats and displays result
