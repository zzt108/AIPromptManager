# Rules overview

Generated from `tests/features/*.feature`. Do not edit by hand: run `UPDATE_RULES_OVERVIEW=1 pytest tests/bdd/test_meta.py` to rewrite it.

## Meta

| Rule | Status | Scenarios | Wording |
|---|---|---|---|
| Meta.FeatureStructure | tested | 1 | Every feature file parses, every scenario is inside a `Rule:`, and scenario titles are unique within a file. |
| Meta.FeatureRuleIds | tested | 1 | Every rule ID has the form `<Area>.<RuleName>`, matches its file's area and is unique. |
| Meta.RuleStatusDerived | tested | 2 | `@partial` needs a scenario and a `Gaps:` line; `@deprecated` allows no scenario. |
| Meta.OverviewCurrent | tested | 3 | `.doc/rules-overview.md` equals the overview rendered from the feature files. |
