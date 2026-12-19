Feature: Catalog - registering and finding skills

  Rule: Catalog.AddSkill
    Adding a file creates an entry named after the file stem with metadata from the file name and the H1 as description, unless a description is given.

    Scenario: Add a skill with the H1 as description
      Given the standard library
      When the skill file "core/GUIDE-1-2-General.md" is added
      Then the skill is named "GUIDE-1-2-General"
      And the skill has type "GUIDE", version 1.2 and basename "General"
      And the skill has the description "General Coding Conventions"

    Scenario: Add a skill with a given description
      Given the standard library
      When the skill file "core/GUIDE-1-2-General.md" is added with the description "Custom Description"
      Then the skill has the description "Custom Description"

  Rule: Catalog.AddSkillRejects
    Adding fails for a skill that is already registered ("already exists") and for a file that does not exist.

    Scenario: Add a skill twice
      Given the standard library
      And a registered skill "core/GUIDE-1-2-General.md"
      When the skill file "core/GUIDE-1-2-General.md" is added
      Then the operation fails with ValueError mentioning "already exists"

    Scenario: Add a file that does not exist
      Given the standard library
      When the skill file "core/NONEXISTENT.md" is added
      Then the operation fails with FileNotFoundError mentioning "not found"

  Rule: Catalog.DescriptionFallback
    When a file has no H1, its description is the file stem.

    Scenario: Add a file without a heading
      Given the standard library
      And the library file "core/GUIDE-1-0-NoHeading.md" containing:
        """
        No heading here.
        """
      When the skill file "core/GUIDE-1-0-NoHeading.md" is added
      Then the skill has the description "GUIDE-1-0-NoHeading"

  Rule: Catalog.RemoveSkill
    Removing deletes the entry; removing an unknown name fails with "not found".

    Scenario: Remove a registered skill
      Given the standard library
      And a registered skill "core/GUIDE-1-2-General.md"
      When the skill "GUIDE-1-2-General" is removed
      Then the skill "GUIDE-1-2-General" is not registered

    Scenario: Remove an unknown skill
      Given the standard library
      When the skill "nonexistent" is removed
      Then the operation fails with KeyError mentioning "not found"

  Rule: Catalog.GetSkill
    Looking up a name returns its entry, or nothing for an unknown name.

    Scenario: Look up a registered skill
      Given the standard library
      And a registered skill "core/GUIDE-1-2-General.md"
      When the skill "GUIDE-1-2-General" is looked up
      Then the lookup returns the skill "GUIDE-1-2-General"

    Scenario: Look up an unknown skill
      Given the standard library
      When the skill "nonexistent" is looked up
      Then the lookup returns nothing

  Rule: Catalog.ListSortedByName
    Listing returns all entries sorted by name; an empty registry lists nothing.

    Scenario: List an empty registry
      Given the standard library
      When all skills are listed
      Then the list is empty

    Scenario: List a library that has no registry file yet
      Given the standard library
      And there is no registry file
      When all skills are listed
      Then the list is empty

    Scenario: List skills sorted by name
      Given the standard library
      And a registered skill "core/GUIDE-1-2-General.md"
      And a registered skill "platform/python/GUIDE-1-0-coding-convention-python.md"
      When all skills are listed
      Then the listed names are "GUIDE-1-0-coding-convention-python, GUIDE-1-2-General"

  Rule: Catalog.UpdatePath
    A skill's path can be changed to an existing file; an unknown name or a missing file fails.

    Scenario: Point a skill to another existing file
      Given the standard library
      And a registered skill "core/GUIDE-1-2-General.md"
      When the path of the skill "GUIDE-1-2-General" is changed to "core/GUIDE-1-3-General.md"
      Then the skill "GUIDE-1-2-General" points to "core/GUIDE-1-3-General.md"

    Scenario: Change the path of an unknown skill
      Given the standard library
      When the path of the skill "nonexistent" is changed to "some/path.md"
      Then the operation fails with KeyError mentioning "not found"

    Scenario: Change the path to a missing file
      Given the standard library
      And a registered skill "core/GUIDE-1-2-General.md"
      When the path of the skill "GUIDE-1-2-General" is changed to "missing/path.md"
      Then the operation fails with FileNotFoundError mentioning "doesn't exist"

  Rule: Catalog.Refresh
    Refresh adds new files from the given folders, removes entries whose file is gone and reports a missing folder as an error.

    Scenario: Refresh one folder
      Given the standard library
      When the folders "core" are refreshed
      Then the refresh reports 2 added, 0 updated and 0 removed

    Scenario: Refresh several folders
      Given the standard library
      When the folders "core, platform/python, workflows" are refreshed
      Then the refresh reports 4 added, 0 updated and 0 removed

    Scenario: Refresh a folder that does not exist
      Given the standard library
      When the folders "nonexistent" are refreshed
      Then the refresh reports 0 added, 0 updated and 0 removed
      And the refresh reports one error mentioning "not found"

    Scenario: Refresh after a file was deleted
      Given the standard library
      And a registered skill "core/GUIDE-1-2-General.md"
      And the library file "core/GUIDE-1-2-General.md" is deleted
      When the folders "core" are refreshed
      Then the refresh reports 1 removed
      And the skill "GUIDE-1-2-General" is not registered

  Rule: Catalog.RefreshStatus
    Refresh registers files that do not match the naming pattern as Unrecognized with "Pattern mismatch", matching files as Valid, and neither is an error.

    Scenario: Refresh a file that does not match the naming pattern
      Given the library file "professions/random_notes.md" containing:
        """
        # My random notes
        """
      When the folders "professions" are refreshed
      Then the refresh reports 1 added, 0 updated and 0 removed
      And the refresh reports no errors
      And the skill "random_notes" has the status UNRECOGNIZED
      And the skill "random_notes" has a status detail mentioning "Pattern mismatch"

    Scenario: Refresh a file that matches the naming pattern
      Given the library file "professions/GUIDE-1-0-Setup.md" containing:
        """
        # Setup Guide
        """
      When the folders "professions" are refreshed
      Then the refresh reports 1 added, 0 updated and 0 removed
      And the skill "GUIDE-1-0-Setup" has the status VALID
      And the skill "GUIDE-1-0-Setup" has no status detail

  Rule: Catalog.FallbackMetadata
    A file whose metadata cannot be read gets type Uncategorized, its stem as basename and status Parse error.

    Scenario: Add a file that is not valid UTF-8
      Given the standard library
      And the library file "core/broken.md" holding invalid UTF-8 bytes
      When the skill file "core/broken.md" is added
      Then the skill has type "Uncategorized", version 0.0 and basename "broken"
      And the skill "broken" has the status PARSE_ERROR

  Rule: Catalog.VersionLookup
    All versions of a basename are listed newest first, and the latest one can be asked for; an unknown basename has none.

    Scenario: List all versions of a basename
      Given the standard library
      And a registered skill "core/GUIDE-1-2-General.md"
      And a registered skill "core/GUIDE-1-3-General.md"
      When all versions of the basename "General" are listed
      Then the listed versions are "1.3, 1.2"

    Scenario: Ask for the latest version
      Given the standard library
      And a registered skill "core/GUIDE-1-2-General.md"
      And a registered skill "core/GUIDE-1-3-General.md"
      When the latest version of the basename "General" is asked
      Then the lookup returns version 1.3

    Scenario: Ask for the versions of an unknown basename
      Given the standard library
      When the latest version of the basename "Nonexistent" is asked
      Then the lookup returns nothing
