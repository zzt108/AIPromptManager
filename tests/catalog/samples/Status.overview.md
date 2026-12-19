# Rules overview

Generated from `tests/features/*.feature`. Do not edit by hand: run `$env:UPDATE_RULES_OVERVIEW=1; pytest tests/bdd/test_meta.py` (PowerShell) to rewrite it.

## Status

| Rule | Status | Scenarios | Wording |
|---|---|---|---|
| Status.Tested | tested | 1 | Has a scenario. |
| Status.Untested | untested | 0 | Has no scenario. |
| Status.Partial | partial | 1 | Has a scenario but not everything. Gaps: the error path |
| Status.Defect | defect | 1 | Fails on purpose \| with a pipe. |
| Status.Deprecated | deprecated | 0 | Kept for history. |
