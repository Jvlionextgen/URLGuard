# Environment

## Toolchain

| Tool | Version | Notes |
|------|---------|-------|
| Python | 3.12+ | Main language |
| pytest | 8.0+ | Test framework |
| ruff | 0.8+ | Linter and formatter |
| mypy | 1.13+ | Static type checker (strict mode) |
| pip | latest | Package manager |
| git | latest | Version control |
| gh | latest | GitHub CLI |

## Setup

```bash
python -m venv .venv
.venv/Scripts/activate       # Windows
pip install -e ".[dev]"
```

## Commands

### Test

```bash
pytest                              # all tests
pytest tests/unit/                  # domain tests only (fast, no I/O)
pytest tests/integration/           # infra tests (may hit network)
pytest --cov=src/urlguard           # with coverage report
pytest -x                           # stop at first failure
```

### Lint

```bash
ruff check src/ tests/              # lint
ruff format src/ tests/             # format
ruff format --check src/ tests/     # format check (CI)
```

### Type check

```bash
mypy src/                           # strict mode
```

### Run

```bash
urlguard analyze https://example.com
```

## CI

GitHub Actions runs on every push and on pull requests:
- **test**: pytest on Python 3.12
- **lint**: ruff check + ruff format --check
- **typecheck**: mypy src/

## QA host

QA runs on the developer's PC (Windows 11). The QA agent's first command identifies the host.

Commands will be registered here as they are validated:

<!-- Add validated QA commands below -->
