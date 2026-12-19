"""Steps for Heading.feature."""

from __future__ import annotations

from bdd.conftest import Context
from pytest_bdd import parsers, scenarios, then, when
from services.registry_service import RegistryService

scenarios("Heading.feature")


def _lines(ctx: Context, path: str) -> list[str]:
    return (ctx.root / path).read_text(encoding="utf-8").splitlines()


@when(parsers.parse('the title of the skill "{name}" is changed to "{title}"'))
def _change_title(
    ctx: Context, registry: RegistryService, name: str, title: str
) -> None:
    ctx.attempt(lambda: registry.update_skill_h1(name, title))


@then("the title change succeeds")
def _change_succeeds(ctx: Context) -> None:
    assert ctx.result is True


@then("the title change reports failure")
def _change_fails(ctx: Context) -> None:
    assert ctx.result is False


@then(parsers.parse('the library file "{path}" contains "{text}"'))
def _file_contains(ctx: Context, path: str, text: str) -> None:
    assert text in (ctx.root / path).read_text(encoding="utf-8")


@then(parsers.parse('the library file "{path}" does not contain "{text}"'))
def _file_lacks(ctx: Context, path: str, text: str) -> None:
    assert text not in (ctx.root / path).read_text(encoding="utf-8")


@then(parsers.parse('the library file "{path}" starts with the line "{line}"'))
def _starts_with_line(ctx: Context, path: str, line: str) -> None:
    assert _lines(ctx, path)[0] == line


@then(parsers.parse('the library file "{path}" starts with the frontmatter "{field}"'))
def _starts_with_frontmatter(ctx: Context, path: str, field: str) -> None:
    assert _lines(ctx, path)[:3] == ["---", field, "---"]


@then(
    parsers.parse(
        'the library file "{path}" has the line "{line}" after its frontmatter'
    )
)
def _line_after_frontmatter(ctx: Context, path: str, line: str) -> None:
    lines = _lines(ctx, path)
    # the frontmatter is 3 lines; production puts one blank line before the H1
    assert lines[3:5] == ["", line]
