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

## Conventions

See `docs/project/conventions.md` for the full reference.

- PEP 8 naming: `snake_case` for functions/variables, `PascalCase` for classes
- Value objects are immutable `dataclass(frozen=True)` with validation in `__post_init__`
- Domain errors are custom exceptions, not generic `ValueError`
- Zero comments in code — rename until it reads clearly
- All code, docs, commits, issues, and PRs in English
- Max 300 lines per `.py` file — split when approaching

## TDD workflow

1. Write a failing test first (Red)
2. Write the minimum code to pass (Green)
3. Refactor while tests stay green (Refactor)

Domain tests (`tests/unit/`) must run without network, filesystem, or external services. Use fakes, not mocks, for repository interfaces.

## Documentation

| Change type | Docs required |
|-------------|---------------|
| New analysis technique | Update `docs/project/architecture.md` |
| Architecture change | ADR in `docs/adr/NNNN-<title>.md` |
| Discovery (approach that failed) | Learning in `docs/learnings/NNNN-<title>.md` |
| Bug fix only | No docs (describe in commit message) |
| Refactor only | No docs unless architecture changes |

## Agent skills

### Issue tracker

Issues are tracked in GitHub Issues (using the `gh` CLI). See `docs/agents/issue-tracker.md`.

### Domain docs

Single-context layout (one `GLOSSARY.md` + `docs/adr/` at root). See `docs/agents/domain.md`.
