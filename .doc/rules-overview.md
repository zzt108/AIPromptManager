# Rules overview

Generated from `tests/features/*.feature`. Do not edit by hand: run `$env:UPDATE_RULES_OVERVIEW=1; pytest tests/bdd/test_meta.py` (PowerShell) to rewrite it.

## Archive

| Rule | Status | Scenarios | Wording |
|---|---|---|---|
| Archive.ArchiveSkill | tested | 1 | Archiving moves the file under `.archive/` keeping its folder, sets status Archived and disables it. |
| Archive.RestoreSkill | tested | 1 | Restoring moves the file back, sets status Valid and leaves it disabled. |
| Archive.CollisionSkips | tested | 2 | Archive or restore skips a skill whose destination file already exists and changes nothing. |
| Archive.IgnoresInapplicable | tested | 3 | Archive or restore of an unknown skill, or restore of a skill that is not archived, does nothing. |

## Catalog

| Rule | Status | Scenarios | Wording |
|---|---|---|---|
| Catalog.AddSkill | tested | 2 | Adding a file creates an entry named after the file stem with metadata from the file name and the H1 as description, unless a description is given. |
| Catalog.AddSkillRejects | tested | 2 | Adding fails for a skill that is already registered ("already exists") and for a file that does not exist. |
| Catalog.DescriptionFallback | tested | 1 | When a file has no H1, its description is the file stem. |
| Catalog.RemoveSkill | tested | 2 | Removing deletes the entry; removing an unknown name fails with "not found". |
| Catalog.GetSkill | tested | 2 | Looking up a name returns its entry, or nothing for an unknown name. |
| Catalog.ListSortedByName | tested | 3 | Listing returns all entries sorted by name; an empty registry lists nothing. |
| Catalog.UpdatePath | tested | 3 | A skill's path can be changed to an existing file; an unknown name or a missing file fails. |
| Catalog.Refresh | tested | 4 | Refresh adds new files from the given folders, removes entries whose file is gone and reports a missing folder as an error. |
| Catalog.RefreshStatus | tested | 2 | Refresh registers files that do not match the naming pattern as Unrecognized with "Pattern mismatch", matching files as Valid, and neither is an error. |
| Catalog.FallbackMetadata | tested | 1 | A file whose metadata cannot be read gets type Uncategorized, its stem as basename and status Parse error. |
| Catalog.VersionLookup | tested | 3 | All versions of a basename are listed newest first, and the latest one can be asked for; an unknown basename has none. |

## Conventions

| Rule | Status | Scenarios | Wording |
|---|---|---|---|
| Conventions.Defaults | tested | 1 | Without a conventions file the defaults apply: pattern `{TYPE}-{VERSION}-{DESCRIPTION}`, version format `X-Y`, output `{TYPE}--{DESCRIPTION}`, separator `_`, GUIDE supported. |
| Conventions.MissingFieldsDefault | tested | 3 | A conventions file with missing fields gets the default for each missing field. |
| Conventions.RoundTrip | tested | 2 | Saved conventions load back with the same values; saving creates the file and its folder. |
| Conventions.LoadErrors | tested | 1 | Loading a missing conventions file fails with FileNotFoundError, a malformed one with ValueError. |
| Conventions.LoadOrDefaultWarns | tested | 3 | Load-or-default never fails: it returns the defaults and a warning when the file is missing or malformed, no warning when no file is given or the file is valid. |

## Heading

| Rule | Status | Scenarios | Wording |
|---|---|---|---|
| Heading.ReplaceH1 | tested | 1 | Changing a skill's title replaces the H1 in the file and the entry's description. |
| Heading.InsertWhenMissing | tested | 2 | A file without H1 gets one at the top, or right after its frontmatter. |
| Heading.KeepFrontmatter | tested | 1 | Replacing the H1 keeps the frontmatter unchanged. |
| Heading.UnknownSkill | tested | 1 | Changing the title of an unknown skill does nothing and reports failure. |

## Meta

| Rule | Status | Scenarios | Wording |
|---|---|---|---|
| Meta.FeatureStructure | tested | 1 | Every feature file parses, every scenario is inside a `Rule:`, and scenario titles are unique within a file. |
| Meta.FeatureRuleIds | tested | 1 | Every rule ID has the form `<Area>.<RuleName>`, matches its file's area and is unique. |
| Meta.RuleStatusDerived | tested | 2 | `@partial` needs a scenario and a `Gaps:` line; `@deprecated` allows no scenario. |
| Meta.OverviewCurrent | tested | 3 | `.doc/rules-overview.md` equals the overview rendered from the feature files. |

## Move

| Rule | Status | Scenarios | Wording |
|---|---|---|---|
| Move.MoveSkill | tested | 1 | Moving puts the file into the target folder and updates the entry's path. |
| Move.IntoArchive | tested | 1 | Moving into the archive folder archives and disables the skill. |
| Move.OutOfArchive | tested | 1 | Moving out of the archive folder makes the skill Valid and leaves it disabled. |
| Move.CollisionSkips | tested | 1 | Moving onto an existing file does nothing and keeps both files. |

## Naming

| Rule | Status | Scenarios | Wording |
|---|---|---|---|
| Naming.ParseVersioned | tested | 3 | A file name `TYPE-MAJOR-MINOR-Basename.md` yields its type, version and basename; for a path, only the file name counts. |
| Naming.ParseVersionless | tested | 3 | A file name `TYPE--Basename.md` yields its type and basename with version 0.0 and is marked version-less. |
| Naming.RejectUnknownPattern | tested | 1 | A file name that matches neither pattern is rejected with "doesn't match expected pattern". |
| Naming.ValidateFilename | tested | 1 | Validation answers yes for versioned and version-less names, no for anything else. |
| Naming.MakeVersionless | tested | 1 | The version-less name drops the version; a version-less or unknown name is returned unchanged. |
| Naming.MakeVersioned | tested | 1 | A type, version and basename build the versioned file name. |
| Naming.ParentType | tested | 1 | A subtype's parent type is the part before the type separator; a plain type is its own parent. |
| Naming.KnownType | tested | 1 | A type is known when it or its parent type is a supported type. |

## Persistence

| Rule | Status | Scenarios | Wording |
|---|---|---|---|
| Persistence.JsonLoad | tested | 3 | Loading JSON returns its content; a missing file fails with "File not found", invalid JSON with "Invalid JSON". |
| Persistence.JsonSave | tested | 4 | Saving JSON creates the file and missing parent folders, replaces existing content and writes indented JSON. |

## Profession

| Rule | Status | Scenarios | Wording |
|---|---|---|---|
| Profession.ConfigFile | tested | 4 | A profession file lists skill names; it saves and loads back, and a missing or invalid file fails ("Invalid JSON"). |
| Profession.ReferencesExist | tested | 2 | Every skill a profession lists must exist in the registry ("Invalid ingredient references"). |
| Profession.BuildCopiesVersionless | tested | 3 | Building copies each selected skill into the output folder, creating it, under its version-less name. |
| Profession.BuildMissingSkillFails | tested | 1 | Building fails with "Missing skills" when the profession lists an unknown skill. |
| Profession.BuildSkipsUnchanged | tested | 1 | A second build skips files that have not changed. |
| Profession.NewerVersionWarning | tested | 4 | A profession that uses an older version of a skill gets a warning naming both versions; an up-to-date one gets none. |
| Profession.SyncStatus | tested | 2 | Each selected skill reports Not deployed before the first build and In sync after it. |

## RegistryFile

| Rule | Status | Scenarios | Wording |
|---|---|---|---|
| RegistryFile.SkillRoundTrip | tested | 3 | A skill entry keeps name, path, description, type, version and basename through save and load. |
| RegistryFile.VersionRequired | tested | 1 | A registry without a `version` field is rejected with "Missing 'version' field". |
| RegistryFile.KeyMatchesName | tested | 2 | Every registry entry's key must equal its skill name, otherwise loading fails with "name mismatch". |
| RegistryFile.StoredUnderIngredients | tested | 2 | The registry file stores skills under the legacy key `ingredients`. |
| RegistryFile.LoadSave | tested | 3 | A saved registry loads back with the same version and skills; loading a missing file fails with FileNotFoundError. |

## Rename

| Rule | Status | Scenarios | Wording |
|---|---|---|---|
| Rename.RenamesFileAndEntry | tested | 2 | Renaming changes the file name on disk and replaces the registry entry; other skills stay. |
| Rename.Rejects | tested | 2 | Renaming an unknown skill fails, and renaming onto an existing file fails with "already exists". |
| Rename.SameNameNoop | tested | 1 | Renaming to the current name leaves the file and the entry as they are. |
| Rename.SuggestFromH1 | tested | 1 | For a badly named file, the H1 is suggested as a PascalCase basename. |
| Rename.SuggestFromFrontmatter | tested | 1 | YAML frontmatter `type`, `version` and `name` become a suggestion. |
| Rename.SuggestFromFileName | tested | 1 | The cleaned file stem is always offered as a PascalCase suggestion. |
| Rename.SuggestedTypeDefaultsToGuide | tested | 2 | A suggestion whose type would be Uncategorized gets type GUIDE. |
| Rename.SkipSuggestionEqualToName | tested | 1 | An H1 suggestion that equals the current stem is not offered. |

## Settings

| Rule | Status | Scenarios | Wording |
|---|---|---|---|
| Settings.MergeToolDefault | tested | 1 | Without a settings file the merge tool is "manual", and reading settings writes no file. |
| Settings.MergeToolPersisted | tested | 1 | A saved merge-tool setting is written to the file and read back by a new instance. |
| Settings.KeepsOtherKeys | tested | 1 | A settings file without merge tool gives the default merge tool and keeps its other values. |
