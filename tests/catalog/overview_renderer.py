"""Render `.doc/rules-overview.md` from the parsed feature files."""

from __future__ import annotations

import os
from pathlib import Path

from catalog.feature_catalog import ParsedFeature, RuleEntry, rule_status

UPDATE_VARIABLE = "UPDATE_RULES_OVERVIEW"

HEADER = (
    "# Rules overview\n"
    "\n"
    "Generated from `tests/features/*.feature`. Do not edit by hand: run "
    f"`$env:{UPDATE_VARIABLE}=1; pytest tests/bdd/test_meta.py` (PowerShell) to rewrite it.\n"
)


def _cell(text: str) -> str:
    return text.replace("|", "\\|")


def _row(rule: RuleEntry) -> str:
    wording = rule.wording
    if rule.gaps:
        wording = f"{wording} Gaps: {rule.gaps}"
    return f"| {rule.id} | {rule_status(rule)} | {rule.scenario_count} | {_cell(wording)} |"


def render_overview(features: list[ParsedFeature]) -> str:
    """Render the overview: one table per feature file, files sorted by name."""
    lines = [HEADER]
    for feature in sorted(features, key=lambda f: f.area):
        lines.append(f"## {feature.area}\n")
        lines.append("| Rule | Status | Scenarios | Wording |")
        lines.append("|---|---|---|---|")
        lines.extend(_row(rule) for rule in feature.rules)
        lines.append("")
    return "\n".join(lines)


def read_overview(path: Path) -> str:
    """Read the overview with line endings normalised to LF."""
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def write_overview(path: Path, text: str) -> None:
    """Write the overview as UTF-8 with LF line endings."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def update_requested() -> bool:
    return os.environ.get(UPDATE_VARIABLE) == "1"
