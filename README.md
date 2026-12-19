# AIPromptManager

> Desktop tool for managing an AI prompt library: catalog your prompts, pick the ones a role needs, and copy them into a project's `.agent/rules/` folder.

[![CI](https://github.com/zzt108/AIPromptManager/actions/workflows/ci.yml/badge.svg)](https://github.com/zzt108/AIPromptManager/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

## What it does

AIPromptManager is the **tool**. Your prompts live in a separate **data** folder or repository (the prompt library), and you point the tool at it with `--data-dir`. The app has three tabs, one per step:

1. **Knowledge Base**: scans the library and lists every prompt ("skill") with its type, version and status.
2. **Profession Designer**: you pick the skills a role needs (for example "backend developer") and save the selection as `agent.config.json`.
3. **Agent Onboarding**: copies the selected skills into a project's `.agent/rules/` folder, and keeps the copies in sync later.

A note on terms: a **skill** here is simply one prompt file. The project used the word before it became mainstream, and it is simpler than the common meaning today (a packaged capability an AI tool loads on demand). See the [User Guide](USER_GUIDE.md#1-the-idea-in-one-minute).

![Overview: the prompt library is scanned, skills are selected into agent.config.json, then copied into the project's .agent/rules folder](.doc/images/overview.svg)

## Quick start

```powershell
git clone https://github.com/zzt108/AIPromptManager.git
cd AIPromptManager

python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"

# Run with the bundled sample library
python src/main.py

# Run with your own library
python src/main.py --data-dir C:\Path\To\YourPrompts
```

On Windows, `apmDemo.bat` starts the app with `sample_data/`, and `apm.bat` starts it with `C:\git\aiprompts`. Both set `SEQ_URL` so the logs also go to a local [Seq](https://datalust.co/seq) server; without `SEQ_URL` the app logs to the console only.

See [SETUP.md](SETUP.md) for the VS Code setup and tasks.

New to the app? The [User Guide](USER_GUIDE.md) walks through the three tabs and the typical workflows.

## The prompt library

The data folder needs nothing up front: on first start the app creates `.apm/` and an empty `registry.json`. A typical library looks like this ([`sample_data/`](sample_data/) is a working example):

```text
YourPrompts/
├── .apm/
│   ├── registry.json      # catalog of skills (written by the app)
│   ├── conventions.json   # file naming rules (optional, defaults apply)
│   └── settings.json      # app settings, e.g. the merge tool
├── .archive/              # archived skills, same subfolders as before
└── prompts/               # any folder layout you like
    ├── GUIDE-1-0-Getting-Started.md
    ├── PROMPT-1-0-Code-Review.md
    └── SPACE-1-0-Web-Development.md
```

A `registry.json` in the library root (the old location) is moved into `.apm/` automatically.

### File naming

Skill files follow the pattern from `conventions.json`, by default `{TYPE}-{VERSION}-{DESCRIPTION}`:

| Part | Example | Notes |
|---|---|---|
| `TYPE` | `GUIDE`, `SPACE`, `PROMPT`, `WORKFLOW`, `SKILL`, `DOMAIN` | `_` adds a subtype, e.g. `GUIDE_CC` |
| `VERSION` | `1-0`, `260120` | semantic (`major-minor`) or date based |
| `DESCRIPTION` | `Getting-Started` | free text |

Copies in a project drop the version (`{TYPE}--{DESCRIPTION}`), so `GUIDE-1-0-Getting-Started.md` becomes `GUIDE--Getting-Started.md`. The project never has to change its references when a new version arrives.

When a file name does not match, the app still lists it and tries the first H1 heading or the YAML frontmatter for its metadata.

## Features

**Knowledge Base**

- Real-time filter by name or path, sortable columns
- Hide / Show skills (hidden skills are greyed out and left out of the Profession Designer)
- Rename with suggestions, Move to Folder, edit the H1 title
- Archive / Restore, with the original folder structure kept under `.archive/`
- Compare two or three selected skills in an external merge tool (P4Merge, KDiff3, WinMerge, VS Code presets)
- Quick View, Show in Explorer, Open with Editor, Open with Notepad
- Markdown (`.md`) and YAML (`.yml`, `.yaml`) files

**Profession Designer**

- Available / Selected lists; only enabled (not hidden) skills are offered
- New, Load and Save of `agent.config.json`

**Agent Onboarding**

- Builds `.agent/rules/` in the chosen project folder from an `agent.config.json`
- Compares timestamps for every file and asks before overwriting:
  - **Update available**: the library copy is newer, overwrite the project copy
  - **Local changes**: the project copy is newer, push it back to the library
- Warns when a newer version of a skill exists in the library

### Skill status

![Skill status: valid, unrecognized and parse_error come from the scan; valid skills can be archived and restored; hiding is a separate flag](.doc/images/skill-lifecycle.svg)

## Architecture

Plain layered design, wired by hand in `src/main.py` (constructor injection, no framework). The UI is plain Tkinter.

![Architecture: main.py wires UI, services, repositories and models; services and repositories read and write the data dir](.doc/images/architecture.svg)

More diagrams and history: [.doc/architecture.md](.doc/architecture.md), [.doc/README-AIPromptManager.md](.doc/README-AIPromptManager.md), [.doc/PROJECT_STATUS.md](.doc/PROJECT_STATUS.md).

## Development

```powershell
pytest tests/ -v        # tests
mypy --strict src/      # type check (strict, 0 errors expected)
black src/ tests/       # format
```

- Python 3.10+, strict type hints, `structlog` for logging, `pytest` for tests.
- Rules and their examples live in `tests/features/*.feature` (pytest-bdd); the generated overview is [.doc/rules-overview.md](.doc/rules-overview.md). Run one area: `pytest tests/bdd/test_naming.py`.
- UI tests need a working Tcl/Tk; they skip themselves when Tk cannot start at all.
- CI ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) runs pytest and `mypy --strict` on Windows with Python 3.10, 3.11 and 3.12.
- Local git hooks (not versioned): `pre-commit` runs black, `pre-push` runs pytest and mypy.

## Roadmap

Next up is storing **professions** (base roles) and **domains** (a profession plus project-specific skills) under `.apm/` in the library, so a project references one domain file. Details: [.doc/PROJECT_STATUS.md](.doc/PROJECT_STATUS.md). Changes per release: [CHANGELOG.md](CHANGELOG.md).

## Contributing

Contributions welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Apache License 2.0, see [LICENSE](LICENSE).
