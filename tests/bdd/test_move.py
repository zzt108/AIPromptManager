"""Steps for Move.feature."""

from __future__ import annotations

from bdd.conftest import Context
from pytest_bdd import parsers, scenarios, when
from services.registry_service import RegistryService

scenarios("Move.feature")


@when(parsers.parse('the skills "{names}" are moved to the folder "{folder}"'))
def _move(ctx: Context, registry: RegistryService, names: str, folder: str) -> None:
    ctx.attempt(lambda: registry.move_skills(names.split(", "), folder))
