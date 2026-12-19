"""Shared pytest fixtures for AI Prompt Manager tests."""

from __future__ import annotations

import tkinter as tk
from typing import Generator

import pytest


@pytest.fixture(scope="session")
def tk_root() -> Generator[tk.Tk, None, None]:
    """Create a single session-scoped hidden Tk root.

    This avoids 'invalid command name tcl_findLibrary' and other
    Tcl initialization errors on Windows when running multiple
    UI test modules.
    """
    root = tk.Tk()
    root.withdraw()
    yield root
    root.destroy()
