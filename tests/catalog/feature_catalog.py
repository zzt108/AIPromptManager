"""Parse Gherkin feature files into rule entries and check their consistency.

Parsing, status derivation and the consistency checks are separate functions.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

from gherkin.errors import ParserError
from gherkin.parser import Parser

REPO_ROOT = Path(__file__).resolve().parents[2]
FEATURES_DIR = REPO_ROOT / "tests" / "features"
OVERVIEW_PATH = REPO_ROOT / ".doc" / "rules-overview.md"

RULE_ID_PATTERN = re.compile(r"^[A-Z][A-Za-z0-9]*\.[A-Z][A-Za-z0-9]*$")
GAPS_PREFIX = "Gaps:"


@dataclass(frozen=True)
class RuleEntry:
    """One `Rule:` block of a feature file."""

    id: str
    area: str
    wording: str
    gaps: str | None
    tags: tuple[str, ...]
    scenario_count: int
    file: str


@dataclass
class ParsedFeature:
    """The result of parsing one feature file."""

    file: str
    area: str
    rules: list[RuleEntry] = field(default_factory=list)
    scenarios_outside_rules: list[str] = field(default_factory=list)
    duplicate_titles: list[str] = field(default_factory=list)
    parse_error: str | None = None


def _split_description(description: str) -> tuple[str, str | None]:
    """Split a rule description into its wording and its `Gaps:` text."""
    wording: list[str] = []
    gaps: str | None = None
    for raw_line in description.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith(GAPS_PREFIX):
            gaps = line[len(GAPS_PREFIX) :].strip()
        else:
            wording.append(line)
    return " ".join(wording), gaps


def _tag_names(node: dict[str, Any]) -> tuple[str, ...]:
    return tuple(tag["name"].lstrip("@") for tag in node.get("tags", []))


def parse_feature_file(path: Path) -> ParsedFeature:
    """Parse one feature file; a syntax error is stored, not raised."""
    parsed = ParsedFeature(file=path.name, area=path.stem)
    try:
        document = Parser().parse(path.read_text(encoding="utf-8"))
    except ParserError as error:
        parsed.parse_error = str(error)
        return parsed
    feature = document.get("feature")
    if feature is None:
        parsed.parse_error = "no Feature found"
        return parsed

    seen_titles: set[str] = set()

    def note_title(title: str) -> None:
        if title in seen_titles:
            parsed.duplicate_titles.append(title)
        seen_titles.add(title)

    children = cast("list[dict[str, Any]]", feature["children"])  # untyped AST
    for child in children:
        if "scenario" in child:
            title = child["scenario"]["name"]
            parsed.scenarios_outside_rules.append(title)
            note_title(title)
        elif "rule" in child:
            rule = child["rule"]
            scenarios = [c["scenario"] for c in rule["children"] if "scenario" in c]
            for scenario in scenarios:
                note_title(scenario["name"])
            wording, gaps = _split_description(rule.get("description", ""))
            parsed.rules.append(
                RuleEntry(
                    id=rule["name"],
                    area=path.stem,
                    wording=wording,
                    gaps=gaps,
                    tags=_tag_names(rule),
                    scenario_count=len(scenarios),
                    file=path.name,
                )
            )
    return parsed


def load_features(paths: list[Path]) -> list[ParsedFeature]:
    """Parse the given files in the given order."""
    return [parse_feature_file(path) for path in paths]


def real_feature_paths() -> list[Path]:
    """All feature files under `tests/features`, sorted by name."""
    return sorted(FEATURES_DIR.glob("*.feature"))


def all_rules(features: list[ParsedFeature]) -> list[RuleEntry]:
    return [rule for feature in features for rule in feature.rules]


def rule_status(rule: RuleEntry) -> str:
    """Derive the status: deprecated, defect, partial, tested or untested."""
    if "deprecated" in rule.tags:
        return "deprecated"
    if "defect" in rule.tags:
        return "defect"
    if "partial" in rule.tags:
        return "partial"
    return "tested" if rule.scenario_count > 0 else "untested"


def structure_problems(features: list[ParsedFeature]) -> list[str]:
    """Every file parses, every scenario is in a Rule, scenario titles are unique."""
    problems: list[str] = []
    for feature in features:
        if feature.parse_error is not None:
            problems.append(f"{feature.file}: syntax error: {feature.parse_error}")
        for title in feature.scenarios_outside_rules:
            problems.append(f'{feature.file}: scenario "{title}" is outside a Rule')
        for title in feature.duplicate_titles:
            problems.append(f'{feature.file}: duplicate scenario title "{title}"')
    return problems


def rule_id_problems(features: list[ParsedFeature]) -> list[str]:
    """IDs have the form <Area>.<RuleName>, match their file's area, are unique."""
    problems: list[str] = []
    seen: dict[str, str] = {}
    for rule in all_rules(features):
        if not RULE_ID_PATTERN.match(rule.id):
            problems.append(
                f'{rule.file}: rule "{rule.id}" is not of the form <Area>.<RuleName>'
            )
        elif rule.id.split(".", 1)[0] != rule.area:
            problems.append(
                f'{rule.file}: rule "{rule.id}" has the wrong area (file area is '
                f'"{rule.area}")'
            )
        if rule.id in seen:
            problems.append(
                f'{rule.file}: duplicate rule ID "{rule.id}" (also in {seen[rule.id]})'
            )
        else:
            seen[rule.id] = rule.file
    return problems


def status_problems(features: list[ParsedFeature]) -> list[str]:
    """@partial needs a scenario and a Gaps: line; @deprecated allows no scenario."""
    problems: list[str] = []
    for rule in all_rules(features):
        if "partial" in rule.tags:
            if rule.scenario_count == 0:
                problems.append(
                    f'{rule.file}: @partial rule "{rule.id}" has no scenario'
                )
            if not rule.gaps:
                problems.append(
                    f'{rule.file}: @partial rule "{rule.id}" needs a Gaps: line'
                )
        if "deprecated" in rule.tags and rule.scenario_count > 0:
            problems.append(
                f'{rule.file}: @deprecated rule "{rule.id}" must have no scenario'
            )
    return problems
