"""Steps for Persistence.feature."""

from __future__ import annotations

import json

from bdd.conftest import Context
from pytest_bdd import given, parsers, scenarios, then, when
from repositories.json_repository import JsonRepository

scenarios("Persistence.feature")


@given(parsers.parse('the JSON file "{name}" with the content {content}'))
def _json_file(ctx: Context, name: str, content: str) -> None:
    (ctx.root / name).write_text(content, encoding="utf-8")


@when(parsers.parse('the JSON file "{name}" is loaded'))
def _load(ctx: Context, name: str) -> None:
    ctx.attempt(lambda: JsonRepository.load_json(ctx.root / name))


@when(parsers.parse('the data {data} is saved to "{name}"'))
def _save(ctx: Context, data: str, name: str) -> None:
    ctx.attempt(lambda: JsonRepository.save_json(ctx.root / name, json.loads(data)))


@then(parsers.parse("the loaded data is {expected}"))
def _loaded_data(ctx: Context, expected: str) -> None:
    assert ctx.result == json.loads(expected)


@then(parsers.parse('the JSON file "{name}" contains {expected}'))
def _file_contains(ctx: Context, name: str, expected: str) -> None:
    assert ctx.error is None
    saved = json.loads((ctx.root / name).read_text(encoding="utf-8"))
    assert saved == json.loads(expected)


@then(parsers.parse('the text of "{name}" is'))
def _text_is(ctx: Context, name: str, docstring: str) -> None:
    assert ctx.error is None
    assert (ctx.root / name).read_text(encoding="utf-8") == docstring
