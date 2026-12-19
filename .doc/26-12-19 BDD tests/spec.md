# Spec — BDD tests (pytest-bdd + rule catalog)

Status: APPROVED (Phase 1, 2026-12-19; Phase 1b findings applied, see `spec-review.md`). Rule wording in §5 approved by the user.

## 1. Context & Goal

The suite is ~170 plain pytest tests in 21 flat files. Goal: move every non-UI test (14 files, ~142 tests) to the
rule-based BDD process of the `test-review` skill, in Python:

- Rules live in Gherkin feature files under `tests/features/`; the `Rule:` title is a stable ID `<Area>.<RuleName>`,
  its description is the wording the user owns.
- Examples are scenarios under their `Rule:` (Scenario Outline + Examples rows where cases share steps), run by
  **pytest-bdd** inside the normal pytest run.
- A Python **catalog** parses the feature files, derives each rule's status, runs the `Meta` consistency checks and
  generates `.doc/rules-overview.md`. Drift fails the test run.
- No production code changes. The behaviour the old tests prove is preserved; the old test files are deleted once
  their rules are green as scenarios.
- Out of scope: the 7 Tk-dependent test files (they stay plain pytest); a Python template for the AiPrompts
  `test-review` skill (follow-up after this feature).

Areas are cut by behaviour, not by class (user decision), so a rename of a class never changes a rule ID.

## 2. Affected Files

Create:
- `tests/features/Naming.feature`, `Conventions.feature`, `Persistence.feature`, `RegistryFile.feature`,
  `Catalog.feature`, `Rename.feature`, `Heading.feature`, `Archive.feature`, `Move.feature`,
  `Profession.feature`, `Settings.feature`, `Meta.feature`
- `tests/bdd/conftest.py` (shared steps and fixtures: temp library, registry service, error capture)
- `tests/bdd/test_<area>.py` per feature file (`scenarios(...)` binding + area-specific steps)
- `tests/catalog/__init__.py`, `tests/catalog/feature_catalog.py` (parse, status, repo root constant),
  `tests/catalog/overview_renderer.py`, `tests/catalog/samples/*.feature` (good and bad sample files for the Meta examples;
  outside `tests/features`, so never bound as scenarios)
- `.doc/rules-overview.md` (generated, committed)

Modify:
- `pyproject.toml`: `[dev]` gets `pytest-bdd>=9.0` and `gherkin-official>=29,!=31.*,!=32.*` (the range pytest-bdd
  uses; the catalog imports it directly); `[tool.mypy]` `mypy_path` becomes `["src", "tests"]`; a
  `[[tool.mypy.overrides]]` for `gherkin.*` only if the package ships no `py.typed` (checked in the spike)
- `pytest.ini`: `bdd_features_base_dir = tests/features`; `pythonpath = src tests` (so `import catalog` resolves at
  runtime as it does for mypy); markers `partial`, `deprecated`, `defect` registered (`--strict-markers` rejects
  unregistered Gherkin tags)
- `.git/hooks/pre-push` (local, not versioned): run pytest and mypy with `.venv\Scripts\python` instead of the system
  `python`, which has no pytest-bdd (user decision)
- `CLAUDE.md` (project, gitignored; its mirror syncs): Workflow slots **Example Mapping tests** and **Test Review**,
  the test-stack line in Project
- `CONTRIBUTING.md`, `README.md` (test section, if they describe the test layout)

Delete (after their rules are green):
- `tests/test_naming_service.py`, `test_conventions_schema.py`, `test_conventions_repository.py`, `test_models.py`,
  `test_json_repository.py`, `test_settings_service.py`, `test_registry_service.py`, `test_registry_repository.py`,
  `test_agent_builder.py`, `test_archive_service.py`, `test_h1_edit.py`, `test_phase3_3a.py`, `test_move_skills.py`,
  `test_rename_suggestions.py`
- Fixtures in `tests/conftest.py` that only these files used (`sample_skill`, `tmp_registry`, `tmp_agent_config`, ...),
  checked by grep before removal (also the unused `tmp_empty_registry`, and the imports `Skill`, `RegistrySchema`, `Any`
  that become unused); `tk_root` stays.

Unchanged: everything under `src/`; the 7 UI test files.

## 3. Architecture & Data Flow

- **Binding:** each `tests/bdd/test_<area>.py` calls `scenarios("<Area>.feature")`; pytest collects every scenario
  as a normal test, so `pytest`, the pre-push hook and CI need no change. Filter one area with
  `pytest tests/bdd/test_naming.py`, one rule with `-m <tag>` only if a tag is added (see §4).
- **Steps:** declarative (`Given a library with "core/GUIDE-1-2-General.md"`, `When the file name "<name>" is parsed`,
  `Then the type is "<type>"`). Shared vocabulary (library files, registry service, "the operation fails with
  <error> mentioning <text>") lives in `tests/bdd/conftest.py`; area-only steps live in the area module.
  A step talks to the public API of the production class (`NamingService`, `RegistryService`, `AgentBuilder`, ...).
  Private methods (`_extract_metadata`, `_make_versionless_name`, `_extract_h1_heading`,
  `_extract_metadata_intelligently`, `_load_registry`) are no longer called; their examples go through the public
  method that uses them.
- **State between steps:** a per-scenario context fixture (dataclass: repo root, service, last result, last error).
  `When` steps call `ctx.attempt(fn)`, which stores the result or the exception. `Then` steps read `ctx.result`, which
  re-raises a stored error, so an unexpected error fails the scenario at the first `Then`. `Then the operation fails
  with <ErrorType> mentioning "<text>"` checks both the type and a substring (as the old tests did; `str(KeyError)` is
  quoted, hence substring).
- **Wiring (decided):** services are built exactly as the old tests built them: `RegistryService` **without**
  `NamingService` (the legacy regex branch), `AgentBuilder(registry_service, repo_root)`; `NamingService` scenarios
  use `NamingService(ConventionsSchema.get_default())`. This preserves today's behaviour and coverage. The production
  wiring (`main.py`, with `NamingService`) stays untested by these rules; logged in `.doc/plans-issues.md`.
- **Test data:** `tmp_path` per scenario, files written with `encoding="utf-8"` by `Given` steps. Shared Givens:
  `Given the standard library` (the old `tmp_repo_structure`: `core/GUIDE-1-2-General.md`, `core/GUIDE-1-3-General.md`,
  `platform/python/GUIDE-1-0-coding-convention-python.md`, `workflows/WORKFLOW-1-0-testing.md`, `.archive/`, with
  their H1s) and an empty registry; `Given a registered skill ...` for single entries. No mocks of `RegistryRepository`:
  the Move and Archive scenarios whose file names do not match the naming pattern (`core/test-skill.md`, ...) start
  from a registry **seeded as JSON** (`Skill.to_dict` keys incl. `status`, `is_enabled`, posix `path`), because
  `add_skill` would register them as Unrecognized while the old tests expect Valid.
- **Cell converters:** one converter per cell type in `tests/bdd/conftest.py` (int, bool, status enum, path,
  `(null)` → None, `(empty)` → ""), because `parse` patterns do not match an empty cell.
- **Catalog** (`tests/catalog/`, plain Python, typed for `mypy src tests`):
  - `feature_catalog.py` parses every `tests/features/*.feature` with the `gherkin-official` parser (the same parser
    pytest-bdd uses) into `RuleEntry(id, area, description, tags, scenario_count, file)`; derives status
    (tested / untested / partial with `Gaps:` / deprecated / defect).
  - `overview_renderer.py` renders `.doc/rules-overview.md` (per area: ID, status, wording, scenario count).
  - `Meta.feature` scenarios: `Meta.FeatureStructure` (every file parses, every scenario is inside a `Rule:`),
    `Meta.FeatureRuleIds` (`<Area>.<RuleName>` format, unique, area equals file name), `Meta.RuleStatusDerived`
    (`@partial` needs a scenario and `Gaps:`, `@deprecated` allows none), `Meta.OverviewCurrent` (file equals render,
    line endings ignored; `UPDATE_RULES_OVERVIEW=1` rewrites it). `Meta.SingleCatalog` is not needed (no legacy
    `rules.md`).
- **SOLID:** catalog parsing, status derivation and rendering are separate functions (SRP); steps depend on the
  production classes' public API only, so a private refactor never breaks a scenario.

## 4. Edge Cases & Risks

- **Scenario Outline under `Rule:`:** not shown in pytest-bdd docs. First Phase 3 task is a spike that proves it;
  fallback: `Example:` per case under the `Rule:`.
- **Lost assertions:** a scenario may silently check less than the old test. Mitigation: coverage of `src/` measured
  before and after (`pytest --cov=src --cov-branch`); any drop is a finding. Each old test is mapped to a rule in §5.
- **Silent-green steps:** a `Then` that matches but asserts nothing, or an Examples cell with trailing whitespace.
  Steps parse cells with explicit converters; `(null)` for None; text cells quoted.
- **Error capture:** handled by `ctx.result` re-raising (§3); no teardown check, so a failed scenario is not
  reported twice.
- **Silent skip:** pytest-bdd names tests after the scenario title; two same-titled scenarios in one file may bind
  once and skip the other without error. Guarded by `Meta.FeatureStructure` (unique titles per file); the spike
  confirms the pytest-bdd behaviour.
- **Encoding:** feature files, samples and the overview are UTF-8; the catalog reads with `encoding="utf-8"` and
  writes the overview with `newline="\n"` (Windows default cp1252 would garble `→`).
- **Markers:** every Gherkin tag becomes a pytest marker; with `--strict-markers` each tag used must be registered in
  `pytest.ini`. A new tag is a `pytest.ini` change in the same task.
- **Pre-push on `.venv`:** `.venv` has one known Tk error (`test_mainwindow_has_tabs`, `TclError`); the gate is
  "no new failure or error versus the baseline", not "all green".
- **Windows paths:** examples use `/` in feature files; steps convert with `Path`.
- **mypy:** pre-push runs `mypy src tests`; step functions and catalog are fully annotated. CI runs `mypy --strict src/`
  only, unaffected.
- **Python 3.10:** pytest-bdd 9 supports 3.10-3.14; no 3.11+ syntax in tests.
- **Config split:** `pytest.ini` overrides `pyproject.toml [tool.pytest.ini_options]`; the new setting goes into
  `pytest.ini`. Removing the dead pyproject section is out of scope (backlog).
- **Dependency (decided):** the catalog imports `gherkin` directly, so `gherkin-official` is listed in `[dev]` next to
  pytest-bdd (same version range) instead of relying on the transitive install.
- **Duplicated logic found while mapping** (not changed here, goes to `.doc/plans-issues.md`): version-less renaming
  exists in `NamingService.make_versionless` and `AgentBuilder._make_versionless_name`; parent-type/known-type logic in
  `NamingService` and `ConventionsSchema`; file-name parsing in `NamingService.parse_filename` and
  `RegistryService._extract_metadata` (both accept `[a-zA-Z0-9_]+` types); `AgentBuilder`'s own legacy regex accepts only
  `[A-Z_]+` (no digits, no lowercase), so it diverges from `NamingService`.

## 5. Verification Strategy — Rules & Examples

Example Mapping: yes (the feature is the migration itself). All rules are **Migrated** (existing behaviour, wording
new). Source = the old test(s) the examples come from.

| Rule ID | Wording (proposed) | Examples (input → expected) | Source | Open questions |
|---|---|---|---|---|
| Naming.ParseVersioned | A file name `TYPE-MAJOR-MINOR-Basename.md` yields its type, version and basename; for a path, only the file name counts. | `GUIDE-1-2-General.md` → GUIDE, 1, 2, General, not version-less · `GUIDE_CC-1-0-CodingConvention.md` → GUIDE_CC, 1, 0, CodingConvention · path `prompts/GUIDE-1-2-General.md` (extract_metadata) → GUIDE, 1, 2, General · registry add of `core/GuideCC-1-0-CodingConvention.md` → GuideCC, 1, 0, CodingConvention | naming_service, registry_service | |
| Naming.ParseVersionless | A file name `TYPE--Basename.md` yields its type and basename with version 0.0 and is marked version-less. | `GUIDE--General.md` → GUIDE, 0, 0, General · `prompts/SPACE--WebDev.md` → SPACE, 0, 0, WebDev | naming_service, registry_service | |
| Naming.RejectUnknownPattern | A file name that matches neither pattern is rejected with "doesn't match expected pattern". | `invalid-file.txt` · `GUIDE-1-0-Test` (no extension) (NamingService only; the registry registers such files as Unrecognized, see Catalog.RefreshStatus) | naming_service | |
| Naming.ValidateFilename | Validation answers yes for versioned and version-less names, no for anything else. | `GUIDE-1-0-Test.md` → yes · `GUIDE--Test.md` → yes · `invalid.txt` → no | naming_service | |
| Naming.MakeVersionless | The version-less name drops the version; a version-less or unknown name is returned unchanged. | `GUIDE-1-2-General.md` → `GUIDE--General.md` · `GUIDE_CC-1-0-CodingConvention.md` → `GUIDE_CC--CodingConvention.md` · `GUIDE--General.md` → same · `random-file.txt` → same · `README.md` → same | naming_service, agent_builder | |
| Naming.MakeVersioned | A type, version and basename build the versioned file name. | GUIDE 1.3 General → `GUIDE-1-3-General.md` · GUIDE_CC 2.0 CodingConvention → `GUIDE_CC-2-0-CodingConvention.md` | naming_service | |
| Naming.ParentType | A subtype's parent type is the part before the type separator; a plain type is its own parent. | GUIDE → GUIDE · GUIDE_CC → GUIDE · SPACE_WEB → SPACE · separator `-`: GUIDE-CC → GUIDE | naming_service, conventions_schema | |
| Naming.KnownType | A type is known when it or its parent type is a supported type. | GUIDE, SPACE, GUIDE_CC, SPACE_WEB → known · UNKNOWN, UNKNOWN_SUB → unknown | naming_service, conventions_schema | |
| Conventions.Defaults | Without a conventions file the defaults apply: pattern `{TYPE}-{VERSION}-{DESCRIPTION}`, version format `X-Y`, output `{TYPE}--{DESCRIPTION}`, separator `_`, GUIDE supported. | new FileNaming · new ConventionsSchema · get_default · repository default | conventions_schema, conventions_repository | |
| Conventions.MissingFieldsDefault | A conventions file with missing fields gets the default for each missing field. | `{}` → defaults · `{file_naming: {pattern: custom, type_separator: "."}}` → custom, `.`, rest default · all five fields given (`{TYPE}_{VERSION}_{DESCRIPTION}`, `X.Y`, `[CUSTOM, TYPE]`, `{TYPE}_{DESCRIPTION}`, `-`) → all five read | conventions_schema | |
| Conventions.RoundTrip | Saved conventions load back with the same values; saving creates the file and its folder. | custom FileNaming → same after to/from dict · default → save to `.apm/conventions.json` → file exists, same pattern | conventions_schema, conventions_repository | |
| Conventions.LoadErrors | Loading a missing conventions file fails with FileNotFoundError, a malformed one with ValueError. | missing → FileNotFoundError · `{ invalid json }` → ValueError · valid file → loaded | conventions_repository | |
| Conventions.LoadOrDefaultWarns | Load-or-default never fails: it returns the defaults and a warning when the file is missing or malformed, no warning when no file is given or the file is valid. | none → defaults, 0 warnings · valid → loaded, 0 · missing → defaults, 1 "not found" · `not json` → defaults, 1 "Invalid" | conventions_repository | |
| Persistence.JsonLoad | Loading JSON returns its content; a missing file fails with "File not found", invalid JSON with "Invalid JSON". | `{"key":"value","number":42}` → same · missing · `{invalid json content}` | json_repository | |
| Persistence.JsonSave | Saving JSON creates the file and missing parent folders, replaces existing content and writes indented JSON. | new file · existing `{"old":"data"}` → only new content · `nested/dir/file.json` · output has newlines and 2-space indent (stricter than the old substring check) | json_repository | |
| RegistryFile.SkillRoundTrip | A skill entry keeps name, path, description, type, version and basename through save and load. | test-guide dict → Skill · Skill → dict · round trip | models | |
| RegistryFile.VersionRequired | A registry without a `version` field is rejected with "Missing 'version' field". | `{ingredients: {}}` | models | |
| RegistryFile.KeyMatchesName | Every registry entry's key must equal its skill name, otherwise loading fails with "name mismatch". | key `wrong-key` for `python-conventions` · file with `correct-key`/`wrong-name` | models, registry_repository | |
| RegistryFile.StoredUnderIngredients | The registry file stores skills under the legacy key `ingredients`. | to_dict has `ingredients.python-conventions` · from_dict reads it | models | |
| RegistryFile.LoadSave | A saved registry loads back with the same version and skills; loading a missing file fails with FileNotFoundError. | save new · round trip of sample registry · missing | registry_repository | |
| Catalog.AddSkill | Adding a file creates an entry named after the file stem with metadata from the file name and the H1 as description, unless a description is given. | `core/GUIDE-1-2-General.md` → GUIDE 1.2 General, "General Coding Conventions" · with "Custom Description" → that text | registry_service | |
| Catalog.AddSkillRejects | Adding fails for a skill that is already registered ("already exists") and for a file that does not exist. | add twice · `core/NONEXISTENT.md` | registry_service | |
| Catalog.DescriptionFallback | When a file has no H1, its description is the file stem. | `GUIDE-1-0-NoHeading.md` "No heading here." → GUIDE-1-0-NoHeading | registry_service | |
| Catalog.RemoveSkill | Removing deletes the entry; removing an unknown name fails with "not found". | remove added · remove `nonexistent` | registry_service | |
| Catalog.GetSkill | Looking up a name returns its entry, or nothing for an unknown name. | added → entry · `nonexistent` → none | registry_service | |
| Catalog.ListSortedByName | Listing returns all entries sorted by name; an empty registry lists nothing. | empty → [] · General 1.2 + python → python first | registry_service | |
| Catalog.UpdatePath | A skill's path can be changed to an existing file; an unknown name or a missing file fails. | 1.2 → 1.3 path · `nonexistent` → KeyError · `missing/path.md` → FileNotFoundError | registry_service | |
| Catalog.Refresh | Refresh adds new files from the given folders, removes entries whose file is gone and reports a missing folder as an error. | core → 2 added, 0 updated, 0 removed · 3 folders → 4 added · `nonexistent` → 0, error "not found" · deleted file → 1 removed, entry gone | registry_service | |
| Catalog.RefreshStatus | Refresh registers files that do not match the naming pattern as Unrecognized with "Pattern mismatch", matching files as Valid, and neither is an error. | `professions/random_notes.md` → UNRECOGNIZED · `professions/GUIDE-1-0-Setup.md` → VALID, no detail | phase3_3a | |
| Catalog.FallbackMetadata | A file whose metadata cannot be read gets type Uncategorized, its stem as basename and status Parse error. | add `core/broken.md` containing invalid UTF-8 bytes → Uncategorized, broken, PARSE_ERROR (reached through `add_skill`, `registry_service.py:645-656`) | phase3_3a | |
| Catalog.VersionLookup | All versions of a basename are listed newest first, and the latest one can be asked for; an unknown basename has none. | General 1.2 + 1.3 → [1.3, 1.2] · latest → 1.3 · `Nonexistent` → none | registry_service | |
| Rename.RenamesFileAndEntry | Renaming changes the file name on disk and replaces the registry entry; other skills stay. | General 1.2 → RenamedGeneral 1.3: old file and old entry gone, new file and entry exist · rename python skill, General stays, still 2 | registry_service | |
| Rename.Rejects | Renaming an unknown skill fails, and renaming onto an existing file fails with "already exists". | `nonexistent` · General 1.2 → Target 1.3 (exists) | registry_service | |
| Rename.SameNameNoop | Renaming to the current name leaves the file and the entry as they are. | General 1.2 → General 1.2 | registry_service | |
| Rename.SuggestFromH1 | For a badly named file, the H1 is suggested as a PascalCase basename. | `random_file.md` "# Setup Guide" → SetupGuide | rename_suggestions | |
| Rename.SuggestFromFrontmatter | YAML frontmatter `type`, `version` and `name` become a suggestion. | type PROMPT, version 2.1, name "Awesome Generator" → PROMPT 2.1 AwesomeGenerator | rename_suggestions | |
| Rename.SuggestFromFileName | The cleaned file stem is always offered as a PascalCase suggestion. | `my-cool_script.md` → MyCoolScript | rename_suggestions | |
| Rename.SuggestedTypeDefaultsToGuide | A suggestion whose type would be Uncategorized gets type GUIDE. | H1 suggestion for an Uncategorized skill → GUIDE · frontmatter `type: Uncategorized` → GUIDE | rename_suggestions | |
| Rename.SkipSuggestionEqualToName | An H1 suggestion that equals the current stem is not offered. | `SetupGuide.md` "# SetupGuide" → no H1 suggestion, file-name suggestion present | rename_suggestions | |
| Heading.ReplaceH1 | Changing a skill's title replaces the H1 in the file and the entry's description. | "# General Coding Conventions" → "# New General Guide", old H1 absent | h1_edit | |
| Heading.InsertWhenMissing | A file without H1 gets one at the top, or right after its frontmatter. | "Just some content." → starts with "# Added Title" · frontmatter, no H1 → frontmatter kept, H1 after it | h1_edit | |
| Heading.KeepFrontmatter | Replacing the H1 keeps the frontmatter unchanged. | `---\ntype: GUIDE\n---` + "# Old Title" → same frontmatter, "# New Title" | h1_edit | |
| Heading.UnknownSkill | Changing the title of an unknown skill does nothing and reports failure. | `NonExistent` → false | h1_edit | |
| Archive.ArchiveSkill | Archiving moves the file under `.archive/` keeping its folder, sets status Archived and disables it. | `core/GUIDE-1-0-Test.md` → `.archive/core/GUIDE-1-0-Test.md`, ARCHIVED, disabled, count 1 | archive_service | |
| Archive.RestoreSkill | Restoring moves the file back, sets status Valid and leaves it disabled. | archived Test → `core/...`, VALID, disabled, count 1 | archive_service | Q-Disabled |
| Archive.CollisionSkips | Archive or restore skips a skill whose destination file already exists and changes nothing. | archive with existing archive copy → 0, still VALID · restore with existing original → 0, still ARCHIVED | archive_service | |
| Archive.IgnoresInapplicable | Archive or restore of an unknown skill, or restore of a skill that is not archived, does nothing. | archive `NONEXISTENT` → 0 · restore `NONEXISTENT` → 0 · restore valid Test → 0, VALID | archive_service | |
| Move.MoveSkill | Moving puts the file into the target folder and updates the entry's path. | `core/test-skill.md` → platform, source gone, VALID | move_skills | |
| Move.IntoArchive | Moving into the archive folder archives and disables the skill. | → `.archive`, ARCHIVED, disabled | move_skills | |
| Move.OutOfArchive | Moving out of the archive folder makes the skill Valid and leaves it disabled. | `.archive/test-restore.md` → core, VALID, disabled | move_skills | Q-Disabled |
| Move.CollisionSkips | Moving onto an existing file does nothing and keeps both files. | `collision.md` in core and platform → 0, contents unchanged | move_skills | |
| Profession.ConfigFile | A profession file lists skill names; it saves and loads back, and a missing or invalid file fails ("Invalid JSON"). | 2 skills loaded · save/load `guide1, guide2` · missing · `{invalid json}` | models | |
| Profession.ReferencesExist | Every skill a profession lists must exist in the registry ("Invalid ingredient references"). | `python-conventions` → ok · `nonexistent` → fails | models | |
| Profession.BuildCopiesVersionless | Building copies each selected skill into the output folder, creating it, under its version-less name. | 2 skills → copied 2, skipped 0, output exists, `GUIDE--General.md`, `GUIDE--coding-convention-python.md`, no versioned name · nested output created | agent_builder | |
| Profession.BuildMissingSkillFails | Building fails with "Missing skills" when the profession lists an unknown skill. | `NONEXISTENT` | agent_builder | |
| Profession.BuildSkipsUnchanged | A second build skips files that have not changed. | build twice → copied 0, skipped 2 | agent_builder | |
| Profession.NewerVersionWarning | A profession that uses an older version of a skill gets a warning naming both versions; an up-to-date one gets none. | General 1.2 selected, 1.3 exists → 1 update for GUIDE-1-2-General, current 1.2, latest 1.3, text "1.2 → 1.3", also in build warnings · 1.3 selected → none · update 1.2 → 2.0: current version "1.2", latest version "2.0" | agent_builder | |
| Profession.SyncStatus | Each selected skill reports Not deployed before the first build and In sync after it. | empty output → not_deployed ×2 · after build → in_sync ×2 | agent_builder | |
| Settings.MergeToolDefault | Without a settings file the merge tool is "manual", and reading settings writes no file. | no file → manual, no file created | settings_service | |
| Settings.MergeToolPersisted | A saved merge-tool setting is written to the file and read back by a new instance. | custom_tool, path, 2-way and 3-way args → same | settings_service | |
| Settings.KeepsOtherKeys | A settings file without merge tool gives the default merge tool and keeps its other values. | `{some_other_setting: 123}` → manual, 123 | settings_service | |
| Meta.FeatureStructure | Every feature file parses, every scenario is inside a `Rule:`, and scenario titles are unique within a file. | real feature files → ok · sample with a scenario outside a Rule → fails · sample with a syntax error → fails · sample with two same-titled scenarios → fails | new | |
| Meta.FeatureRuleIds | Every rule ID has the form `<Area>.<RuleName>`, matches its file's area and is unique. | real files → ok · sample `Rule: naming parse` → bad format · `Naming.X` in `Catalog.feature` → wrong area · same ID in two samples → duplicate | new | |
| Meta.RuleStatusDerived | `@partial` needs a scenario and a `Gaps:` line; `@deprecated` allows no scenario. | samples: rule with scenario → tested · without → untested · `@partial` + Gaps + scenario → partial · `@partial` without Gaps → fails · `@deprecated` with scenario → fails · `@defect` → defect flag · real files → ok | new | |
| Meta.OverviewCurrent | `.doc/rules-overview.md` equals the overview rendered from the feature files. | committed overview → equal (CRLF vs LF ignored) · sample set rendered → expected text · `UPDATE_RULES_OVERVIEW=1` → file rewritten | new | |

Feature file = the Rule ID's area (`Naming.*` → `tests/features/Naming.feature`).

Decided questions (user, 2026-12-19, all as recommended; refined by Phase 1b):
- **Q-Case:** resolved by Phase 1b: both `NamingService` and the registry regex accept `GuideCC`; only `AgentBuilder`'s
  legacy regex differs (backlog).
- **Q-Private:** resolved by Phase 1b: `Catalog.FallbackMetadata` is reached through `add_skill` with an invalid
  UTF-8 file; no `@partial`.
- **Q-Disabled:** a restored skill stays disabled (today's behaviour in both Archive and Move). Decision: keep it
  as the rule, since the user re-enables it on purpose.

Required automated checks:
- Every old test above is covered by at least one scenario of its rule (mapping in the Source column).
- `.venv\Scripts\python -m pytest`: no new failure or error versus the baseline (today 169 passed, 1 Tk error);
  `mypy src tests` clean, black clean; the pre-push hook passes on `.venv`.
- `src/` line and branch coverage after migration ≥ before (baseline measured in the first Phase 3 task).
- `Meta` scenarios green; `.doc/rules-overview.md` committed and current.

Manual check: none. No production code or UI changes; the proof is the test run, the coverage comparison and the
generated overview.

## 6. Diagrams

```plantuml
@startuml
title Test run data flow
actor Developer
participant "pytest" as P
participant "pytest-bdd\n(scenarios())" as B
database "tests/features/*.feature" as F
participant "steps\n(tests/bdd)" as S
participant "production API\n(src/services, src/repositories)" as API
participant "catalog\n(tests/catalog)" as C
database ".doc/rules-overview.md" as O

Developer -> P : pytest
P -> B : collect tests/bdd/test_*.py
B -> F : parse Rule / Scenario Outline
B -> S : run Given / When / Then
S -> API : public calls on tmp_path data
P -> B : Meta.feature scenarios
B -> C : catalog checks
C -> F : parse rules, tags, scenarios
C -> O : compare (or rewrite with UPDATE_RULES_OVERVIEW=1)
@enduml
```

```plantuml
@startuml
title Components
package "tests" {
  folder "features" as F
  package "bdd" as BDD {
    component "conftest.py\nshared steps, context" as CF
    component "test_<area>.py\nscenarios + area steps" as AS
  }
  package "catalog" as CAT {
    component "feature_catalog" as FC
    component "overview_renderer" as OR
  }
  component "test_*.py (UI, unchanged)" as UI
}
package "src" {
  component "services / repositories / models" as SRC
}
AS --> F : binds
AS --> CF
AS --> SRC : public API
CF --> SRC
AS --> FC : Meta steps
FC --> F : gherkin parser
OR --> FC
UI --> SRC
@enduml
```
