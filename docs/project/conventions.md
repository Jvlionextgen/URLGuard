# Conventions

## Naming

| Element | Convention | Example |
|---------|-----------|---------|
| Module | snake_case | `url_components.py`, `phishing_analyzer.py` |
| Class | PascalCase | `URLComponents`, `RiskScore`, `AnalyzeURL` |
| Function / Method | snake_case | `parse_url()`, `compute_score()` |
| Variable | snake_case | `risk_score`, `threat_indicators` |
| Constant | UPPER_SNAKE | `MAX_URL_LENGTH`, `HIGH_RISK_THRESHOLD` |
| Enum | PascalCase for type, UPPER_SNAKE for values | `RiskLevel.HIGH`, `IndicatorType.ENTROPY` |
| Test function | snake_case with `test_` prefix | `test_detects_homoglyph_in_domain()` |

## File organization

- One module per logical unit
- Max 300 lines per `.py` file
- Source files live under `src/urlguard/<layer>/`
- Each layer directory has an `__init__.py` that exports its public API
- Test files mirror the source structure under `tests/`

## Value objects

Domain identifiers and measurements are wrapped in frozen dataclasses with validation:

```python
@dataclass(frozen=True)
class RiskScore:
    value: int

    def __post_init__(self) -> None:
        if not 0 <= self.value <= 100:
            raise InvalidRiskScoreError(self.value)
```

Value objects are:
- **Immutable** (`frozen=True`)
- **Self-validating** (validation in `__post_init__`)
- **Equality by value** (automatic with dataclass)

## Error handling

- Domain errors are custom exceptions inheriting from a base `URLGuardError`
- Never use generic `ValueError` or `RuntimeError` for domain logic
- Infrastructure errors are caught at the application layer boundary
- Let unexpected errors propagate — don't catch-all

## Imports

- Absolute imports only: `from urlguard.domain.value_objects import URLComponents`
- Import order: stdlib, third-party, project (enforced by ruff)
- Never import from a higher layer (domain must not import from application)
- Other layers import from a layer's `__init__.py`, not its internal modules: `from urlguard.domain import PhishingAnalyzer`, not `from urlguard.domain.services import PhishingAnalyzer`

## Testing

- Test names describe the behavior: `test_flags_ip_address_as_suspicious`
- One assert per test when practical
- Use fakes (in-memory implementations of repository interfaces), not mocks
- Domain tests are pure: no network, no filesystem, no external services
- Fixtures in `conftest.py`, shared test data as module constants

## Comments

Zero comments in code. If code needs a comment to be understood, rename until it reads clearly.

## Language

All code, docs, commits, issues, and PR bodies are in English.
