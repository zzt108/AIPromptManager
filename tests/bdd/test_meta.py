"""Steps for Meta.feature: the rule catalog checks itself."""

from __future__ import annotations

from pathlib import Path

import pytest
from bdd.conftest import Context
from catalog.feature_catalog import (
    OVERVIEW_PATH,
    ParsedFeature,
    load_features,
    real_feature_paths,
    rule_id_problems,
    rule_status,
    all_rules,
    status_problems,
    structure_problems,
)
from catalog.overview_renderer import (
    read_overview,
    render_overview,
    update_requested,
    write_overview,
)
from pytest_bdd import given, parsers, scenarios, then, when

SAMPLES_DIR = Path(__file__).resolve().parents[1] / "catalog" / "samples"

scenarios("Meta.feature")


@pytest.fixture
def features() -> list[ParsedFeature]:
    return []


@given(parsers.parse('the feature files "{files}"'))
def _feature_files(features: list[ParsedFeature], files: str) -> None:
    if files == "real":
        paths = real_feature_paths()
    else:
        paths = [SAMPLES_DIR / name.strip() for name in files.split(",")]
    features.extend(load_features(paths))


@when("the structure is checked")
def _check_structure(ctx: Context, features: list[ParsedFeature]) -> None:
    ctx.attempt(lambda: structure_problems(features))


@when("the rule IDs are checked")
def _check_rule_ids(ctx: Context, features: list[ParsedFeature]) -> None:
    ctx.attempt(lambda: rule_id_problems(features))


@when("the status annotations are checked")
def _check_status(ctx: Context, features: list[ParsedFeature]) -> None:
    ctx.attempt(lambda: status_problems(features))


@then("there are no problems")
def _no_problems(ctx: Context) -> None:
    assert ctx.result == []


@then(parsers.parse('there is a problem mentioning "{text}"'))
def _problem_mentioning(ctx: Context, text: str) -> None:
    assert any(text in problem for problem in ctx.result), ctx.result


@then(parsers.parse('the status of rule "{rule_id}" is "{status}"'))
def _rule_status(features: list[ParsedFeature], rule_id: str, status: str) -> None:
    (rule,) = [r for r in all_rules(features) if r.id == rule_id]
    assert rule_status(rule) == status


@then("the committed overview equals the rendered overview")
def _committed_overview(features: list[ParsedFeature]) -> None:
    rendered = render_overview(features)
    if update_requested():
        write_overview(OVERVIEW_PATH, rendered)
    assert read_overview(OVERVIEW_PATH) == rendered


@then(parsers.parse('the rendered overview equals the sample "{name}"'))
def _rendered_equals_sample(features: list[ParsedFeature], name: str) -> None:
    assert render_overview(features) == read_overview(SAMPLES_DIR / name)


@when("the overview is written to a temporary file")
def _write_temporary(ctx: Context, features: list[ParsedFeature]) -> None:
    write_overview(ctx.root / "overview.md", render_overview(features))


@then(parsers.parse('the temporary file equals the sample "{name}"'))
def _temporary_equals_sample(ctx: Context, name: str) -> None:
    written = (ctx.root / "overview.md").read_bytes()
    assert b"\r\n" not in written
    assert written.decode("utf-8") == read_overview(SAMPLES_DIR / name)
