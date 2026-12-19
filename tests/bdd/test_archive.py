"""Steps for Archive.feature."""

from __future__ import annotations

from bdd.conftest import Context
from pytest_bdd import given, parsers, scenarios, when
from services.registry_service import RegistryService

scenarios("Archive.feature")


@given(parsers.parse('the skill "{name}" is archived'))
def _archived_beforehand(registry: RegistryService, name: str) -> None:
    registry.archive_skills([name])


@when(parsers.parse('the skills "{names}" are archived'))
def _archive(ctx: Context, registry: RegistryService, names: str) -> None:
    ctx.attempt(lambda: registry.archive_skills(names.split(", ")))


@when(parsers.parse('the skills "{names}" are restored'))
def _restore(ctx: Context, registry: RegistryService, names: str) -> None:
    ctx.attempt(lambda: registry.restore_skills(names.split(", ")))
