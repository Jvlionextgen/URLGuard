# URLGuard

Cybersecurity tool that analyzes URLs and identifies phishing indicators and suspicious links.

## Stack

- Language: Python 3.12+
- Testing: pytest
- Linting: ruff
- Type checking: mypy (strict mode)
- Package config: pyproject.toml

## Commands

Setup: `pip install -e ".[gui,dev]"` (desktop) or `pip install -e ".[dev]"` (CI, no GUI). Tests: `pytest tests/unit` (fast) or `pytest` (all). Lint: `ruff check src/ tests/` + `ruff format src/ tests/` + `mypy src/`.

## Architecture

DDD with four layers: `domain/ → application/ → infrastructure/ → interface/`. Dependency rule: each layer depends only inward.

Full reference: `docs/project/architecture.md`.

## Conventions and code review

All conventions: `docs/project/conventions.md`. Review judgement calls: `CODING_STANDARDS.md`. Enforce all rules during review.

TDD: Red → Green → Refactor. Domain tests (`tests/unit/`) must be pure — no network, no filesystem. Use fakes, not mocks.

Commits use inline `-m`, not heredocs (the commit hook parses `-m` directly).

## Agent rules

- **Branch first**: Always create a branch (`feat/`, `fix/`, `refactor/`, `docs/`, `test/`, `chore/`) before any commit. Never commit directly on `main`. The commit hook enforces this.
- **No AI attribution**: Never add `Co-Authored-By`, `Generated with Claude`, or any AI/Claude/Anthropic signature to commits, PRs, or code. No AI comments in code.
- **Never merge PRs**: Only create the PR. The user reviews and merges. Never run `gh pr merge`.
- **Before PR**: When the change is large or risky, stop and suggest `/code-review` before creating the PR. For small or routine changes, go straight to commit → push → PR.
- **After merge**: When the session had significant work, suggest `/retro`. Skip for trivial fixes.

## Documentation

When to update docs: see `CONTRIBUTING.md` → "Documentation updates".

## Agent skills

### Issue tracker

Issues are tracked in GitHub Issues (using the `gh` CLI). See `docs/agents/issue-tracker.md`.

### Domain docs

Single-context layout (one `GLOSSARY.md` + `docs/adr/` at root). See `docs/agents/domain.md`.
