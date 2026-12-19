"""Steps for RegistryFile.feature."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from bdd.conftest import Context
from models.registry_schema import RegistrySchema
from models.skill import Skill
from pytest_bdd import given, parsers, scenarios, then, when
from repositories.registry_repository import RegistryRepository

scenarios("RegistryFile.feature")


def _entry(
    name: str, path: str, version: tuple[int, int], basename: str
) -> dict[str, Any]:
    return {
        "name": name,
        "path": path,
        "description": f"{name} description",
        "type": "GUIDE",
        "major": version[0],
        "minor": version[1],
        "basename": basename,
    }


SAMPLE_REGISTRY = {
    "version": "1.0",
    "ingredients": {
        "python-conventions": _entry(
            "python-conventions",
            "platform/python/GUIDE-1-0-coding-convention-python.md",
            (1, 0),
            "coding-convention-python",
        ),
        "plantuml-core": _entry(
            "plantuml-core",
            "visualization/GUIDE-1-4-visualization-plantuml-core.md",
            (1, 4),
            "visualization-plantuml-core",
        ),
    },
}


@pytest.fixture
def repo() -> RegistryRepository:
    return RegistryRepository()


@pytest.fixture
def original() -> list[RegistrySchema]:
    """The registry as first loaded, for round-trip comparisons."""
    return []


def _same_skill(left: Skill, right: Skill) -> bool:
    fields = ("name", "path", "description", "type", "major", "minor", "basename")
    return all(getattr(left, f) == getattr(right, f) for f in fields)


@given(
    parsers.parse(
        'the skill "{name}" at "{path}" described "{description}" with type "{type_str}", '
        'version {major:d}.{minor:d} and basename "{basename}"'
    ),
    target_fixture="skill",
)
def _skill(
    name: str,
    path: str,
    description: str,
    type_str: str,
    major: int,
    minor: int,
    basename: str,
) -> Skill:
    return Skill(
        name=name,
        path=Path(path),
        description=description,
        type=type_str,
        major=major,
        minor=minor,
        basename=basename,
    )


@given(parsers.parse("the skill dictionary {data}"), target_fixture="skill_data")
def _skill_dictionary(data: str) -> dict[str, Any]:
    parsed: dict[str, Any] = json.loads(data)
    return parsed


@given(
    parsers.parse('a registry of version "{version}" holding the skill'),
    target_fixture="registry",
)
def _registry_with_skill(version: str, skill: Skill) -> RegistrySchema:
    return RegistrySchema(version=version, skills={skill.name: skill})


@given(
    parsers.parse(
        'a registry file "{name}" with the entry key "{key}" for the skill named "{skill_name}"'
    )
)
def _registry_file_with_key(ctx: Context, name: str, key: str, skill_name: str) -> None:
    entry = _entry(skill_name, "test.md", (1, 0), "test")
    data = {"version": "1.0", "ingredients": {key: entry}}
    (ctx.root / name).write_text(json.dumps(data), encoding="utf-8")


@given(parsers.parse('the sample registry file "{name}"'))
def _sample_registry_file(ctx: Context, name: str) -> None:
    (ctx.root / name).write_text(json.dumps(SAMPLE_REGISTRY), encoding="utf-8")


@when("the skill is read from the dictionary")
def _read_skill(ctx: Context, skill_data: dict[str, Any]) -> None:
    ctx.attempt(lambda: Skill.from_dict(skill_data))


@when("the skill is written to a dictionary")
def _write_skill(ctx: Context, skill: Skill) -> None:
    ctx.attempt(skill.to_dict)


@when("the skill is written to a dictionary and read back")
def _skill_round_trip(ctx: Context, skill: Skill) -> None:
    ctx.attempt(lambda: Skill.from_dict(skill.to_dict()))


@when(parsers.parse("the registry is read from the data {data}"))
def _read_registry(ctx: Context, data: str) -> None:
    ctx.attempt(lambda: RegistrySchema.from_dict(json.loads(data)))


@when("the registry is written to a dictionary")
def _write_registry(ctx: Context, registry: RegistrySchema) -> None:
    ctx.attempt(registry.to_dict)


@when(parsers.parse('the registry file "{name}" is loaded'))
def _load_registry(ctx: Context, repo: RegistryRepository, name: str) -> None:
    ctx.attempt(lambda: repo.load_registry(ctx.root / name))


@when(parsers.parse('the registry is saved to "{name}"'))
def _save_registry(
    ctx: Context, repo: RegistryRepository, registry: RegistrySchema, name: str
) -> None:
    ctx.attempt(lambda: repo.save_registry(ctx.root / name, registry))


@when(
    parsers.parse('the registry file "{source}" is saved to "{target}" and loaded back')
)
def _registry_round_trip(
    ctx: Context,
    repo: RegistryRepository,
    original: list[RegistrySchema],
    source: str,
    target: str,
) -> None:
    def round_trip() -> RegistrySchema:
        first = repo.load_registry(ctx.root / source)
        original.append(first)
        repo.save_registry(ctx.root / target, first)
        return repo.load_registry(ctx.root / target)

    ctx.attempt(round_trip)


@then(parsers.parse('the skill\'s "{field}" is {expected}'))
def _skill_field(ctx: Context, field: str, expected: str) -> None:
    value = getattr(ctx.result, field)
    wanted = json.loads(expected)
    assert value == (Path(wanted) if field == "path" else wanted)


@then(parsers.parse('the dictionary entry "{key}" is {expected}'))
def _dictionary_entry(ctx: Context, key: str, expected: str) -> None:
    assert ctx.result[key] == json.loads(expected)


@then("the restored skill equals the original")
def _restored_equals(ctx: Context, skill: Skill) -> None:
    assert _same_skill(ctx.result, skill)


@then(parsers.parse('the registry has version "{version}" and {count:d} skills'))
def _registry_summary(ctx: Context, version: str, count: int) -> None:
    assert ctx.result.version == version
    assert len(ctx.result.skills) == count


@then(parsers.parse('the registry has the skill "{name}"'))
def _registry_has_skill(ctx: Context, name: str) -> None:
    assert name in ctx.result.skills


@then(parsers.parse('the dictionary holds the skill "{name}" under "{key}"'))
def _dictionary_holds(ctx: Context, name: str, key: str) -> None:
    assert name in ctx.result[key]


@then(
    parsers.parse(
        'the registry file "{name}" loads with version "{version}" and the skill "{skill}"'
    )
)
def _file_loads(
    ctx: Context, repo: RegistryRepository, name: str, version: str, skill: str
) -> None:
    assert ctx.error is None
    loaded = repo.load_registry(ctx.root / name)
    assert loaded.version == version
    assert skill in loaded.skills


@then("the copy has the same version and skills as the original")
def _copy_matches(ctx: Context, original: list[RegistrySchema]) -> None:
    first, copy = original[0], ctx.result
    assert copy.version == first.version
    assert copy.skills.keys() == first.skills.keys()
    for name, skill in first.skills.items():
        assert _same_skill(copy.skills[name], skill)
