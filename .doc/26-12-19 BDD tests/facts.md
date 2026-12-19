# Facts — BDD tests

## Requirement

- User: "change the tests to behave BDD - phase 1".
- Project `CLAUDE.md`, Workflow slots: no feature-file setup yet; "the Python counterpart would be pytest-bdd"
  with feature files under `tests/features/`; until agreed, a rule's examples are a parametrized pytest test per
  rule with the Rule ID in the docstring. "Choosing pytest-bdd instead is a Phase 1 decision."
- Coverage tool `pytest-cov` is already in `pyproject.toml` `[dev]`.

## Target process (test-review skill, `process.md`)

- Rules live in feature files: `Rule:` title = stable ID `<Area>.<RuleName>`, description = wording owned by the user.
- Examples = scenarios under the `Rule:`; mostly one Scenario Outline per group, one example per table row.
- A catalog reads all feature files, derives status (tested / untested / `@partial` + `Gaps:` / `@deprecated` / `@defect`),
  runs `Meta` checks (structure, unique IDs, status consistency, overview current) and generates `.doc/rules-overview.md`
  (`UPDATE_RULES_OVERVIEW=1` rewrites it). Drift fails the build.
- Reference implementation is .NET only (Reqnroll + NUnit, `templates/reqnroll/`); "language-agnostic in what it asks for".
- Adoption with existing tests: migrate one area per feature, pure logic first, UI last (§7.5).
- Legacy form (`.doc/rules.md` + per-test rule trait) is "not to be started for new areas" (§10).

## Current suite (measured 2026-12-19)

- 21 files in `tests/`, flat `test_*.py`, 3682 lines, ~170 tests. pytest 9.0.2 in `.venv`. pytest-bdd not installed.
- Style: classes `Test<Method>`, fixtures, plain `assert`, `unittest.mock`. Example (`tests/test_naming_service.py:20-31`):
  `test_parse_versioned_filename` parses `"GUIDE-1-2-General.md"` and asserts 5 dict keys.
- Tests per file: registry_service 31, naming_service 20, agent_builder 15, models 14, conventions_schema 13,
  conventions_repository 10, config_panel 9, json_repository 7, archive_service 7, h1_edit 5, registry_panel 5,
  registry_repository 5, rename_suggestions 5, move_skills 4, registry_panel_archive 4, compare_dialog 3,
  main_window 3, phase3_3a 3, settings_service 3, registry_panel_ui_status 2, sync_dialogs 2.
- UI tests need Tk; they skip themselves when Tk cannot start (`tests/test_main_window.py:33`, `tests/conftest.py:23`).
  In `.venv` one UI test errors with `TclError` (Tcl/Tk venv problem, not code).
- Config: both `pytest.ini` and `pyproject.toml [tool.pytest.ini_options]` exist; `pytest.ini` wins (it sets
  `pythonpath = src`, markers `unit`, `integration`, `--strict-markers`).

## Quality gates

- Local hooks: pre-commit black `src/ tests/`; pre-push pytest + `mypy src tests`.
- CI `.github/workflows/ci.yml`: windows-latest, Python 3.10/3.11/3.12, pytest + `mypy --strict src/`.
- Any new test library must work on Python 3.10-3.14 and keep `mypy src tests` clean (pre-push).

- Tk-dependent files (7 files, 28 tests): compare_dialog, config_panel, main_window, registry_panel,
  registry_panel_archive, registry_panel_ui_status, sync_dialogs. The other 14 files (~142 tests) need no Tk.

## pytest-bdd (checked 2026-12-19, CHANGES.rst + PyPI)

- Latest 9.0.1; 9.0.0 supports Python 3.10-3.14, `requires_python >=3.10`, `pytest>=7.0.0`.
- `Rule:` keyword since 8.0.0; tags on a `Rule:` apply to the scenarios under it; multiple Examples tables since 8.0.0.
  Scenario Outline under a Rule is not shown explicitly in the docs: confirm in the first Phase 3 task.
- `scenarios(<folder>)` binds all feature files under a folder (since 2.7.0).
- Typed and PEP 561 since 6.1.0.
- Parser: `gherkin-official` (>=29, not 31/32). The official Cucumber parser, usable standalone for the catalog
  (to confirm in Phase 3).
