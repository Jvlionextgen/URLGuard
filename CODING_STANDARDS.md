# Coding Standards

All mechanical rules (naming, imports, file length, comments) are enforced by ruff, mypy, and hooks. See `docs/project/conventions.md` for the full reference.

This file contains **judgement calls** the review agent enforces — things no linter can catch.

## Documentation completeness

New files in `src/` that add a module or layer require a check against `docs/project/architecture.md`. If the architecture doc describes something that doesn't exist yet, or misses something that does, the PR is incomplete. This is a **blocker**, not a nit.

## PR checklist integrity

Every checkbox in the PR template must be honestly resolved — checked when done, or explained when skipped. An unchecked "Docs updated" on a feature PR is a review blocker.

## Cross-layer imports

Automated by hook and CI:
- Domain must not import from any other layer
- Cross-layer imports must use `__init__.py` (not internal modules)
- `tests/unit/` must not import from `infrastructure`

The reviewer verifies layer **direction** violations that use `__init__.py` (not caught by grep): `application` must not import from `infrastructure` or `interface`; `infrastructure` must not import from `application` or `interface`.

## Test quality

Tests must verify behavior through public interfaces, not implementation details. A test that breaks on a refactor but the behavior hasn't changed is a review finding.

Domain tests (`tests/unit/`) must be pure — no network, no filesystem, no external services. Use fakes, not mocks.

## Secret inputs

Inputs that accept API keys, tokens, or passwords must mask their value (`type="password"` in HTML, `EchoMode.Password` in Qt). Displaying secrets in plaintext is a security finding.

## Review fix batching

When fixing code review findings, commit all fixes together before pushing. Pushing partial fixes invites a merge that leaves findings unresolved.
