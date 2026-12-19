# Spec review — BDD tests (Phase 1b)

Reviewed: `spec.md` (APPROVED) against `src/`, `tests/`, `pytest.ini`, `pyproject.toml`, `.github/workflows/ci.yml`,
the pre-push hook and `test-review/process.md`. Settled decisions in `001 BDD tests.md` were not re-litigated.
Read-only checks run: `pytest --collect-only` (170 tests), `mypy tests` (clean: 22 files, strict), `pip list` (system `python`).

## 1. Summary and verdict

**Verdict: needs changes (one small edit pass, no redesign).** The design (pytest-bdd + catalog) holds, the 14-file / 142-test
count is exact, and every old test maps to a rule. But 9 majors would surface only in Phase 3, where they cost more:
one rule contradicts the public API, the wiring (legacy vs `NamingService`) is undefined, the pre-push hook cannot run
the new suite, `--strict-markers` will reject Gherkin tags, and the `tests/catalog` import root does not work for mypy.

Counts: **0 critical, 9 major, 9 minor.**

Coverage mapping (check 1): all 142 tests are covered by a rule in §5; **no test is orphaned.** Assertions that would be
dropped are in F10. Fixtures: `sample_skill`, `tmp_registry`, `tmp_agent_config` are used only by `test_models.py`,
`test_agent_builder.py`, `test_registry_repository.py` (all deleted); `tmp_empty_registry` is already unused; **no UI test
uses any of them** (grep). `tk_root` is the only fixture to keep.

## 2. Findings

| ID | Sev | § | Finding | Evidence |
|---|---|---|---|---|
| F01 | major | 2, 5 | The pre-push hook runs the **system** `python -m pytest tests/` and `python -m mypy src tests`. The system Python has no `pytest-bdd` / `gherkin-official` (pip list shows only pytest, pytest-cov, mypy). After migration, collection of `tests/bdd` fails and every push is blocked. §5 demands "system `python -m pytest` green" but no task installs the packages there (needs user approval). | `.git/hooks/pre-push` (`python -m pytest tests/`, `python -m mypy src tests`); `python -m pip list` |
| F02 | major | 5 `Naming.RejectUnknownPattern`, `Naming.ParseVersioned` | The example `core/README.md` "is rejected" is **not reachable through the public registry API**. `add_skill` / `refresh_registry` do not reject; they register the file as `UNRECOGNIZED` with detail "Pattern mismatch: Filename doesn't match expected pattern: README.md". The old test calls the private `_extract_metadata`, which §3 bans. Only `NamingService.parse_filename` / `extract_metadata` raise. Also `parse_filename("prompts/GUIDE-1-2-General.md")` **raises** (regex has no `/`); "folder is ignored" holds only for `extract_metadata(Path)`. | `registry_service.py:117-125,631-673`; `naming_service.py:42,48,100-114`; `test_registry_service.py:300-308` |
| F03 | major | 3, 4, 5 | **Wiring is undefined.** Every old RegistryService / AgentBuilder test builds the service **without** `NamingService` (legacy regex branch): `RegistryService(...)` has no `naming_service` arg in `test_registry_service.py:86`, `naming_service=None` in `test_phase3_3a.py:20` and `test_rename_suggestions.py:23`, `AgentBuilder(registry_service, repo_root)` in `test_agent_builder.py:~120`. Production wires `NamingService` (`main.py:109-125`). If the BDD `Given a registry service` uses production wiring, the legacy branches (`registry_service.py:608-628,720-728`, `agent_builder.py:20-27,~330`) lose coverage and the "coverage after ≥ before" gate fails. The two `make_versionless` implementations also differ: `agent_builder.py:25` `[A-Z_]+` (no digits, no lowercase) vs `naming_service.py:42` `[a-zA-Z0-9_]+`. `Naming.MakeVersionless` merges them under one example set, but the AgentBuilder copy is private and unreachable except through `build_agent` file names. | files cited |
| F04 | major | 5 `Catalog.FallbackMetadata`, Q-Private | The example "`some/weird/file.md` (missing) → PARSE_ERROR" cannot go through the public API: `add_skill` raises `FileNotFoundError` first (`:109-112`), `refresh_registry` only scans existing files. But the "unreadable" branch **is** reachable: a file with invalid UTF-8 bytes makes `read_text(encoding="utf-8")` raise inside `_extract_metadata_intelligently` (`:645-656`), while `_extract_h1_heading` swallows the same error and returns the stem (`:675-690`). So Q-Private needs no `@partial`; it needs a different example. | `registry_service.py:109-112,645-656,675-690` |
| F05 | major | 2, 3 | `pytest.ini` has `--strict-markers` and registers only `unit`, `integration`. pytest-bdd turns every Gherkin tag (`@partial`, `@deprecated`, `@defect`, any rule tag) into a pytest marker, so the first tagged rule fails collection with "not found in markers". §2 changes `pytest.ini` only for `bdd_features_base_dir`. §3 also says "`-m <tag>` only if a tag is added (see §4)", but §4 never discusses it (dangling reference). | `pytest.ini:12-18` |
| F06 | major | 3, 4 | **Silent-skip risk (verify in the spike).** pytest-bdd names the generated test after the scenario title, not the rule; two scenarios with the same title in one module are bound once and the second is skipped without error. With 60 rules and generic titles ("Rename succeeds") this is a silent-green path, the same class as the "silent-green steps" risk in §4. No mitigation listed. | pytest-bdd `scenarios()` binding (to confirm in spike) |
| F07 | major | 2, 3, 4 | **Import root for `tests/catalog` is not decided.** `tests/` has no `__init__.py`; `pytest.ini` has `pythonpath = src` only. `from catalog.feature_catalog import ...` in `tests/bdd/*.py` works at runtime only by accident (the rootdir `tests/conftest.py` inserts `tests/` into `sys.path`), and mypy (`explicit_package_bases`, `mypy_path = src`) names the module `tests.catalog.feature_catalog`, so `import catalog...` gives "Cannot find implementation or library stub". `mypy src tests` is a pre-push gate. | `pytest.ini:2`; `pyproject.toml:49-56`; `tests/` listing |
| F08 | major | 5 Meta rows | The four Meta rules have no examples ("catalog self-check"), which breaks the check "every rule has concrete examples". Against the real feature files they are tautologies: there is no `@partial` / `@deprecated` rule today, so `Meta.RuleStatusDerived` and the `Gaps:` check would pass vacuously. Status derivation also names `untested` and `defect` (§3) with no rule or example. | spec §3 L72-77, §5 L173-176 |
| F09 | major | 3, 5 | **Shared `Given` vocabulary is not defined, and two Givens do not work as written.** (a) The standard library (core General 1.2 + 1.3, python skill, workflows testing, `.archive`) behind `Catalog.Refresh` counts "2 added / 4 added" and the sort/version examples is only in the old fixture. (b) Move/Archive examples use `core/test-skill.md`, `test-restore.md`, `collision.md`, which do **not** match the naming pattern: `add_skill` registers them `UNRECOGNIZED`, but the old tests assert `VALID`. The Mock registry hid this. The real temp registry must be **seeded as JSON** (`Skill.to_dict` keys: `status`, `is_enabled`, `path` as posix) or the file names must change. | `test_registry_service.py:31-58`; `test_move_skills.py:27-76`; `registry_service.py:117-125`; `skill.py:73-90` |
| F10 | minor | 5 | **Assertions the rules would drop** (add to the example rows): (1) `FileNaming.from_dict` reading **all** fields (`version_format "X.Y"`, `supported_types ["CUSTOM","TYPE"]`, `output_pattern`, separator `-`) — `test_conventions_schema.py` `test_from_dict_with_values`, no rule covers it; (2) `parse` result `is_versionless` False for versioned names; (3) `VersionUpdate` properties `current_version "1.2"`, `latest_version "2.0"` and `updates[0].ingredient_name`; (4) `build_agent` `skipped == 0` and output folder exists; (5) rename: old file and old entry gone, new file exists; (6) move: source file gone; (7) H1 replace: old H1 absent; (8) refresh: `updated == 0`, `removed == 0`; (9) `Persistence.JsonSave`: the old test only asserts a 2-space substring, so "2-space indent" is stricter than before (fine, say so). | `test_agent_builder.py:~145-175,245-275`; `test_registry_service.py:356-372,457-490`; `test_h1_edit.py:71-72` |
| F11 | minor | 4, 5 | **Q-Case is answerable now, no Phase 3 check needed:** both `NamingService.parse_filename` and the registry legacy regex accept `[a-zA-Z0-9_]+` (mixed case `GuideCC` parses in both). The only divergent copy is `AgentBuilder`'s legacy regex (F03). The §4 "duplicated logic" list should record that difference instead. | `naming_service.py:42,48`; `registry_service.py:25,27`; `agent_builder.py:25` |
| F12 | minor | 5 | "Full suite green (`.venv` and system `python`)" contradicts the known state: `.venv` gives 169 passed + 1 error (`TclError`, not code). Gate should be "no new failure or error versus the baseline". | project `CLAUDE.md` "Known state" |
| F13 | minor | 2, 4 | `gherkin-official` may ship no `py.typed`; under `strict = true` mypy would then fail on `import gherkin...` with `import-untyped`, and §2 lists no `pyproject.toml` `[[tool.mypy.overrides]]` change. Pin the range pytest-bdd uses (facts.md: >=29, not 31/32) instead of a bare name. Baseline today: `mypy tests` is clean under strict, so tests are held to strict; pytest-bdd itself is typed. | `pyproject.toml:49-60`; facts.md L52 |
| F14 | minor | 4 | **Encoding is not mentioned.** Examples use `→`, `{l}`, `c:/tool.exe`. `Path.read_text()` without `encoding` is cp1252 on Windows with Python < 3.15 (mojibake in the catalog and in the `Meta.OverviewCurrent` compare). Say: feature files and overview are UTF-8, catalog reads with `encoding="utf-8"`, overview written with `newline="\n"`; step helpers write fixtures with `encoding="utf-8"` (as the old tests do). | `json_repository.py:42,75` (utf-8 precedent) |
| F15 | minor | 4 | Outline cell parsing: `parsers.parse('... "{x}"')` does not match an empty cell (`{}` needs >= 1 char), so a blank description cell would fail to match instead of asserting "empty". `(null)` covers None only. Non-ASCII / `/` in Examples values also end up in test IDs (cosmetic). Define one converter per cell type in `conftest.py`. | pytest-bdd/parse behaviour (spike) |
| F16 | minor | 3, 4 | Error-capture design is sound but heavier than needed: a teardown assert also fires on scenarios that already failed (double report). Simpler: ctx exposes `attempt(fn)`; `Then` steps read through `ctx.result` (raises a stored error); a teardown check runs only if the call phase passed. Also assert error **type** as well as text where the old test did (`KeyError`, `FileNotFoundError`, `ValueError`); `str(KeyError("x"))` is quoted, so match by substring. | `test_registry_service.py:149-170,229-262` |
| F17 | minor | 2 | After the deletions `tests/conftest.py` keeps `tk_root` only, so its imports `Skill` and `RegistrySchema` (lines 9-10) and `Any` become unused: remove them (black/mypy stay quiet, but it is dead code). Delete the unused `tmp_empty_registry` too. | `tests/conftest.py:3-12,29-130` |
| F18 | minor | 2, 3, 6 | Scope/simplicity: `tests/catalog/repo_files.py` (paths) is one constant (`Path(__file__).parents[2]`), fold it into `feature_catalog.py`. Diagrams omit `repo_files.py`, `tests/bdd/test_meta.py` and the context fixture; add or drop `repo_files`. Everything else (12 areas, catalog, overview) is inside decided scope. | spec §2 L31, §6 |

## 3. Proposed spec changes (wording belongs to the user; nothing applied)

F02 — scope the rejection rule to what the code does, move the registry behaviour to `Catalog.RefreshStatus`:

```diff
-| Naming.RejectUnknownPattern | A file name that matches neither pattern is rejected with "doesn't match expected pattern". | `invalid-file.txt` · `GUIDE-1-0-Test` (no extension) · `core/README.md` | naming_service, registry_service | |
+| Naming.RejectUnknownPattern | The naming service rejects a file name that matches neither pattern with "doesn't match expected pattern". | `invalid-file.txt` · `GUIDE-1-0-Test` (no extension) · path `core/README.md` | naming_service | |
-| Naming.ParseVersioned | A file name `TYPE-MAJOR-MINOR-Basename.md` yields its type, version and basename; the folder is ignored. |
+| Naming.ParseVersioned | A file name `TYPE-MAJOR-MINOR-Basename.md` yields its type, version and basename; for a path the folder is ignored. |
-| Catalog.RefreshStatus | ... | `professions/random_notes.md` → UNRECOGNIZED · `professions/GUIDE-1-0-Setup.md` → VALID, no detail | phase3_3a | |
+| Catalog.RefreshStatus | ... | `professions/random_notes.md` → UNRECOGNIZED · `core/README.md` (added with add_skill) → UNRECOGNIZED, detail "doesn't match expected pattern" · `professions/GUIDE-1-0-Setup.md` → VALID, no detail | phase3_3a, registry_service | |
```

F04 / Q-Private — drive it through the public API, no `@partial`:

```diff
-| Catalog.FallbackMetadata | ... | `some/weird/file.md` (missing) → Uncategorized, file, PARSE_ERROR | phase3_3a | Q-Private |
+| Catalog.FallbackMetadata | ... | `core/broken.md` containing bytes `FF FE 00` (not UTF-8), added with add_skill → Uncategorized, `broken`, PARSE_ERROR, detail "Cannot read file" | phase3_3a | |
-- **Q-Private:** ... Recommendation: drive it through `refresh_registry` with a file that cannot be
-  read; if that is impossible, mark the rule `@partial` with a `Gaps:` line (decided).
+- **Q-Private:** resolved in review: reachable through `add_skill` with a non-UTF-8 file
+  (`registry_service.py:645-656`); no `@partial`, no `Gaps:`.
```

F03 / F11 — fix the wiring and record the Q-Case answer:

```diff
 - **Test data:** `tmp_path` per scenario, files written by `Given` steps; no mocks of `RegistryRepository` (the
+  **Wiring:** the shared `Given a registry service` builds `RegistryService` and `AgentBuilder` **without**
+  `NamingService`, exactly as the old tests do (legacy regex branch). `Naming.*` and a few `Catalog.AddSkill`
+  rows add a column `wiring` (`legacy` / `naming service`) so both branches stay covered (coverage gate).
+  `Profession.BuildCopiesVersionless` gains rows `README.md` → `README.md` and `GUIDE_CC-1-0-X.md` → `GUIDE_CC--X.md`
+  (the only public route to `AgentBuilder`'s private rename).
-- **Q-Case:** `RegistryService` accepts the mixed-case type `GuideCC`; does `NamingService.parse_filename` too? The
-  examples keep today's behaviour of each entry point; the answer is checked in Phase 3 and a difference goes to the
-  backlog, not fixed here. Decision: keep behaviour, log the difference.
+- **Q-Case:** answered in review: both `NamingService` and the registry regex accept `[a-zA-Z0-9_]+`
+  (`naming_service.py:42,48`; `registry_service.py:25,27`), no difference. Only `AgentBuilder`'s legacy regex differs
+  (`[A-Z_]+`, `agent_builder.py:25`); add it to the duplicated-logic list in §4.
```

F05 — register tags (and drop the dangling `-m` sentence):

```diff
 Modify:
-- `pytest.ini`: `bdd_features_base_dir = tests/features`
+- `pytest.ini`: `bdd_features_base_dir = tests/features`; register the rule tags (`partial`, `deprecated`, `defect`)
+  under `markers` (needed by `--strict-markers`)
-  `pytest tests/bdd/test_naming.py`, one rule with `-m <tag>` only if a tag is added (see §4).
+  `pytest tests/bdd/test_naming.py`, one scenario with `-k "<scenario title>"`.
```

F06 — add a risk and a Meta check:

```diff
+- **Same-titled scenarios:** pytest-bdd binds a scenario by title, so a duplicate title in one module can be skipped
+  silently. The spike verifies it; `Meta.FeatureStructure` also requires unique scenario titles per feature file and
+  the catalog scenario count to equal the number of collected scenario tests for that file.
```

F07 / F13 — fix the import root and the mypy side:

```diff
+- **Import root:** add `tests/__init__.py` and `tests/bdd/__init__.py`; steps import `from tests.catalog.feature_catalog
+  import ...` (works for pytest `rootdir` on `sys.path` and for mypy `explicit_package_bases`). Spike checks
+  `pytest` and `mypy src tests` both. If `gherkin` has no `py.typed`, add `[[tool.mypy.overrides]] module = "gherkin.*"
+  ignore_missing_imports = true` to `pyproject.toml`.
-- `pyproject.toml`: `[dev]` gets `pytest-bdd>=9.0` and `gherkin-official` (the catalog imports it directly)
+- `pyproject.toml`: `[dev]` gets `pytest-bdd>=9.0` and `gherkin-official` in the range pytest-bdd allows (catalog
+  imports it directly); possible mypy override (see §4)
```

F01 / F12 — gates:

```diff
-- Full suite green (`.venv\Scripts\python -m pytest` and system `python -m pytest`), `mypy src tests` clean,
-  black clean.
+- No new failure versus baseline: `.venv` 169 passed + 1 known `TclError` error; system `python -m pytest` all
+  passed after `pip install -e ".[dev]"` into the system Python (user action, the pre-push hook uses it);
+  `mypy src tests` clean, black clean.
```

F08 — give the Meta rules examples (synthetic feature text, so they are not vacuous):

```diff
-| Meta.RuleStatusDerived | ... | catalog self-check | new | |
+| Meta.RuleStatusDerived | ... | `@partial` rule with scenario and `Gaps:` → partial · `@partial` without `Gaps:` → error · `@partial` without scenario → error · `@deprecated` with a scenario → error · no scenario, no tag → untested · `@defect` → defect | new | |
-| Meta.FeatureStructure | ... | catalog self-check | new | |
+| Meta.FeatureStructure | ... | scenario outside a `Rule:` → error · unparsable text → error · two scenarios with the same title in one file → error · real `tests/features` → ok | new | |
-| Meta.FeatureRuleIds | ... | catalog self-check | new | |
+| Meta.FeatureRuleIds | ... | `Naming.ParseVersioned` in `Naming.feature` → ok · `ParseVersioned` → error · `Move.X` in `Naming.feature` → error · same ID twice → error | new | |
-| Meta.OverviewCurrent | ... | catalog self-check; `UPDATE_RULES_OVERVIEW=1` rewrites | new | |
+| Meta.OverviewCurrent | ... | file equals render → ok · one rule wording changed → error · CRLF vs LF only → ok · `UPDATE_RULES_OVERVIEW=1` → file rewritten | new | |
```

F09 — define the shared Given and seeding (new bullet in §3):

```diff
+- **Standard library:** `Given the standard library` writes the old `tmp_repo_structure` (core: General 1.2 and 1.3 with
+  H1s, platform/python: coding-convention-python 1.0, workflows: WORKFLOW-1-0-testing, empty `.archive`) and an empty
+  `registry.json` in `tmp_path`. Move/Archive scenarios seed the registry as JSON (`status`, `is_enabled`, posix `path`)
+  because add_skill gives `UNRECOGNIZED` to names such as `test-skill.md`.
```

F10 — rows to extend (examples to add):

```diff
-| Conventions.RoundTrip | ... | custom FileNaming → same after to/from dict · default → save ... |
+| Conventions.RoundTrip | ... | custom FileNaming (version_format `X.Y`, types `CUSTOM,TYPE`, output `{TYPE}_{DESCRIPTION}`, separator `-`) → all five fields read back · default → save ... |
-| Profession.NewerVersionWarning | ... update 1.2 → 2.0 shows "1.2" and "2.0" |
+| Profession.NewerVersionWarning | ... update 1.2 → 2.0: current "1.2", latest "2.0", text "GUIDE-1-2-General: 1.2 → 2.0" |
```

F14 / F18 (small):

```diff
+- **Encoding:** feature files, overview and fixtures are UTF-8; the catalog reads with `encoding="utf-8"` and writes the
+  overview with `newline="\n"`.
-  `tests/catalog/__init__.py`, `tests/catalog/feature_catalog.py` (parse, status), `tests/catalog/overview_renderer.py`,
-  `tests/catalog/repo_files.py` (paths)
+  `tests/catalog/__init__.py`, `tests/catalog/feature_catalog.py` (parse, status, repo paths),
+  `tests/catalog/overview_renderer.py`
```

## 4. Check results without a finding

- 14 files / 142 tests: counted (20+13+10+14+7+3+5+15+7+5+3+4+5+31). 12 feature files = 12 areas in §5. §2, §3, §6 agree except F18.
- CI (`pytest tests/ -v`, `mypy --strict src/`) needs no edit; `pip install -e ".[dev]"` brings the new packages.
  `.doc/` and `tests/features/` are not gitignored (`git check-ignore` empty). CONTRIBUTING.md:56-63 and README.md:113-121 are the doc touch points, both in §2.
- Scenario Outline under `Rule:` and `target_fixture` stay as spike items (correct as written). Python 3.10: nothing in the plan needs 3.11+.
