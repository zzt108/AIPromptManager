Feature: Archive - taking skills out of use and bringing them back

  Rule: Archive.ArchiveSkill
    Archiving moves the file under `.archive/` keeping its folder, sets status Archived and disables it.

    Scenario: Archive a registered skill
      Given the library file "core/GUIDE-1-0-Test.md" containing:
        """
        # Test Guide
        """
      And a registered skill "core/GUIDE-1-0-Test.md"
      When the skills "GUIDE-1-0-Test" are archived
      Then the operation changes 1 skills
      And the library file "core/GUIDE-1-0-Test.md" does not exist
      And the library file ".archive/core/GUIDE-1-0-Test.md" exists
      And the skill "GUIDE-1-0-Test" has the status ARCHIVED
      And the skill "GUIDE-1-0-Test" is disabled
      And the skill "GUIDE-1-0-Test" points to ".archive/core/GUIDE-1-0-Test.md"

  Rule: Archive.RestoreSkill
    Restoring moves the file back, sets status Valid and leaves it disabled.

    Scenario: Restore an archived skill
      Given the library file "core/GUIDE-1-0-Test.md" containing:
        """
        # Test Guide
        """
      And a registered skill "core/GUIDE-1-0-Test.md"
      And the skill "GUIDE-1-0-Test" is archived
      When the skills "GUIDE-1-0-Test" are restored
      Then the operation changes 1 skills
      And the library file "core/GUIDE-1-0-Test.md" exists
      And the library file ".archive/core/GUIDE-1-0-Test.md" does not exist
      And the skill "GUIDE-1-0-Test" has the status VALID
      And the skill "GUIDE-1-0-Test" is disabled
      And the skill "GUIDE-1-0-Test" points to "core/GUIDE-1-0-Test.md"

  Rule: Archive.CollisionSkips
    Archive or restore skips a skill whose destination file already exists and changes nothing.

    Scenario: Archive onto an existing archive copy
      Given the library file "core/GUIDE-1-0-Test.md" containing:
        """
        # Test Guide
        """
      And a registered skill "core/GUIDE-1-0-Test.md"
      And the library file ".archive/core/GUIDE-1-0-Test.md" containing:
        """
        Existing content
        """
      When the skills "GUIDE-1-0-Test" are archived
      Then the operation changes 0 skills
      And the library file "core/GUIDE-1-0-Test.md" exists
      And the skill "GUIDE-1-0-Test" has the status VALID

    Scenario: Restore onto an existing original
      Given the library file "core/GUIDE-1-0-Test.md" containing:
        """
        # Test Guide
        """
      And a registered skill "core/GUIDE-1-0-Test.md"
      And the skill "GUIDE-1-0-Test" is archived
      And the library file "core/GUIDE-1-0-Test.md" containing:
        """
        New content
        """
      When the skills "GUIDE-1-0-Test" are restored
      Then the operation changes 0 skills
      And the library file ".archive/core/GUIDE-1-0-Test.md" exists
      And the skill "GUIDE-1-0-Test" has the status ARCHIVED

  Rule: Archive.IgnoresInapplicable
    Archive or restore of an unknown skill, or restore of a skill that is not archived, does nothing.

    Scenario: Archive an unknown skill
      Given the standard library
      When the skills "NONEXISTENT" are archived
      Then the operation changes 0 skills

    Scenario: Restore an unknown skill
      Given the standard library
      When the skills "NONEXISTENT" are restored
      Then the operation changes 0 skills

    Scenario: Restore a skill that is not archived
      Given the library file "core/GUIDE-1-0-Test.md" containing:
        """
        # Test Guide
        """
      And a registered skill "core/GUIDE-1-0-Test.md"
      When the skills "GUIDE-1-0-Test" are restored
      Then the operation changes 0 skills
      And the skill "GUIDE-1-0-Test" has the status VALID
