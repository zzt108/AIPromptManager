"""Steps for Conventions.feature."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable

import pytest
from bdd.conftest import Context
from models.conventions_schema import ConventionsSchema, FileNaming
from pytest_bdd import given, parsers, scenarios, then, when
from repositories.conventions_repository import ConventionsRepository
from repositories.json_repository import JsonRepository

scenarios("Conventions.feature")

VALID_FILE_PATTERN = "{TYPE}_{VERSION}_{DESCRIPTION}"
VALID_FILE_CONTENT = {
    "file_naming": {
        "pattern": VALID_FILE_PATTERN,
        "version_format": "X-Y",
        "supported_types": ["GUIDE", "SPACE"],
        "output_pattern": "{TYPE}--{DESCRIPTION}",
        "type_separator": "_",
    }
}

DEFAULT_SOURCES: dict[str, Callable[[ConventionsRepository], Any]] = {
    "a new FileNaming": lambda repo: FileNaming(),
    "a new ConventionsSchema": lambda repo: ConventionsSchema(),
    "ConventionsSchema.get_default": lambda repo: ConventionsSchema.get_default(),
    "the repository": lambda repo: repo.get_default_conventions(),
}


@pytest.fixture
def repo() -> ConventionsRepository:
    return ConventionsRepository(JsonRepository())


def _file_naming(result: Any) -> FileNaming:
    """The FileNaming of a FileNaming, a schema or a load-or-default tuple."""
    if isinstance(result, tuple):
        result = result[0]
    if isinstance(result, ConventionsSchema):
        return result.file_naming
    assert isinstance(result, FileNaming)
    return result


def _assert_defaults(naming: FileNaming) -> None:
    assert naming.pattern == "{TYPE}-{VERSION}-{DESCRIPTION}"
    assert naming.version_format == "X-Y"
    assert naming.output_pattern == "{TYPE}--{DESCRIPTION}"
    assert naming.type_separator == "_"
    assert "GUIDE" in naming.supported_types


def _split(names: str) -> list[str]:
    return [name.strip() for name in names.split(",")]


@given(
    parsers.parse(
        'custom conventions with pattern "{pattern}", version format "{version}", '
        'supported types "{types}", output pattern "{output}" '
        'and type separator "{separator}"'
    ),
    target_fixture="custom",
)
def _custom_conventions(
    pattern: str, version: str, types: str, output: str, separator: str
) -> ConventionsSchema:
    return ConventionsSchema(
        file_naming=FileNaming(
            pattern=pattern,
            version_format=version,
            supported_types=_split(types),
            output_pattern=output,
            type_separator=separator,
        )
    )


@given(
    parsers.parse('a conventions file that is "{state}"'),
    target_fixture="conventions_path",
)
def _conventions_file(ctx: Context, state: str) -> Path | None:
    path = ctx.root / ".apm" / "conventions.json"
    if state == "none":
        return None
    if state != "missing":
        path.parent.mkdir(parents=True)
        content = (
            json.dumps(VALID_FILE_CONTENT) if state == "valid" else "{ invalid json }"
        )
        path.write_text(content, encoding="utf-8")
    return path


@when(parsers.parse('the defaults are taken from "{source}"'))
def _defaults_from(ctx: Context, repo: ConventionsRepository, source: str) -> None:
    ctx.attempt(lambda: DEFAULT_SOURCES[source](repo))


@when(parsers.parse("the conventions are read from the data {data}"))
def _read_from_data(ctx: Context, data: str) -> None:
    ctx.attempt(lambda: ConventionsSchema.from_dict(json.loads(data)))


@when("the conventions are converted to a dictionary and back")
def _round_trip(ctx: Context, custom: ConventionsSchema) -> None:
    ctx.attempt(lambda: ConventionsSchema.from_dict(custom.to_dict()))


@when(parsers.parse('the default conventions are saved to "{relative}"'))
def _save_defaults(ctx: Context, repo: ConventionsRepository, relative: str) -> None:
    ctx.attempt(
        lambda: repo.save_conventions(
            ctx.root / relative, ConventionsSchema.get_default()
        )
    )


@when("the conventions file is loaded")
def _load(
    ctx: Context, repo: ConventionsRepository, conventions_path: Path | None
) -> None:
    assert conventions_path is not None
    ctx.attempt(lambda: repo.load_conventions(conventions_path))


@when("the conventions file is loaded or defaulted")
def _load_or_default(
    ctx: Context, repo: ConventionsRepository, conventions_path: Path | None
) -> None:
    ctx.attempt(lambda: repo.load_or_default(conventions_path))


@then("the conventions are the defaults")
def _are_defaults(ctx: Context) -> None:
    _assert_defaults(_file_naming(ctx.result))


@then("the conventions are those of the valid file")
def _are_valid_file(ctx: Context) -> None:
    naming = _file_naming(ctx.result)
    assert naming.pattern == VALID_FILE_PATTERN
    assert naming.supported_types == ["GUIDE", "SPACE"]


@then(parsers.parse('the conventions loaded from "{relative}" are the defaults'))
def _loaded_are_defaults(
    ctx: Context, repo: ConventionsRepository, relative: str
) -> None:
    _assert_defaults(_file_naming(repo.load_conventions(ctx.root / relative)))


@then(parsers.parse('the file "{relative}" exists'))
def _file_exists(ctx: Context, relative: str) -> None:
    assert ctx.error is None
    assert (ctx.root / relative).is_file()


@then(parsers.parse('the pattern is "{expected}"'))
def _pattern(ctx: Context, expected: str) -> None:
    assert _file_naming(ctx.result).pattern == expected


@then(parsers.parse('the version format is "{expected}"'))
def _version_format(ctx: Context, expected: str) -> None:
    assert _file_naming(ctx.result).version_format == expected


@then(parsers.parse('the output pattern is "{expected}"'))
def _output_pattern(ctx: Context, expected: str) -> None:
    assert _file_naming(ctx.result).output_pattern == expected


@then(parsers.parse('the type separator is "{expected}"'))
def _type_separator(ctx: Context, expected: str) -> None:
    assert _file_naming(ctx.result).type_separator == expected


@then(parsers.parse('the supported types are "{expected}"'))
def _supported_types(ctx: Context, expected: str) -> None:
    assert _file_naming(ctx.result).supported_types == _split(expected)


@then(parsers.parse("{type_str} is a supported type"))
def _is_supported(ctx: Context, type_str: str) -> None:
    assert type_str in _file_naming(ctx.result).supported_types


@then(parsers.parse("there are {count:d} warnings"))
@then(parsers.parse('there is {count:d} warning mentioning "{text}"'))
def _warnings(ctx: Context, count: int, text: str | None = None) -> None:
    warnings = ctx.result[1]
    assert len(warnings) == count
    if text is not None:
        assert text in warnings[0]
