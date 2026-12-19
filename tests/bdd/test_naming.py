"""Steps for Naming.feature."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from bdd.conftest import Context, yes_no
from models.conventions_schema import ConventionsSchema, FileNaming
from pytest_bdd import given, parsers, scenarios, then, when
from services.naming_service import NamingService

scenarios("Naming.feature")


@given("the default naming conventions", target_fixture="naming")
def _default_conventions() -> NamingService:
    return NamingService(ConventionsSchema.get_default())


@given(
    parsers.parse('naming conventions with the type separator "{separator}"'),
    target_fixture="naming",
)
def _conventions_with_separator(separator: str) -> NamingService:
    schema = ConventionsSchema(file_naming=FileNaming(type_separator=separator))
    return NamingService(schema)


@when(parsers.parse('the file name "{name}" is parsed'))
def _parse(ctx: Context, naming: NamingService, name: str) -> None:
    ctx.attempt(lambda: naming.parse_filename(name))


@when(parsers.parse('the metadata of the path "{path}" is extracted'))
def _extract(ctx: Context, naming: NamingService, path: str) -> None:
    def extract() -> dict[str, Any]:
        type_str, major, minor, basename = naming.extract_metadata(Path(path))
        return {
            "type": type_str,
            "major": major,
            "minor": minor,
            "basename": basename,
        }

    ctx.attempt(extract)


@when(parsers.parse('the file name "{name}" is validated'))
def _validate(ctx: Context, naming: NamingService, name: str) -> None:
    ctx.attempt(lambda: naming.validate_filename(name))


@when(parsers.parse('the file name "{name}" is made version-less'))
def _make_versionless(ctx: Context, naming: NamingService, name: str) -> None:
    ctx.attempt(lambda: naming.make_versionless(name))


@when(
    parsers.parse(
        'a versioned file name is made for type "{type_str}", '
        'version {major:d}.{minor:d} and basename "{basename}"'
    )
)
def _make_versioned(
    ctx: Context,
    naming: NamingService,
    type_str: str,
    major: int,
    minor: int,
    basename: str,
) -> None:
    ctx.attempt(
        lambda: naming.make_versioned(
            basename=basename, major=major, minor=minor, type_str=type_str
        )
    )


@when(parsers.parse('the parent type of "{type_str}" is asked'))
def _parent_type(ctx: Context, naming: NamingService, type_str: str) -> None:
    ctx.attempt(lambda: naming.get_parent_type(type_str))


@when(parsers.parse('the type "{type_str}" is checked'))
def _known_type(ctx: Context, naming: NamingService, type_str: str) -> None:
    ctx.attempt(lambda: naming.is_known_type(type_str))


@then(parsers.parse('the parsed type is "{expected}"'))
def _parsed_type(ctx: Context, expected: str) -> None:
    assert ctx.result["type"] == expected


@then(parsers.parse("the parsed version is {major:d}.{minor:d}"))
def _parsed_version(ctx: Context, major: int, minor: int) -> None:
    assert (ctx.result["major"], ctx.result["minor"]) == (major, minor)


@then(parsers.parse('the parsed basename is "{expected}"'))
def _parsed_basename(ctx: Context, expected: str) -> None:
    assert ctx.result["basename"] == expected


@then("the name is version-less")
def _is_versionless(ctx: Context) -> None:
    assert ctx.result["is_versionless"] is True


@then("the name is not version-less")
def _is_not_versionless(ctx: Context) -> None:
    assert ctx.result["is_versionless"] is False


@then(parsers.parse('the result is "{expected}"'))
def _result_is(ctx: Context, expected: str) -> None:
    assert ctx.result == expected


@then(parsers.parse("the answer is {answer}"))
def _answer_is(ctx: Context, answer: str) -> None:
    assert ctx.result is yes_no(answer)
