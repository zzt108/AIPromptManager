"""Steps for Catalog.feature."""

from __future__ import annotations

from pathlib import Path

from bdd.conftest import Context, write_library_file
from models.service_results import RefreshResult
from pytest_bdd import given, parsers, scenarios, then, when
from services.registry_service import RegistryService

scenarios("Catalog.feature")


@given(parsers.parse('the library file "{path}" holding invalid UTF-8 bytes'))
def _invalid_utf8_file(ctx: Context, path: str) -> None:
    write_library_file(ctx, path, "")
    (ctx.root / path).write_bytes(b"\xff\xfe\xfa invalid utf-8")


@when(
    parsers.parse(
        'the skill file "{path}" is added with the description "{description}"'
    )
)
def _add_with_description(
    ctx: Context, registry: RegistryService, path: str, description: str
) -> None:
    ctx.attempt(lambda: registry.add_skill(Path(path), description=description))


@when(parsers.parse('the skill "{name}" is removed'))
def _remove(ctx: Context, registry: RegistryService, name: str) -> None:
    ctx.attempt(lambda: registry.remove_skill(name))


@when(parsers.parse('the skill "{name}" is looked up'))
def _look_up(ctx: Context, registry: RegistryService, name: str) -> None:
    ctx.attempt(lambda: registry.get_skill(name))


@when("all skills are listed")
def _list_all(ctx: Context, registry: RegistryService) -> None:
    ctx.attempt(registry.list_all)


@when(parsers.parse('the path of the skill "{name}" is changed to "{path}"'))
def _update_path(ctx: Context, registry: RegistryService, name: str, path: str) -> None:
    ctx.attempt(lambda: registry.update_skill_path(name, Path(path)))


@when(parsers.parse('the folders "{folders}" are refreshed'))
def _refresh(ctx: Context, registry: RegistryService, folders: str) -> None:
    ctx.attempt(lambda: registry.refresh_registry(folders.split(", ")))


@when(parsers.parse('all versions of the basename "{basename}" are listed'))
def _list_versions(ctx: Context, registry: RegistryService, basename: str) -> None:
    ctx.attempt(lambda: registry.find_skills_by_basename(basename))


@when(parsers.parse('the latest version of the basename "{basename}" is asked'))
def _latest_version(ctx: Context, registry: RegistryService, basename: str) -> None:
    ctx.attempt(lambda: registry.get_latest_version(basename))


@then(parsers.parse('the lookup returns the skill "{name}"'))
def _lookup_returns_skill(ctx: Context, name: str) -> None:
    assert ctx.result is not None
    assert ctx.result.name == name


@then(parsers.parse("the lookup returns version {major:d}.{minor:d}"))
def _lookup_returns_version(ctx: Context, major: int, minor: int) -> None:
    assert ctx.result is not None
    assert (ctx.result.major, ctx.result.minor) == (major, minor)


@then("the lookup returns nothing")
def _lookup_returns_nothing(ctx: Context) -> None:
    assert ctx.result is None


@then("the list is empty")
def _list_is_empty(ctx: Context) -> None:
    assert ctx.result == []


@then(parsers.parse('the listed names are "{names}"'))
def _listed_names(ctx: Context, names: str) -> None:
    assert [skill.name for skill in ctx.result] == names.split(", ")


@then(parsers.parse('the listed versions are "{versions}"'))
def _listed_versions(ctx: Context, versions: str) -> None:
    listed = [f"{skill.major}.{skill.minor}" for skill in ctx.result]
    assert listed == versions.split(", ")


@then(
    parsers.parse(
        "the refresh reports {added:d} added, {updated:d} updated "
        "and {removed:d} removed"
    )
)
def _refresh_counts(ctx: Context, added: int, updated: int, removed: int) -> None:
    result: RefreshResult = ctx.result
    assert (result.added, result.updated, result.removed) == (added, updated, removed)


@then(parsers.parse("the refresh reports {removed:d} removed"))
def _refresh_removed(ctx: Context, removed: int) -> None:
    assert ctx.result.removed == removed


@then("the refresh reports no errors")
def _refresh_no_errors(ctx: Context) -> None:
    assert ctx.result.errors == []


@then(parsers.parse('the refresh reports one error mentioning "{text}"'))
def _refresh_one_error(ctx: Context, text: str) -> None:
    assert len(ctx.result.errors) == 1
    assert text in ctx.result.errors[0]


@then(parsers.parse('the skill "{name}" has a status detail mentioning "{text}"'))
def _status_detail_mentions(registry: RegistryService, name: str, text: str) -> None:
    skill = registry.get_skill(name)
    assert skill is not None
    assert skill.status_detail is not None
    assert text in skill.status_detail


@then(parsers.parse('the skill "{name}" has no status detail'))
def _no_status_detail(registry: RegistryService, name: str) -> None:
    skill = registry.get_skill(name)
    assert skill is not None
    assert skill.status_detail is None
