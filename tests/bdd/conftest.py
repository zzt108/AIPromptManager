"""Shared fixtures and steps for the BDD scenarios."""

from __future__ import annotations

import builtins
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import pytest
from models.skill import Skill
from models.skill_status import SkillStatus
from pytest_bdd import given, parsers, then, when
from repositories.registry_repository import RegistryRepository
from services.registry_service import ARCHIVE_DIR, RegistryService


@dataclass
class Context:
    """State shared by the steps of one scenario.

    `When` steps call `attempt`, which stores the result or the exception.
    `Then` steps read `result`, which re-raises a stored error, so an unexpected
    error fails the scenario at the first `Then`.
    """

    root: Path
    _result: Any = None
    _error: Exception | None = None

    def attempt(self, operation: Callable[[], Any]) -> None:
        self._result = None
        self._error = None
        try:
            self._result = operation()
        except Exception as error:  # noqa: BLE001 - captured on purpose
            self._error = error

    @property
    def result(self) -> Any:
        if self._error is not None:
            raise self._error
        return self._result

    def raise_if_failed(self) -> None:
        """Re-raise the stored error, if any (for steps that read nothing else)."""
        if self._error is not None:
            raise self._error

    @property
    def error(self) -> Exception | None:
        return self._error


def yes_no(cell: str) -> bool:
    """Convert a `yes` / `no` Examples cell to a bool."""
    assert cell in ("yes", "no"), f"expected yes or no, got {cell!r}"
    return cell == "yes"


@pytest.fixture
def ctx(tmp_path: Path) -> Context:
    return Context(root=tmp_path)


@then(parsers.parse('the operation fails with {error_type} mentioning "{text}"'))
def _operation_fails(ctx: Context, error_type: str, text: str) -> None:
    expected = getattr(builtins, error_type)
    assert isinstance(ctx.error, expected), f"expected {error_type}, got {ctx.error!r}"
    assert text in str(ctx.error)


@pytest.fixture
def registry(ctx: Context) -> RegistryService:
    """A registry service over an empty registry, wired without NamingService."""
    registry_path = ctx.root / "registry.json"
    registry_path.write_text(
        json.dumps({"version": "1.0", "ingredients": {}}), encoding="utf-8"
    )
    return RegistryService(
        registry_repository=RegistryRepository(),
        registry_path=registry_path,
        repo_root=ctx.root,
    )


def write_library_file(ctx: Context, path: str, content: str) -> None:
    target = ctx.root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def build_standard_library(ctx: Context) -> None:
    """Create the standard demo library (and archive folder) under the context root."""
    (ctx.root / ARCHIVE_DIR).mkdir()
    write_library_file(
        ctx,
        "core/GUIDE-1-2-General.md",
        "# General Coding Conventions\n\nSome content here.",
    )
    write_library_file(
        ctx,
        "core/GUIDE-1-3-General.md",
        "# General Coding Conventions (Updated)\n\nNewer content.",
    )
    write_library_file(
        ctx,
        "platform/python/GUIDE-1-0-coding-convention-python.md",
        "# Python Coding Conventions\n\nPython-specific rules.",
    )
    write_library_file(
        ctx,
        "workflows/WORKFLOW-1-0-testing.md",
        "# Testing Workflow\n\nHow to run tests.",
    )


@given("the standard library")
def _standard_library(ctx: Context) -> None:
    build_standard_library(ctx)


@given(parsers.parse('the library file "{path}" containing:'))
def _library_file(ctx: Context, path: str, docstring: str) -> None:
    write_library_file(ctx, path, docstring)


@given("there is no registry file")
def _no_registry_file(ctx: Context, registry: RegistryService) -> None:
    (ctx.root / "registry.json").unlink()


@given(parsers.parse('a registered skill "{path}"'))
def _registered_skill(registry: RegistryService, path: str) -> None:
    registry.add_skill(Path(path))


@given(parsers.parse('the library file "{path}" is deleted'))
def _delete_library_file(ctx: Context, path: str) -> None:
    (ctx.root / path).unlink()


@when(parsers.parse('the skill file "{path}" is added'))
def _add_skill(ctx: Context, registry: RegistryService, path: str) -> None:
    ctx.attempt(lambda: registry.add_skill(Path(path)))


@then(parsers.parse('the skill is named "{name}"'))
def _skill_is_named(ctx: Context, name: str) -> None:
    assert ctx.result.name == name


@then(
    parsers.parse(
        'the skill has type "{type_str}", version {major:d}.{minor:d} '
        'and basename "{basename}"'
    )
)
def _skill_has_metadata(
    ctx: Context, type_str: str, major: int, minor: int, basename: str
) -> None:
    skill = ctx.result
    assert (skill.type, skill.major, skill.minor, skill.basename) == (
        type_str,
        major,
        minor,
        basename,
    )


@then(parsers.parse('the skill has the description "{text}"'))
def _skill_has_description(ctx: Context, text: str) -> None:
    assert ctx.result.description == text


@then(parsers.parse('the skill "{name}" is registered'))
def _skill_registered(registry: RegistryService, name: str) -> None:
    assert registry.get_skill(name) is not None


@then(parsers.parse('the skill "{name}" is not registered'))
def _skill_not_registered(registry: RegistryService, name: str) -> None:
    assert registry.get_skill(name) is None


@then(parsers.parse("the registry lists {count:d} skills"))
def _registry_lists(registry: RegistryService, count: int) -> None:
    assert len(registry.list_all()) == count


@then(parsers.parse('the registered skill "{name}" has the description "{text}"'))
def _registered_description(registry: RegistryService, name: str, text: str) -> None:
    skill = registry.get_skill(name)
    assert skill is not None
    assert skill.description == text


@then(parsers.parse('the skill "{name}" has the basename "{basename}"'))
def _registered_basename(registry: RegistryService, name: str, basename: str) -> None:
    skill = registry.get_skill(name)
    assert skill is not None
    assert skill.basename == basename


@then(parsers.parse('the skill "{name}" has the status {status}'))
def _skill_status(registry: RegistryService, name: str, status: str) -> None:
    skill = registry.get_skill(name)
    assert skill is not None
    assert skill.status == SkillStatus[status]


@then(parsers.parse('the library file "{path}" exists'))
def _library_file_exists(ctx: Context, path: str) -> None:
    assert (ctx.root / path).exists()


@then(parsers.parse('the library file "{path}" does not exist'))
def _library_file_missing(ctx: Context, path: str) -> None:
    assert not (ctx.root / path).exists()


@then(parsers.parse('the skill "{name}" points to "{path}"'))
def _points_to(registry: RegistryService, name: str, path: str) -> None:
    skill = registry.get_skill(name)
    assert skill is not None
    assert skill.path == Path(path)


@then(parsers.parse('the skill "{name}" is disabled'))
def _skill_disabled(registry: RegistryService, name: str) -> None:
    skill = registry.get_skill(name)
    assert skill is not None
    assert not skill.is_enabled


@then(parsers.parse("the operation changes {count:d} skills"))
def _operation_changes(ctx: Context, count: int) -> None:
    assert ctx.result == count


@then(parsers.parse('the library file "{path}" contains "{text}"'))
def _library_file_contains(ctx: Context, path: str, text: str) -> None:
    assert (ctx.root / path).read_text(encoding="utf-8") == text


@given(
    parsers.parse('a seeded skill "{name}" at "{path}" with status {status}, {enabled}')
)
def _seeded_skill(
    ctx: Context,
    registry: RegistryService,
    name: str,
    path: str,
    status: str,
    enabled: str,
) -> None:
    """Put a skill straight into registry.json, bypassing add_skill's naming rules."""
    skill = Skill(
        name=name,
        path=Path(path),
        description=name,
        type="test",
        major=1,
        minor=0,
        basename=name,
        is_enabled=enabled == "enabled",
        status=SkillStatus[status],
        status_detail=None,
        modified_at=100.0,
    )
    registry_path = ctx.root / "registry.json"
    data = json.loads(registry_path.read_text(encoding="utf-8"))
    data["ingredients"][name] = skill.to_dict()
    registry_path.write_text(json.dumps(data), encoding="utf-8")
