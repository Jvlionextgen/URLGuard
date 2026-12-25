# Contributing to URLGuard

## Scope

### Supported work

- URL analysis techniques (entropy, pattern matching, homoglyph detection, etc.)
- Phishing indicator identification
- Domain reputation and intelligence integration
- CLI improvements
- Test coverage
- Documentation (architecture, learnings, decisions)

### Out of scope

- Automated phishing kit generation
- DDoS or mass-targeting tooling
- Credential harvesting infrastructure
- Exploit generation or weaponization

### Fail-closed rule

If the scope or safety of a proposed change is unclear, do not merge it. Open an issue to discuss first.

## Branch and PR workflow

### Branching

```
main (default, stable)
  └── feat/<short-name>    — new feature or analysis technique
  └── fix/<short-name>     — bug fix
  └── refactor/<short-name> — code cleanup
  └── docs/<short-name>    — documentation only
```

Always branch from `main`. Keep branches short-lived.

### PR requirements

Every PR must:

1. **State the problem** — what was broken or missing, not just what changed
2. **Pass tests** — `pytest` with zero failures
3. **Pass lint** — `ruff check` with zero errors
4. **Pass type check** — `mypy src/` with zero errors
5. **Respect the 300-line limit** — no `.py` file over 300 lines
6. **Have zero code comments** — rename until it reads clearly
7. **Follow the PR template** — `.github/pull_request_template.md`
8. **Update docs if needed** — see [Documentation updates](#documentation-updates) below

### Commit messages

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add entropy-based URL scoring
fix: false positive on legitimate shortened URLs
refactor: extract URL parsing into value object
docs: add homoglyph detection ADR
test: add edge cases for punycode normalization
```

The first line should be under 72 characters. Use the body for details when needed.

### PR title

Same format as commit messages. The title becomes the squash commit message on merge.

## Development setup

### Prerequisites

- Python 3.12+
- pip
- git

### Setup

```bash
python -m venv .venv
.venv/Scripts/activate       # Windows
pip install -e ".[dev]"
```

### Test

```bash
pytest                       # all tests
pytest tests/unit            # domain only (fast)
pytest tests/integration     # infra (may hit network)
pytest --cov=src/urlguard    # with coverage
```

### Lint

```bash
ruff check src/ tests/
ruff format src/ tests/
mypy src/
```

### Run

```bash
urlguard analyze https://example.com
```

## Code standards

### Zero comments

No comments in code. If code needs a comment to be understood, rename variables and functions until it doesn't.

### File length

Maximum 300 lines per `.py` file. If a file is approaching the limit, split it. Don't shrink by compressing readability.

### TDD discipline

Every new feature or bug fix starts with a failing test. The test proves the requirement before the implementation exists. Domain tests must be pure — no network, no filesystem, no external services.

### DDD layer rules

```
interface → application → domain
                ↑
infrastructure ─┘
```

Do not skip layers. Do not create upward dependencies (e.g., `domain/` must not import from `application/` or `infrastructure/`).

## Documentation updates

### When to update docs

| Change type | Docs required |
|-------------|---------------|
| New analysis technique | Update `docs/project/architecture.md` |
| Architecture change | ADR in `docs/adr/NNNN-<title>.md` |
| Discovery (approach that failed) | Learning in `docs/learnings/NNNN-<title>.md` |
| Bug fix only | No docs (describe in commit message) |
| Refactor only | No docs unless architecture changes |

### Learnings format

When you discover that an approach doesn't work, document it:

```markdown
# Short descriptive title

**Date**: YYYY-MM-DD
**Status**: Resolved | Open | Superseded by NNNN

## Problem
What you were trying to do.

## What didn't work
Specific approaches that failed and why.

## What works
The approach that succeeded (if resolved).

## Resolution
Commit reference or PR that implemented the fix.

## Lesson
One-line takeaway for future reference.
```

Number sequentially: `0001-`, `0002-`, etc.

### ADR format

Architecture Decision Records for significant design choices:

```markdown
# ADR-NNNN: Title

**Date**: YYYY-MM-DD
**Status**: Proposed | Accepted | Deprecated | Superseded by NNNN

## Context
What problem or question prompted this decision.

## Decision
What was decided.

## Rationale
Why this was chosen over alternatives.

## Consequences
What follows from this decision — both positive and negative.
```

## Verification checklist

Before requesting review, verify:

- [ ] `pytest` — all tests pass
- [ ] `ruff check src/ tests/` — zero errors
- [ ] `mypy src/` — zero errors
- [ ] No file exceeds 300 lines
- [ ] No code comments
- [ ] PR template filled out completely
- [ ] Docs updated (if applicable)
- [ ] Domain tests are pure (no I/O)

## Project structure

```
URLGuard/
├── CLAUDE.md                     — AI context (architecture overview)
├── CONTRIBUTING.md               — this file
├── pyproject.toml                — project config, deps, tool settings
├── .github/
│   └── pull_request_template.md
├── docs/
│   ├── project/
│   │   ├── architecture.md       — DDD layers and data flow
│   │   └── conventions.md        — naming, patterns, error handling
│   ├── agents/                   — agent skill config
│   ├── adr/                      — architecture decision records
│   └── learnings/                — things that didn't work
├── src/
│   └── urlguard/
│       ├── domain/               — entities, value objects, interfaces
│       ├── application/          — use cases
│       ├── infrastructure/       — external integrations
│       └── interface/            — CLI
└── tests/
    ├── unit/                     — domain tests (pure, fast)
    ├── integration/              — infra tests
    └── conftest.py
```
