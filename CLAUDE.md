# URLGuard

Cybersecurity tool that analyzes URLs and identifies phishing indicators and suspicious links.

## Stack

- Language: Python 3.12+
- Testing: pytest
- Linting: ruff
- Type checking: mypy (strict mode)
- Package config: pyproject.toml

## Commands

```bash
# Setup
python -m venv .venv
.venv/Scripts/activate       # Windows
pip install -e ".[dev]"

# Test
pytest                       # all tests
pytest tests/unit            # domain tests only (fast, no I/O)
pytest tests/integration     # infra tests (may hit network)
pytest --cov=src/urlguard    # with coverage

# Lint & type check
ruff check src/ tests/
ruff format src/ tests/
mypy src/
```

## Architecture

DDD (Domain-Driven Design) with four layers. See `docs/project/architecture.md`.

```
src/urlguard/
├── domain/           — entities, value objects, repository interfaces, domain services
├── application/      — use cases (orchestration, no business logic)
├── infrastructure/   — HTTP client, storage, external APIs
└── interface/        — CLI entry point
```

### Dependency rules

```
interface → application → domain
                ↑
infrastructure ─┘
```

- `domain/` has ZERO external dependencies. Pure Python only.
- `application/` depends on `domain/` interfaces, never on `infrastructure/` directly.
- `infrastructure/` implements `domain/` interfaces (dependency inversion).
- `interface/` wires everything together and calls `application/`.

## Conventions and code review

All conventions: `docs/project/conventions.md`. Enforce all rules during review.

TDD: Red → Green → Refactor. Domain tests (`tests/unit/`) must be pure — no network, no filesystem. Use fakes, not mocks.

Commits use inline `-m`, not heredocs (the commit hook parses `-m` directly).

## Documentation

When to update docs: see `CONTRIBUTING.md` → "Documentation updates".

## Agent skills

### Issue tracker

Issues are tracked in GitHub Issues (using the `gh` CLI). See `docs/agents/issue-tracker.md`.

### Domain docs

Single-context layout (one `GLOSSARY.md` + `docs/adr/` at root). See `docs/agents/domain.md`.
