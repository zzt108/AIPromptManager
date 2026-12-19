"""Steps for Rename.feature."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from bdd.conftest import Context, write_library_file
from models.skill import Skill
from models.skill_status import SkillStatus
from pytest_bdd import given, parsers, scenarios, then, when
from services.registry_service import RegistryService

scenarios("Rename.feature")


def _suggestion(ctx: Context, source: str) -> dict[str, Any] | None:
    return next((s for s in ctx.result if s["source"] == source), None)


@given(
    parsers.parse(
        'the unregistered skill file "{path}" of type "{type_str}" containing:'
    ),
    target_fixture="skill",
)
def _unregistered_skill(
    ctx: Context, path: str, type_str: str, docstring: str
) -> Skill:
    write_library_file(ctx, path, docstring)
    stem = Path(path).stem
    return Skill(
        name=stem,
        path=Path(path),
        description="Test",
        type=type_str,
        major=0,
        minor=0,
        basename=stem,
        status=SkillStatus.UNRECOGNIZED,
    )


@when(
    parsers.parse(
        'the skill "{name}" is renamed to type "{type_str}", '
        'version {major:d}.{minor:d} and basename "{basename}"'
    )
)
def _rename(
    ctx: Context,
    registry: RegistryService,
    name: str,
    type_str: str,
    major: int,
    minor: int,
    basename: str,
) -> None:
    ctx.attempt(
        lambda: registry.rename_skill(
            current_name=name,
            new_basename=basename,
            new_type=type_str,
            new_major=major,
            new_minor=minor,
        )
    )


@when("rename suggestions are asked for the skill file")
def _ask_suggestions(ctx: Context, registry: RegistryService, skill: Skill) -> None:
    ctx.attempt(lambda: registry.generate_rename_suggestions(skill))


@then(parsers.parse('the suggestion from "{source}" has the basename "{basename}"'))
def _suggestion_basename(ctx: Context, source: str, basename: str) -> None:
    suggestion = _suggestion(ctx, source)
    assert suggestion is not None
    assert suggestion["basename"] == basename


@then(parsers.parse('the suggestion from "{source}" has the type "{type_str}"'))
def _suggestion_type(ctx: Context, source: str, type_str: str) -> None:
    suggestion = _suggestion(ctx, source)
    assert suggestion is not None
    assert suggestion["type"] == type_str


@then(
    parsers.parse('the suggestion from "{source}" has the version {major:d}.{minor:d}')
)
def _suggestion_version(ctx: Context, source: str, major: int, minor: int) -> None:
    suggestion = _suggestion(ctx, source)
    assert suggestion is not None
    assert (suggestion["major"], suggestion["minor"]) == (major, minor)


@then(parsers.parse('there is no suggestion from "{source}"'))
def _no_suggestion(ctx: Context, source: str) -> None:
    assert _suggestion(ctx, source) is None


@then(parsers.parse('the suggestion from "{source}" is offered'))
def _suggestion_offered(ctx: Context, source: str) -> None:
    assert _suggestion(ctx, source) is not None
