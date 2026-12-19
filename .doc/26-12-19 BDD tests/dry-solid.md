# DRY and SOLID — BDD tests (Phase 6)

Date: 2026-12-19. Scope: the diff has **no production code** under `src/`. So the scope is the new code the feature
adds: `tests/catalog/` (parser, checks, renderer: 248 lines) and the step modules `tests/bdd/` (DRY = Don't Repeat
Yourself; SOLID = Single Responsibility, Open/Closed, Liskov, Interface Segregation, Dependency Inversion; YAGNI = You
Aren't Gonna Need It).

## Summary & verdict

**Verdict: clean. One real finding (S1, Low) and two optional tidy-ups.** Nothing here is worth a refactoring on its own.

What was checked and found fine:
- **SRP:** `feature_catalog.py` keeps parsing, status derivation and the three consistency checks in separate functions;
  `overview_renderer.py` only renders and does file I/O for the overview. Steps call the public API of the production
  class and assert; no logic of their own.
- **OCP:** a new rule or area needs a feature file and a `scenarios(...)` line; the catalog finds files by glob and
  needs no change.
- **DIP / ISP / LSP:** no inheritance and no interfaces here; services are built in one place per kind (`registry`
  fixture, `_builder`, `_naming`), so no repeated wiring.
- **YAGNI:** no abstraction with a single user was added.

## Findings

| # | Principle | Sev | Location | Evidence | Proposal (cost / benefit) |
|---|---|---|---|---|---|
| S1 | DRY (knowledge in two places) | Low | `tests/catalog/overview_renderer.py:12-16` (`HEADER`) and the generated `.doc/rules-overview.md:3` | The header tells the reader to run `UPDATE_RULES_OVERVIEW=1 pytest ...`, bash syntax; the project shell is PowerShell, where it is `$env:UPDATE_RULES_OVERVIEW=1; pytest ...`. It is the same wrong command already fixed in `CONTRIBUTING.md` (review F2), so the command now exists in 3 places (header, `CONTRIBUTING.md`, `CLAUDE.md`). | Change `HEADER` to the PowerShell form and regenerate the overview. Cost: one line and a regenerate; the overview is guarded by `Meta.OverviewCurrent`, so it must be regenerated in the same step. Benefit: the file a reader opens first gives a command that works. |
| S2 | DRY | Low (optional) | `tests/bdd/test_conventions.py:99`, `test_persistence.py:16`, `test_profession.py:19`, `test_registry_file.py:117,122`, `test_settings.py:25` | Six steps write a file under `ctx.root` with `write_text(..., encoding="utf-8")` by hand, while `write_library_file(ctx, path, content)` in `bdd/conftest.py` does the same and also creates parent folders. | Use `write_library_file` in those steps. Cost: 6 one-line edits, run the suite. Benefit: one place for the encoding rule (a missing `encoding=` would be a Windows cp1252 bug). Skip if you prefer not to touch green steps. |
| S3 | DRY / YAGNI | Info | `feature_catalog.py` (`"partial"`, `"deprecated"`, `"defect"` literals in `rule_status` and `status_problems`; also `pytest.ini` markers) | Each tag name appears in 2-3 places. | Accept: three words, rarely changing; a constant per tag would add names without removing a real risk. |

Not findings: `parse_feature_file` is about 45 lines and holds a nested helper, but it has one reason to change (the
shape of the Gherkin AST); splitting it would only add indirection (YAGNI).

## Recommended follow-ups

1. S1 (small, worth doing: it ends the third copy of a wrong command).
2. S2 only if you want it.
3. S3: none.
