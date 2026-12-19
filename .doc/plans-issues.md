# Plans & issues backlog

## Open

- **Production wiring untested** (found 2026-12-19, BDD tests Phase 1b): all `RegistryService` / `AgentBuilder` tests
  build the services without `NamingService` (legacy regex branch), while `src/main.py` wires `NamingService`. The
  production path has no tests; the legacy branch (`registry_service.py` legacy regex, `agent_builder.py` legacy
  regex) may be dead code in production.
- **Duplicated naming logic** (found 2026-12-19): version-less renaming in `NamingService.make_versionless` and
  `AgentBuilder._make_versionless_name`; parent-type / known-type logic in `NamingService` and `ConventionsSchema`;
  file-name parsing in `NamingService.parse_filename` and `RegistryService._extract_metadata`.
- **AgentBuilder regex diverges** (found 2026-12-19): `AgentBuilder`'s legacy regex accepts only `[A-Z_]+` types (no
  digits, no lowercase); `NamingService` and the registry accept `[a-zA-Z0-9_]+`.
- **Dead pytest config** (found 2026-12-19): `pyproject.toml [tool.pytest.ini_options]` is ignored because
  `pytest.ini` exists; remove one of them.
- **Python template for the test-review skill** (decided 2026-12-19): after the BDD tests feature, port the pytest-bdd
  catalog as `templates/pytest-bdd/` into the AiPrompts `test-review` skill (separate feature in AiPrompts).
- **No `@partial` / `@defect` / `@deprecated` rules yet** (found 2026-12-19, BDD tests): the markers are registered but
  unused, so `pytest -m partial` selects nothing. Not a defect; tag a rule when a real gap or defect shows up.
- **CONTRIBUTING.md check commands** (found 2026-12-19): it lists `mypy --strict src/ tests/`, but only `src/` is
  strict-clean (the hook and CI use `mypy src tests` and `mypy --strict src/`). Align the text.
- **UI tests not migrated** (decided 2026-12-19): the `tests/test_*.py` Tk tests stay plain pytest; the rule catalog covers non-UI areas only.
- **Step helpers write files by hand** (found 2026-12-19, BDD tests Phase 6, S2): six steps in `tests/bdd/` (`test_conventions`, `test_persistence`, `test_profession`, `test_registry_file` x2, `test_settings`) call `write_text(..., encoding="utf-8")` themselves; `write_library_file` in `bdd/conftest.py` does the same and creates parent folders. Reuse it.
