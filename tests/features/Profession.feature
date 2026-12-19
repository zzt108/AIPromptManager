Feature: Profession - a saved skill selection and building it into an agent folder

  Rule: Profession.ConfigFile
    A profession file lists skill names; it saves and loads back, and a missing or invalid file fails ("Invalid JSON").

    Scenario: Load a profession file
      Given a profession file "agent.config.json" listing "python-conventions, plantuml-core"
      When the profession file "agent.config.json" is loaded
      Then the profession lists "python-conventions, plantuml-core"

    Scenario: Save a profession and load it back
      When the profession listing "guide1, guide2" is saved to "config.json"
      Then the profession file "config.json" loads back listing "guide1, guide2"

    Scenario: Load a profession file that does not exist
      When the profession file "missing.json" is loaded
      Then the operation fails with FileNotFoundError mentioning "not found"

    Scenario: Load a profession file with invalid JSON
      Given the library file "invalid.json" containing:
        """
        {invalid json}
        """
      When the profession file "invalid.json" is loaded
      Then the operation fails with ValueError mentioning "Invalid JSON"

  Rule: Profession.ReferencesExist
    Every skill a profession lists must exist in the registry ("Invalid ingredient references").

    Scenario: Validate a profession that lists a registered skill
      Given the standard library
      And a registered skill "core/GUIDE-1-2-General.md"
      And a profession file "p.json" listing "GUIDE-1-2-General"
      When the profession file "p.json" is validated against the registry
      Then the operation succeeds

    Scenario: Validate a profession that lists an unknown skill
      Given the standard library
      And a registered skill "core/GUIDE-1-2-General.md"
      And a profession file "p.json" listing "nonexistent"
      When the profession file "p.json" is validated against the registry
      Then the operation fails with ValueError mentioning "Invalid ingredient references"

  Rule: Profession.BuildCopiesVersionless
    Building copies each selected skill into the output folder, creating it, under its version-less name.

    Scenario: Build a profession into an output folder
      Given a library with two registered skills and a profession "p.json"
      When the profession "p.json" is built into "output/.agent/rules"
      Then the build copied 2 and skipped 0
      And the library file "output/.agent/rules" exists
      And the library file "output/.agent/rules/GUIDE--General.md" exists
      And the library file "output/.agent/rules/GUIDE--coding-convention-python.md" exists
      And the library file "output/.agent/rules/GUIDE-1-2-General.md" does not exist

    Scenario: Build into a nested output folder that does not exist
      Given a library with two registered skills and a profession "p.json"
      When the profession "p.json" is built into "new/nested/output"
      Then the library file "new/nested/output" exists

    Scenario: Build a skill whose file name has no version
      Given the library file "core/notes.md" containing:
        """
        # Notes
        """
      And a seeded skill "notes" at "core/notes.md" with status VALID, enabled
      And a profession file "p.json" listing "notes"
      When the profession "p.json" is built into "output"
      Then the build copied 1 and skipped 0
      And the library file "output/notes.md" exists

  Rule: Profession.BuildMissingSkillFails
    Building fails with "Missing skills" when the profession lists an unknown skill.

    Scenario: Build a profession that lists an unknown skill
      Given the standard library
      And a profession file "bad.json" listing "NONEXISTENT"
      When the profession "bad.json" is built into "output"
      Then the operation fails with ValueError mentioning "Missing skills"

  Rule: Profession.BuildSkipsUnchanged
    A second build skips files that have not changed.

    Scenario: Build the same profession twice
      Given a library with two registered skills and a profession "p.json"
      And the profession "p.json" was built into "output"
      When the profession "p.json" is built into "output"
      Then the build copied 0 and skipped 2

  Rule: Profession.NewerVersionWarning
    A profession that uses an older version of a skill gets a warning naming both versions; an up-to-date one gets none.

    Scenario: A newer minor version exists
      Given a library with two registered skills and a profession "p.json"
      And a registered skill "core/GUIDE-1-3-General.md"
      When the profession "p.json" is checked for newer versions
      Then there is 1 update
      And the update is for "GUIDE-1-2-General" from version "1.2" to "1.3"
      And the update text mentions "GUIDE-1-2-General"
      And the update text mentions "1.2 →"

    Scenario: A newer version shows up as a build warning
      Given a library with two registered skills and a profession "p.json"
      And a registered skill "core/GUIDE-1-3-General.md"
      When the profession "p.json" is built into "output"
      Then the build has 1 warning mentioning "1.2 →"
      And the build has 1 warning mentioning "1.3"

    Scenario: The selected version is the latest
      Given the standard library
      And a registered skill "core/GUIDE-1-2-General.md"
      And a registered skill "core/GUIDE-1-3-General.md"
      And a profession file "latest.json" listing "GUIDE-1-3-General"
      When the profession "latest.json" is checked for newer versions
      Then there are no updates

    Scenario: A newer major version exists
      Given the standard library
      And the library file "core/GUIDE-2-0-General.md" containing:
        """
        # General Coding Conventions 2
        """
      And a registered skill "core/GUIDE-1-2-General.md"
      And a registered skill "core/GUIDE-2-0-General.md"
      And a profession file "p.json" listing "GUIDE-1-2-General"
      When the profession "p.json" is checked for newer versions
      Then there is 1 update
      And the update is for "GUIDE-1-2-General" from version "1.2" to "2.0"

  Rule: Profession.SyncStatus
    Each selected skill reports Not deployed before the first build and In sync after it.

    Scenario: Sync status before the first build
      Given a library with two registered skills and a profession "p.json"
      And an empty folder "empty_output"
      When the sync status of "p.json" in "empty_output" is read
      Then the sync status of "GUIDE-1-2-General" is "not_deployed"
      And the sync status of "GUIDE-1-0-coding-convention-python" is "not_deployed"

    Scenario: Sync status after a build
      Given a library with two registered skills and a profession "p.json"
      And the profession "p.json" was built into "output"
      When the sync status of "p.json" in "output" is read
      Then the sync status of "GUIDE-1-2-General" is "in_sync"
      And the sync status of "GUIDE-1-0-coding-convention-python" is "in_sync"
