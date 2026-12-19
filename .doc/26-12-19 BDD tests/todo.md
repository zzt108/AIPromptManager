# Todo — BDD tests (pytest-bdd + rule catalog)

Spec: `spec.md` (APPROVED). Branch: `feature/bdd-tests`. Interpreter for every command: `.venv\Scripts\python`.
Rule IDs and feature files per task refer to `spec.md` §5. Old test file is deleted only after its rules are green
and every old test is mapped to a scenario (Source column). Each task ends with: pytest (no new failure vs baseline),
`mypy src tests`, black clean.

Baseline (task 1, 2026-12-19): system `python`: 170 passed, 0 error. `.venv`: 147 passed, 23 errors (all Tk/Tcl
`tcl_findLibrary`, more than the 1 error CLAUDE.md lists). Cause: pytest fd-level capture breaks Tcl init under the
venv launcher. Fixed with `--capture=sys` in `pytest.ini` addopts: `.venv` now 170 passed, 0 error. src coverage (identical on both):
2541 stmts, 1027 missed, 582 branches, 58 partial, combined 57 % (line ≈ 59.6 %).
Baseline for comparison: 170 passed, 0 error, on either interpreter.

## Setup

- [x] **1. Baseline.** (deviation: 147+23 errors on `.venv`, 170 green on system python — see Baseline line) Run `pytest --cov=src --cov-branch --cov-report=term-missing` (`pytest-cov` is already in `[dev]`).
  Record pass/error counts and src line/branch totals in the Baseline line above and in `001 BDD tests.md`.
  **Verification:** numbers recorded; matches 169 passed + 1 Tk error (else report the difference).
- [x] **2. Dependencies and config.** (pytest-bdd 9.0.1, gherkin-official 43.1.1 with py.typed, no mypy override needed) `pyproject.toml` `[dev]`: `pytest-bdd>=9.0`, `gherkin-official>=29,!=31.*,!=32.*`;
  mypy `mypy_path = ["src", "tests"]`. `pytest.ini`: `bdd_features_base_dir = tests/features`, `pythonpath = src tests`,
  markers `partial`, `deprecated`, `defect`. Install: `.venv\Scripts\python -m pip install -e ".[dev]"`.
  **Verification:** `pytest --collect-only -q` still collects the old tests; `pip show pytest-bdd gherkin-official` ok;
  check whether `gherkin` ships `py.typed` (if not, add the `[[tool.mypy.overrides]]` for `gherkin.*`).
- [x] **3. Spike (throw-away, not committed).** A tiny feature with `Rule:` + `Scenario Outline` + `Examples`, bound by
  `scenarios()`; plus two same-titled scenarios in one file; a tag on a `Rule:` and on a scenario.
  **Verification:** records in `001 BDD tests.md`: (a) Scenario Outline under Rule runs once per row, (b) what happens
  with duplicate titles, (c) whether a Rule tag becomes a marker. If (a) fails: use `Example:` per case (update
  `spec.md` §4 with the user's OK).
- [x] **4. Test foundation `tests/bdd/conftest.py`.** (done: Context, ctx fixture, failure step; cell converters and the shared library/skill steps move to the first task that uses them, to avoid dead code — task 6 for converters, task 9 for the library steps) Context dataclass (repo root, service, last result, last error,
  `attempt()`, `result` re-raising), cell converters (int, bool, status enum, path, `(null)`, `(empty)`), shared steps
  (`the standard library`, `a registered skill ...`, `the operation fails with <ErrorType> mentioning "<text>"`).
  **Verification:** used and proven by task 6 (no dead code); mypy clean.

## Catalog and Meta

- [x] **5. Catalog.** `tests/catalog/__init__.py`, `feature_catalog.py` (parse via gherkin, `RuleEntry`, status
  derivation, repo-root constant), `overview_renderer.py`, `tests/catalog/samples/*.feature` (good and bad samples).
  **Verification:** `Meta.*` rules: `Meta.feature` + `tests/bdd/test_meta.py` with the examples of §5 (samples drive the
  failing cases; real files drive the passing ones); `UPDATE_RULES_OVERVIEW=1 pytest tests/bdd/test_meta.py` writes
  `.doc/rules-overview.md`; second run without the variable is green. Rules: Meta.FeatureStructure,
  Meta.FeatureRuleIds, Meta.RuleStatusDerived, Meta.OverviewCurrent.

## Areas (each: feature file + `tests/bdd/test_<area>.py`, run, map old tests, delete old file, regenerate overview)

- [x] **6. Naming** (done; registry example `core/GuideCC-1-0-CodingConvention.md` of Naming.ParseVersioned is added in task 9 with the library steps) — `Naming.feature`: Naming.ParseVersioned, ParseVersionless, RejectUnknownPattern, ValidateFilename,
  MakeVersionless, MakeVersioned, ParentType, KnownType. Delete `test_naming_service.py`.
  **Verification:** area tests green; old `test_naming_service.py` cases all mapped (Source column).
- [x] **7. Conventions** (done) — `Conventions.feature`: Defaults, MissingFieldsDefault, RoundTrip, LoadErrors,
  LoadOrDefaultWarns. Delete `test_conventions_schema.py`, `test_conventions_repository.py`.
  **Verification:** as task 6.
- [x] **8. Persistence + RegistryFile** (done) — `Persistence.feature` (JsonLoad, JsonSave; indent check stricter than before),
  `RegistryFile.feature` (SkillRoundTrip, VersionRequired, KeyMatchesName, StoredUnderIngredients, LoadSave).
  Delete `test_json_repository.py`, `test_registry_repository.py`; `test_models.py` only after Profession (task 14).
  **Verification:** as task 6.
- [x] **9. Catalog area** (done; `test_registry_service.py` was deleted after task 10 because its rename tests belong to Rename; `test_phase3_3a.py` deleted now, nothing in it is needed by task 12; extra Naming scenarios: registry add of mixed-case and version-less names) — `Catalog.feature`: AddSkill, AddSkillRejects, DescriptionFallback, RemoveSkill, GetSkill,
  ListSortedByName, UpdatePath, Refresh, RefreshStatus, FallbackMetadata, VersionLookup. Services wired without
  `NamingService`. Delete `test_registry_service.py` and `test_phase3_3a.py` (when its Move/Archive parts are not
  needed anymore; otherwise at task 12).
  **Verification:** as task 6; `Catalog.FallbackMetadata` really reaches PARSE_ERROR via invalid UTF-8.
- [x] **10. Rename** (done) — `Rename.feature`: RenamesFileAndEntry, Rejects, SameNameNoop, SuggestFromH1,
  SuggestFromFrontmatter, SuggestFromFileName, SuggestedTypeDefaultsToGuide, SkipSuggestionEqualToName.
  Delete `test_rename_suggestions.py`.
  **Verification:** as task 6; suggestions go through the public method, no private calls.
- [x] **11. Heading** (done) — `Heading.feature`: ReplaceH1, InsertWhenMissing, KeepFrontmatter, UnknownSkill.
  Delete `test_h1_edit.py`.
  **Verification:** as task 6.
- [x] **12. Archive + Move** — `Archive.feature` (ArchiveSkill, RestoreSkill, CollisionSkips, IgnoresInapplicable),
  `Move.feature` (MoveSkill, IntoArchive, OutOfArchive, CollisionSkips). Registry seeded as JSON for non-pattern names.
  Delete `test_archive_service.py`, `test_move_skills.py`, and what is left of `test_phase3_3a.py`.
  **Verification:** as task 6.
- [x] **13. Settings** — `Settings.feature`: MergeToolDefault, MergeToolPersisted, KeepsOtherKeys.
  Delete `test_settings_service.py`.
  **Verification:** as task 6.
- [x] **14. Profession** — `Profession.feature`: ConfigFile, ReferencesExist, BuildCopiesVersionless,
  BuildMissingSkillFails, BuildSkipsUnchanged, NewerVersionWarning, SyncStatus. Delete `test_agent_builder.py`,
  `test_models.py`.
  **Verification:** as task 6.

## Wrap-up

- [x] **15. Cleanup of fixtures.** (done; `build_standard_library(ctx)` public helper in bdd/conftest) Grep, then remove from `tests/conftest.py` the fixtures and imports nobody uses
  anymore (`sample_skill`, `tmp_registry`, `tmp_agent_config`, `tmp_empty_registry`, `Skill`, `RegistrySchema`, `Any`);
  `tk_root` stays.
  **Verification:** grep shows no user of each removed name; full pytest unchanged vs baseline.
- [x] **16. Final gates.** (done: 182 passed; cov 57 %, 2541 stmts, partials 60; mypy and black clean) Full `pytest`, `pytest --cov=src --cov-branch` (≥ baseline line and branch), `mypy src tests`,
  `mypy --strict src/`, `black --check src/ tests/`. Regenerate `.doc/rules-overview.md`.
  **Verification:** no new failure/error vs baseline; coverage not lower (a drop is reported as a finding); all rule
  IDs of §5 appear in the overview as tested; Meta green.
- [x] **17. Pre-push hook (local, not versioned).** `.git/hooks/pre-push`: run pytest and mypy with
  `.venv\Scripts\python`. Needs the user's OK before editing.
  **Verification:** `.git/hooks/pre-push` run by hand ends with the known baseline only.
- [x] **18. Docs.** `CLAUDE.md` Workflow slots (**Example Mapping tests** = pytest-bdd feature files, **Test Review** =
  filter commands), Project test-stack line; `CONTRIBUTING.md` / `README.md` test section if they describe the layout;
  `CHANGELOG.md` only if the user asks. Update `.doc/plans-issues.md` (already holds the backlog items from Phase 1b).
  **Verification:** the commands written in the docs are run once and work.

## Review follow-ups (Phase 4)

- [x] **19. F1 coverage gap.** Two scenarios + step `there is no registry file`; partial branches back to 58.
  **Verification:** `pytest --cov=src --cov-branch` shows 58 partial, 184 passed.
- [x] **20. F2/F3 CONTRIBUTING.md.** PowerShell overview command, `mypy --strict src/` only.
- [x] **21. T1 (test-quality).** `Heading` step asserts `lines[3:5] == ["", line]`. **Verification:** H1 moved to the end of the file in `registry_service.py` turns it red (checked, reverted).
- [x] **22. T2 (test-quality).** `Context.raise_if_failed()` replaces 4 bare `ctx.result` statements.
- [x] **23. S1 (dry-solid).** Overview header uses the PowerShell command; sample `Status.overview.md` and `rules-overview.md` regenerated. S2 skipped by decision; T3 and S3 accepted.
