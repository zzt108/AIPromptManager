"""Steps for Profession.feature."""

from __future__ import annotations

import json
from pathlib import Path

from bdd.conftest import Context, build_standard_library
from models.agent_config import AgentConfig
from pytest_bdd import given, parsers, scenarios, then, when
from repositories.registry_repository import RegistryRepository
from services.agent_builder import AgentBuilder
from services.registry_service import RegistryService

scenarios("Profession.feature")


def _write_profession(ctx: Context, path: str, names: str) -> None:
    (ctx.root / path).write_text(
        json.dumps({"ingredients": names.split(", ")}), encoding="utf-8"
    )


@given(parsers.parse('a profession file "{path}" listing "{names}"'))
def _profession_file(ctx: Context, path: str, names: str) -> None:
    _write_profession(ctx, path, names)


@given(parsers.parse('a library with two registered skills and a profession "{path}"'))
def _two_skill_library(ctx: Context, registry: RegistryService, path: str) -> None:
    build_standard_library(ctx)
    registry.add_skill(Path("core/GUIDE-1-2-General.md"))
    registry.add_skill(Path("platform/python/GUIDE-1-0-coding-convention-python.md"))
    _write_profession(
        ctx, path, "GUIDE-1-2-General, GUIDE-1-0-coding-convention-python"
    )


@given(parsers.parse('an empty folder "{path}"'))
def _empty_folder(ctx: Context, path: str) -> None:
    (ctx.root / path).mkdir(parents=True)


def _builder(ctx: Context, registry: RegistryService) -> AgentBuilder:
    return AgentBuilder(registry_service=registry, repo_root=ctx.root)


@given(parsers.parse('the profession "{path}" was built into "{output}"'))
def _built_beforehand(
    ctx: Context, registry: RegistryService, path: str, output: str
) -> None:
    _builder(ctx, registry).build_agent(ctx.root / path, ctx.root / output)


@when(parsers.parse('the profession file "{path}" is loaded'))
def _load_profession(ctx: Context, path: str) -> None:
    ctx.attempt(lambda: AgentConfig.from_file(ctx.root / path))


@when(parsers.parse('the profession listing "{names}" is saved to "{path}"'))
def _save_profession(ctx: Context, names: str, path: str) -> None:
    ctx.attempt(lambda: AgentConfig(names.split(", ")).to_file(ctx.root / path))


@when(parsers.parse('the profession file "{path}" is validated against the registry'))
def _validate(ctx: Context, registry: RegistryService, path: str) -> None:
    schema = RegistryRepository().load_registry(ctx.root / "registry.json")
    ctx.attempt(lambda: AgentConfig.from_file(ctx.root / path).validate(schema))


@when(parsers.parse('the profession "{path}" is built into "{output}"'))
def _build(ctx: Context, registry: RegistryService, path: str, output: str) -> None:
    ctx.attempt(
        lambda: _builder(ctx, registry).build_agent(ctx.root / path, ctx.root / output)
    )


@when(parsers.parse('the profession "{path}" is checked for newer versions'))
def _check_newer(ctx: Context, registry: RegistryService, path: str) -> None:
    config = AgentConfig.from_file(ctx.root / path)
    ctx.attempt(lambda: _builder(ctx, registry).check_newer_versions(config))


@when(parsers.parse('the sync status of "{path}" in "{output}" is read'))
def _sync_status(
    ctx: Context, registry: RegistryService, path: str, output: str
) -> None:
    ctx.attempt(
        lambda: _builder(ctx, registry).get_sync_status(
            ctx.root / path, ctx.root / output
        )
    )


@then(parsers.parse('the profession lists "{names}"'))
def _profession_lists(ctx: Context, names: str) -> None:
    assert ctx.result.ingredients == names.split(", ")


@then(parsers.parse('the profession file "{path}" loads back listing "{names}"'))
def _loads_back(ctx: Context, path: str, names: str) -> None:
    ctx.result  # re-raise a failed save
    assert AgentConfig.from_file(ctx.root / path).ingredients == names.split(", ")


@then("the operation succeeds")
def _succeeds(ctx: Context) -> None:
    ctx.result  # re-raises a stored error
    assert ctx.error is None


@then(parsers.parse("the build copied {copied:d} and skipped {skipped:d}"))
def _build_counts(ctx: Context, copied: int, skipped: int) -> None:
    assert (ctx.result.copied, ctx.result.skipped) == (copied, skipped)


@then(parsers.parse('the build has {count:d} warning mentioning "{text}"'))
def _build_warning(ctx: Context, count: int, text: str) -> None:
    assert len(ctx.result.warnings) == count
    assert any(text in warning for warning in ctx.result.warnings)


@then(parsers.parse("there is {count:d} update"))
def _update_count(ctx: Context, count: int) -> None:
    assert len(ctx.result) == count


@then("there are no updates")
def _no_updates(ctx: Context) -> None:
    assert ctx.result == []


@then(parsers.parse('the update is for "{name}" from version "{old}" to "{new}"'))
def _update_versions(ctx: Context, name: str, old: str, new: str) -> None:
    update = ctx.result[0]
    assert update.ingredient_name == name
    assert (update.current_version, update.latest_version) == (old, new)


@then(parsers.parse('the update text mentions "{text}"'))
def _update_text(ctx: Context, text: str) -> None:
    assert text in str(ctx.result[0])


@then(parsers.parse('the sync status of "{name}" is "{state}"'))
def _status_of(ctx: Context, name: str, state: str) -> None:
    assert ctx.result[name] == state
