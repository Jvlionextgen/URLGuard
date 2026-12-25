# Coding Standards

All mechanical rules (naming, imports, file length, comments) are enforced by ruff, mypy, and hooks. See `docs/project/conventions.md` for the full reference.

This file contains **judgement calls** the review agent enforces — things no linter can catch.

## Documentation completeness

New files in `src/` that add a module or layer require a check against `docs/project/architecture.md`. If the architecture doc describes something that doesn't exist yet, or misses something that does, the PR is incomplete.

## PR checklist integrity

Every checkbox in the PR template must be honestly resolved — checked when done, or explained when skipped. An unchecked "Docs updated" on a feature PR is a review blocker.

## Cross-layer imports

The dependency rules (`domain ← application ← interface`, `domain ← infrastructure`) are not enforced by a linter. The reviewer must verify that no import violates the layer boundaries defined in `docs/project/architecture.md`.

## Test quality

Tests must verify behavior through public interfaces, not implementation details. A test that breaks on a refactor but the behavior hasn't changed is a review finding.

Domain tests (`tests/unit/`) must be pure — no network, no filesystem, no external services. Use fakes, not mocks.
