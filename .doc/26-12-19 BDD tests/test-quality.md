# Test quality — BDD tests (Phase 5)

Date: 2026-12-19. Scope: all scenarios and steps in the diff against `main` (12 feature files, 13 `tests/bdd/*.py`,
`tests/catalog/`). Checklist of the `test-review` skill (`process.md` §5), only failures recorded. `review.md` findings
(F1–F3, all fixed) are not repeated.

## Summary & verdict

**Verdict (T1, T2 fixed in tasks 21-22): good; one `[MED]` finding (T1) and two `[LOW]` (T2, T3). No `[BUG]`, no `[HIGH]`.**

- 184 passed. `.doc/rules-overview.md` is current (`Meta.OverviewCurrent` green); every rule is tested, none is
  `@partial`, `@defect` or `@deprecated`.
- **Can it fail? (item 1):** three deliberate breaks of `src/` were run against `tests/bdd`, each turned the suite red,
  and `src/` was restored (`git status src` is clean):

| Break (temporary) | Result |
|---|---|
| Archive sets `is_enabled=True` instead of False (`registry_service.py:989`) | 1 failed |
| Restore sets `is_enabled=True` (`registry_service.py:1071`) | 1 failed |
| Build never counts skipped files (`agent_builder.py:263`) | 1 failed |

- **Vocabulary (10):** one new step phrase in the follow-up of Phase 4: `there is no registry file` (needed to reach
  the missing-file branch of `_load_registry`; no existing phrase deletes the file). The new Profession scenario reuses
  existing phrases only.
- **Silent-green cells (11):** converters throw on unknown forms (`yes_no` asserts on any other cell); text cells are
  quoted; `JsonSave` checks the real indent. Culture does not apply (no culture-dependent code under test).
- **Shared paths (5), environment (6):** every scenario works in `tmp_path`; no wall clock, no machine paths.
- **Duplicate titles (8):** `Meta.FeatureStructure` fails on duplicate titles in one file, so none are silently skipped.
- **No thinking-aloud comments (9):** grep found none.
- **Declarative steps (12):** scenarios read as behaviour; steps call the public API only.

## Findings

| # | Sev | Where | Finding | Proposal |
|---|---|---|---|---|
| T1 | `[MED]` | `tests/bdd/test_heading.py:57-60`, step `has the line "..." after its frontmatter`, used by `Heading.InsertWhenMissing` | The assertion is `line in lines[3:]`: the H1 may sit anywhere after the frontmatter. The rule says "right after its frontmatter"; an implementation that appends the H1 at the end of the file would stay green (item 1). | Assert `lines[3] == line`. If the real file has a blank line in between, state that in the step name or assert `lines[3:5]`; run the scenario once with a deliberate break to prove it can fail. |
| T2 | `[LOW]` | `tests/bdd/test_profession.py:102,108`, `test_settings.py:58,80` | A bare expression `ctx.result  # re-raise ...` is used for its side effect (re-raising a stored error). Correct, but a linter (flake8 B018) flags it and a reader may delete it as dead. | Add a small `ctx.raise_if_failed()` method on `Context` and use it; same behaviour, intent in the name. |
| T3 | `[LOW]` | `tests/bdd/conftest.py:66` and the `mentioning` examples | Error text is checked as a substring. This is by design (spec §3: `str(KeyError)` is quoted) and equals the old tests, so it only records that a changed message that still contains the word stays green. | Accept (reason: same strictness as before the migration). |

## Coverage

Command: `.venv\Scripts\python -m pytest -q --cov=src --cov-branch`. Scope rule: the production files in the diff.
**The diff contains no production file** (`git diff main -- src` is empty), so there is no changed file to assess and no
changed file without coverage data. The suite totals are recorded as the baseline for later reports:

| | `main` (old tests, 170 passed) | branch now (184 passed) |
|---|---|---|
| statements / missed | 2541 / 1027 | 2541 / 1025 |
| branches / partial | 582 / 58 | 582 / 58 |
| combined | 57 % | 57 % |

Per-file comparison of the missing branches between `main` and the branch found exactly two differences before the
Phase 4 fixes (`registry_service.py:72-78`, `agent_builder.py:335-339`); both are covered now, so no file has a branch
that `main` covered and the branch does not. No risk rows. The rest of the uncovered code (UI, `main.py`, services paths
no old test reached) is the suite-wide gap, not part of this diff; a suite audit would list it.

## Follow-ups

T1 and T2 are small and could be one task each (back to Phase 2 → 3). T3: none.
