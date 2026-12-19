# AIPromptManager User Guide

How to use the app day to day. For installation see [SETUP.md](SETUP.md); for the idea behind the tool see the [README](README.md).

## Contents

1. [The idea in one minute](#1-the-idea-in-one-minute)
2. [Start the app](#2-start-the-app)
3. [Knowledge Base: browse and tidy your library](#3-knowledge-base-browse-and-tidy-your-library)
4. [Profession Designer: choose skills for a role](#4-profession-designer-choose-skills-for-a-role)
5. [Agent Onboarding: copy skills into a project](#5-agent-onboarding-copy-skills-into-a-project)
6. [Settings: the merge tool](#6-settings-the-merge-tool)
7. [Typical workflows](#7-typical-workflows)
8. [Troubleshooting](#8-troubleshooting)

## 1. The idea in one minute

- A **skill** is one prompt file in your library (a guide, a workflow, a prompt ...).
- A **profession** is a saved list of skills for a role, stored as `agent.config.json`.
- **Onboarding** copies the skills of a profession into a project's `.agent/rules/` folder.

> **A note on the word "skill".** In AIPromptManager a skill is simply **one prompt file** of your library, of any type (`GUIDE`, `SPACE`, `PROMPT`, `WORKFLOW`, `SKILL`, `DOMAIN`). The project used the word long before it became mainstream, and the meaning is slightly different from today's common usage, where a "skill" usually means a packaged capability that an AI tool discovers and loads on demand (typically a folder with a `SKILL.md` file and supporting resources). Here, a skill is not a package and is not loaded on demand: the app only catalogs the file and copies it, under a version-less name, into a project's `.agent/rules/` folder. If you also use skills in the mainstream sense, treat them as separate things. (`SKILL` is additionally one of the file *types*, so "a skill of type `SKILL`" is possible.)

![Overview: the prompt library is scanned, skills are selected into agent.config.json, then copied into the project's .agent/rules folder](.doc/images/overview.svg)

The app has three tabs, one per step: **Knowledge Base**, **Profession Designer**, **Agent Onboarding**. A status line at the bottom of the window shows what the app is doing.

## 2. Start the app

```powershell
# bundled demo library
python src/main.py

# your own library
python src/main.py --data-dir C:\Path\To\YourPrompts
```

On Windows, `apmDemo.bat` opens the demo library and `apm.bat` opens `C:\git\aiprompts`.

On first start the app creates a `.apm/` folder in the library (catalog, naming rules, settings). Nothing else in your library is touched until you rename, move, archive or edit a skill yourself.

## 3. Knowledge Base: browse and tidy your library

The first tab lists every skill in the library with its status, type, version and path.

### Find skills

- **Refresh Knowledge Base** rescans the library: new files appear, files that were deleted disappear. Press it after you add or remove files outside the app.
- The **search box** (magnifier) filters by name or path while you type; the **✕** button clears it.
- Click a column header to sort.
- **Show Hidden** and **Show Archived** include those skills in the list; they are left out by default.

### What the status means

![Skill status: valid, unrecognized and parse_error come from the scan; valid skills can be archived and restored; hiding is a separate flag](.doc/images/skill-lifecycle.svg)

| Status | Meaning | What to do |
|---|---|---|
| Valid | The file name matches the naming pattern. | Nothing. |
| Unrecognized | The file name does not match (for example `random_notes.md`). The app still lists it and tries to read the title from the first `#` heading or the YAML frontmatter. | Use **Rename Intelligently...** to give it a proper name. |
| Parse error | The file could not be read. | Check the file (encoding, permissions). |
| Archived | Moved to `.archive/`. | **Restore Skills...** brings it back. |

### Work with skills (right-click menu)

Select one or more rows and right-click:

| Command | What it does |
|---|---|
| **Quick View** | Shows the file content in a small window. |
| **Compare Selected...** | Opens 2 or 3 selected skills in your merge tool (see [Settings](#6-settings-the-merge-tool)). |
| **Rename Intelligently...** | Suggests names built from the first heading, the YAML frontmatter (`type`, `version`, `name`) and the cleaned file name; you pick one of the **Suggestions** or choose **Custom (Edit manually)** and set **Type**, **Version** and **Name**. The dialog previews the new file name; **Rename** renames the file on disk and updates the catalog. |
| **Move to Folder...** | Moves the files into another folder of the library. |
| **Archive Skills...** | After a confirmation, moves the files under `.archive/`, keeping their folder structure; they are disabled. |
| **Restore Skills...** | After a confirmation, moves archived files back to their original folder. A restored skill stays **hidden** until you show it again, on purpose. |
| **Hide Selected / Show Selected** | Hides a skill from the Profession Designer without moving it (hidden skills are greyed out). |
| **Show in Explorer** | Opens the folder of the file. |
| **Open with Editor / Open with Notepad** | Opens the file for editing. |

If a target file already exists, archive, restore and move skip that skill and leave both files as they are; nothing is overwritten.

## 4. Profession Designer: choose skills for a role

Two lists side by side: **Knowledge Base** (everything you can pick) on the left, **Profession Skills** (your selection) on the right.

1. Optional: type in the search box to narrow the left list.
2. Select skills on the left and press **Add >>** (or double-click a skill). Only enabled skills are offered, so hidden and archived ones do not show up.
3. To remove a skill, select it on the right and press **<< Remove** (or double-click it).
4. Use **Move Up** / **Move Down** to put the skills in the order you want.
5. **Save Profession...** writes the selection to an `agent.config.json` file of your choice.

**New Profession** clears the lists (it asks first), and **Load Profession...** opens a saved file for further editing. Right-click a skill in either list for **Quick View** or **Open with Notepad**.

A profession only stores skill names, not the files. When you update a skill in the library, every profession that uses it gets the new content at its next onboarding.

## 5. Agent Onboarding: copy skills into a project

1. **Profession Definition**: press **Browse...** and pick the `agent.config.json` of the role.
2. **Agent Rules Folder**: press **Browse...** and pick the target, normally `.agent/rules` inside your project. The folder is created if it does not exist.
3. Press **🚀 Onboard Agent**. The **Build Log** shows what happened.

Files are copied **without the version** in the name: `GUIDE-1-0-Getting-Started.md` becomes `GUIDE--Getting-Started.md`. The project never has to change its references when a new version of a skill arrives.

### Running it again later (two-way sync)

Onboarding the same project again compares file times and only touches files that differ. For every difference the app asks you:

| Dialog | Situation | Buttons |
|---|---|---|
| **Update available** | The library copy is newer than the project copy. | **Overwrite Target (Update)** takes the library version; **Skip** leaves the project copy. |
| **Local changes** | The project copy is newer: someone edited it in the project. | **Update Source (Push)** writes the project version back into the library; **Keep Local (Skip)** leaves both files as they are. |

Files that did not change are skipped silently. If a **newer version** of a skill exists in the library (for example the profession uses 1.2 and 1.3 exists), the build log warns you with both version numbers; update the profession to pick it up.

## 6. Settings: the merge tool

Open **File → Settings...**. The only setting for now is the **Merge Tool** used by *Compare Selected...*:

- **Preset**: P4Merge, KDiff3, WinMerge or VS Code, or *Custom*.
- **Path**: where the tool is installed (`...` opens a file picker).
- **2-Way Args / 3-Way Args**: the command-line arguments for comparing two or three files.

The default is `manual`: nothing is launched until you configure a tool. Settings are saved in `.apm/settings.json` of the library.

## 7. Typical workflows

**Add a new prompt to the library**
1. Save the file in the library, named like `GUIDE-1-0-My-Topic.md`.
2. Knowledge Base → **Refresh Knowledge Base**.
3. If it shows as *Unrecognized*, right-click → **Rename Intelligently...**.

**Release a new version of a skill**
1. Add the new file next to the old one (`GUIDE-1-1-My-Topic.md`) and refresh.
2. Right-click the old version → **Archive Skills...**.
3. Re-create the profession selection with the new version and **Save Profession...**, then onboard the projects again.

**Set up a new project**
1. Designer: build the profession and save it.
2. Onboarding: pick the profession file and the project's `.agent/rules` folder → **Onboard Agent**.

**Keep a project and the library in step**
Run **Onboard Agent** again and answer the sync dialogs; push useful local edits back with **Update Source (Push)**.

## 8. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| A skill is missing from the Profession Designer | It is hidden or archived. Show it in the Knowledge Base (**Show Selected** or **Restore Skills...**). |
| A new file is not listed | Press **Refresh Knowledge Base**. |
| "Compare" does nothing | No merge tool is configured. Set one in **File → Settings...**. |
| A file is listed as *Unrecognized* | Its name does not follow `{TYPE}-{VERSION}-{DESCRIPTION}`. Rename it. |
| Onboarding warns about a missing skill | The profession lists a skill that is no longer in the library. Remove it in the Designer and save again. |
| Archive, restore or move changed 0 skills | The target file already exists. Resolve the clash by hand. |
| Something else | The log goes to the console, and to Seq when `SEQ_URL` is set (see the README). |
