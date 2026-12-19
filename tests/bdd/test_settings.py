"""Steps for Settings.feature."""

from __future__ import annotations

from pathlib import Path

from bdd.conftest import Context
from pytest_bdd import given, parsers, scenarios, then, when
from services.settings_service import SettingsService

scenarios("Settings.feature")


def _settings_path(ctx: Context) -> Path:
    return ctx.root / "settings.json"


@given("no settings file")
def _no_settings_file(ctx: Context) -> None:
    assert not _settings_path(ctx).exists()


@given("a settings file containing:")
def _settings_file(ctx: Context, docstring: str) -> None:
    _settings_path(ctx).write_text(docstring, encoding="utf-8")


@when("the merge tool is read")
def _read_merge_tool(ctx: Context) -> None:
    service = SettingsService(str(_settings_path(ctx)))
    ctx.attempt(service.get_merge_tool_config)


@when(
    parsers.parse(
        'the merge tool "{name}" at "{path}" with 2-way args "{two}" '
        'and 3-way args "{three}" is saved'
    )
)
def _save_merge_tool(ctx: Context, name: str, path: str, two: str, three: str) -> None:
    service = SettingsService(str(_settings_path(ctx)))
    config = {"name": name, "path": path, "args_2way": two, "args_3way": three}
    ctx.attempt(lambda: service.set_merge_tool_config(config))


@then(parsers.parse('the merge tool name is "{name}"'))
def _merge_tool_name(ctx: Context, name: str) -> None:
    assert ctx.result["name"] == name


@then("no settings file exists")
def _no_file(ctx: Context) -> None:
    assert not _settings_path(ctx).exists()


@then("a settings file exists")
def _file_exists(ctx: Context) -> None:
    ctx.result  # re-raise a failed save
    assert _settings_path(ctx).exists()


@then(
    parsers.parse(
        'a new settings service reads the merge tool "{name}" at "{path}" '
        'with 2-way args "{two}" and 3-way args "{three}"'
    )
)
def _reloaded(ctx: Context, name: str, path: str, two: str, three: str) -> None:
    config = SettingsService(str(_settings_path(ctx))).get_merge_tool_config()
    assert config == {
        "name": name,
        "path": path,
        "args_2way": two,
        "args_3way": three,
    }


@then(parsers.parse('the setting "{key}" is {value:d}'))
def _setting(ctx: Context, key: str, value: int) -> None:
    ctx.result  # re-raise a failed read
    service = SettingsService(str(_settings_path(ctx)))
    assert service.get(key) == value
