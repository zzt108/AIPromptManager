"""Shared fixtures and steps for the BDD scenarios."""

from __future__ import annotations

import builtins
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import pytest
from pytest_bdd import parsers, then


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

    @property
    def error(self) -> Exception | None:
        return self._error


@pytest.fixture
def ctx(tmp_path: Path) -> Context:
    return Context(root=tmp_path)


@then(parsers.parse('the operation fails with {error_type} mentioning "{text}"'))
def _operation_fails(ctx: Context, error_type: str, text: str) -> None:
    expected = getattr(builtins, error_type)
    assert isinstance(ctx.error, expected), f"expected {error_type}, got {ctx.error!r}"
    assert text in str(ctx.error)
