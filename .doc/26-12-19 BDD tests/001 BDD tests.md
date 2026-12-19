# 001 — BDD tests

User request (2026-12-19): "change the tests to behave BDD - phase 1"

Interpretation: move the pytest suite to the rule-based BDD process of the `test-review` skill
(rules with stable IDs `<Area>.<RuleName>`, examples under each rule, derived status, drift check,
generated `.doc/rules-overview.md`), adapted to Python. The project's `CLAUDE.md` names pytest-bdd
with feature files under `tests/features/` as the likely counterpart; choosing it is a Phase 1 decision.

## Decisions

- 2026-12-19 — Design: option A, full Gherkin with pytest-bdd + a Python catalog (Meta checks, generated
  `.doc/rules-overview.md`). No critic round (user's choice). Rejected: B plain pytest markers (legacy form),
  C feature files as data only, D naming style only, E `behave` as a second runner.
- 2026-12-19 — Scope: all non-UI tests in this feature (14 files, ~142 tests). The 7 Tk-dependent files stay plain
  pytest, migrated last if ever.
- 2026-12-19 — `pytest-bdd` may be added to the `[dev]` extra.
- 2026-12-19 — Generated `.doc/rules-overview.md` and `Meta` drift checks: yes.
- 2026-12-19 — Areas cut by behaviour, not by class.
- 2026-12-19 — Rule wording approved in one list (not per area).
- 2026-12-19 — Python template for the AiPrompts `test-review` skill: later, as a follow-up feature.
- 2026-12-19 — Rule wording in spec §5 approved. Open questions Q-Case, Q-Private, Q-Disabled and the
  `gherkin-official` dependency decided as recommended. Phase 1b runs in a subagent.
- 2026-12-19 — Phase 1b (`spec-review.md`, 0 critical / 9 major / 9 minor): all findings accepted and applied to
  `spec.md`. Pre-push hook switches to `.venv\Scripts\python` (instead of installing pytest-bdd in the system Python).
  Old wiring kept (RegistryService without NamingService). Wording changes approved: `Naming.ParseVersioned`
  ("for a path, only the file name counts"), `Meta.FeatureStructure` (unique scenario titles).
- 2026-12-19 — Phase 3 task 3 spike (pytest-bdd 9.0.1, gherkin-official 43.1.1; spike files deleted):
  (a) `Scenario Outline` under `Rule:` runs once per Examples row (3 rows → 3 tests): OK, no fallback to `Example:` needed.
  (b) Two scenarios with the same title in one file: only ONE test is collected (the second silently replaces the
  first), so duplicate titles hide tests. `Meta.FeatureStructure` (unique scenario titles) is therefore essential.
  (c) A tag on a `Rule:` becomes a pytest marker on every scenario of that rule (`-m partial` selected all). A tag on a
  scenario that lost the duplicate-title collision was not seen, so its marker behaviour is unproven by this spike.
  Housekeeping: `--capture=sys` added to `pytest.ini` (fixes the 23 venv Tk errors); pytest.ini wins over pyproject
  pytest options (pytest warns about it, harmless).
