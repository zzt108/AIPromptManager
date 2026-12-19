# Review — BDD tests (Phase 4)

Date: 2026-12-19. Branch `feature/bdd-tests` vs `main`. Spec: `spec.md`. Tasks: 18 of 18 ticked in `todo.md`.

## Summary & verdict

**Verdict: ready, with one low finding to look at (F1) and two doc nits.** No production code changed
(`git diff main -- src` is empty). Gates run in this phase:

| Gate | Result |
|---|---|
| `pytest` | 182 passed, 0 error (baseline 170 passed; +12 = Meta scenarios and extra Naming scenarios) |
| `mypy --strict src/` | clean (34 files) |
| `mypy src tests` | clean (58 files) |
| `black --check src tests` | clean |
| Coverage of `src/` | 2541 stmts, 1027 missed (same as baseline), 582 branches, **60 partial (baseline 58)**, combined 57 % (same) |
| Pre-push hook | already uses `.venv/Scripts/python` for pytest and `mypy src tests` |

Guided manual check: **not run**, by design (spec §5: "Manual check: none", no production or UI change).

## Spec compliance

- [x] 12 feature files in `tests/features/` (Naming … Settings, Meta); every Rule ID of §5 exists (63 rules in the
  table, all present; compared by script, no missing, no extra).
- [x] `.doc/rules-overview.md` generated, guarded by `Meta.OverviewCurrent`; no rule is untested/partial/defect.
- [x] Catalog in `tests/catalog/` (parse, status, renderer, samples); `Meta` rules green.
- [x] Old non-UI test files deleted; only the 7 Tk test files remain in `tests/`, as the spec says.
- [x] `tests/conftest.py` cleaned; `tk_root` kept.
- [x] `pyproject.toml`, `pytest.ini` changed as in §2; `CONTRIBUTING.md`, `README.md` updated.
- [x] `CLAUDE.md` slots filled (file is gitignored; mirror handled by the hook).
- [x] Backlog items from Phase 1b are in `.doc/plans-issues.md`.
- [ ] §5 "coverage after >= before": line coverage equal, **partial branches +2** (F1).

## Findings

| # | Severity | Finding | Proposal |
|---|---|---|---|
| F1 | Low (**fixed**) | Partial branches rose from 58 to 60 while lines/stmts/missed are identical. Two branches that were fully taken by an old test may now be taken one way only (a scenario checks less than its old test), or the baseline differs by environment. | Diff `--cov-report=term-missing` per file between `main` and the branch, find the 2 branches, add an example or accept with a reason. |
| F2 | Nit (**fixed**) | `CONTRIBUTING.md` line 88 gives `UPDATE_RULES_OVERVIEW=1 pytest ...`, bash syntax; the project's shell is PowerShell, where it needs `$env:UPDATE_RULES_OVERVIEW=1`. | Use the PowerShell form from `CLAUDE.md`. |
| F3 | Nit (**fixed**) | `CONTRIBUTING.md` line 60 still says `mypy --strict src/ tests/` (already in the backlog as "CONTRIBUTING.md check commands"). | Fix together with F2. |

Not findings (checked): `tests/last_run.log` is gitignored; no `@partial/@defect/@deprecated` tags yet (backlog entry
exists); wiring without `NamingService` is a recorded decision.

Fix notes: F1 were two branches no scenario reached: `RegistryService` with no registry file
(`registry_service.py:72-78`) and `AgentBuilder` with an unversioned skill name (`agent_builder.py:335-339`). Added
scenario "List a library that has no registry file yet" (Catalog.ListSortedByName) and "Build a skill whose file name
has no version" (Profession.BuildCopiesVersionless, rule wording unchanged), plus step `there is no registry file`.
After: 184 passed, 1025 missed, partial branches 58 (= baseline), mypy and black clean, overview regenerated.
F2/F3: `CONTRIBUTING.md` fixed.

## As-built design

```plantuml
@startuml
title As-built: how a scenario and the catalog run
skinparam shadowing false

rectangle "tests/features/*.feature\n(Rule + Scenarios)" as F
rectangle "tests/bdd/test_<area>.py\nscenarios(...) + steps" as S
rectangle "tests/bdd/conftest.py\nctx, converters, shared steps" as C
rectangle "src/ services\n(public API only)" as P
rectangle "tests/catalog/\nparse, status, render" as K
rectangle ".doc/rules-overview.md\n(generated)" as O

F --> S : pytest-bdd binds
S --> C : shared vocabulary
S --> P : calls
F --> K : gherkin parser
K --> O : render
K ..> O : Meta.OverviewCurrent compares
@enduml
```

No deviation from the spec diagrams.

## Recommended follow-ups

1. F1: locate the 2 extra partial branches (small).
2. F2 + F3: one-line doc fix.
3. Backlog items already listed (production wiring untested, naming duplication, AgentBuilder regex, dead pytest config, Python template for the `test-review` skill).
