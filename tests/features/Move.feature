Feature: Move - moving skills between folders

  Rule: Move.MoveSkill
    Moving puts the file into the target folder and updates the entry's path.

    Scenario: Move a skill to another folder
      Given the library file "core/test-skill.md" containing:
        """
        # Test Skill
        """
      And a seeded skill "test-skill" at "core/test-skill.md" with status VALID, enabled
      When the skills "test-skill" are moved to the folder "platform"
      Then the operation changes 1 skills
      And the library file "core/test-skill.md" does not exist
      And the library file "platform/test-skill.md" exists
      And the skill "test-skill" points to "platform/test-skill.md"
      And the skill "test-skill" has the status VALID

  Rule: Move.IntoArchive
    Moving into the archive folder archives and disables the skill.

    Scenario: Move a skill into the archive folder
      Given the library file "core/test-archive.md" containing:
        """
        # Test Archive
        """
      And a seeded skill "test-archive" at "core/test-archive.md" with status VALID, enabled
      When the skills "test-archive" are moved to the folder ".archive"
      Then the operation changes 1 skills
      And the library file "core/test-archive.md" does not exist
      And the library file ".archive/test-archive.md" exists
      And the skill "test-archive" points to ".archive/test-archive.md"
      And the skill "test-archive" has the status ARCHIVED
      And the skill "test-archive" is disabled

  Rule: Move.OutOfArchive
    Moving out of the archive folder makes the skill Valid and leaves it disabled.

    Scenario: Move a skill out of the archive folder
      Given the library file ".archive/test-restore.md" containing:
        """
        # Test Restore
        """
      And a seeded skill "test-restore" at ".archive/test-restore.md" with status ARCHIVED, disabled
      When the skills "test-restore" are moved to the folder "core"
      Then the operation changes 1 skills
      And the library file ".archive/test-restore.md" does not exist
      And the library file "core/test-restore.md" exists
      And the skill "test-restore" points to "core/test-restore.md"
      And the skill "test-restore" has the status VALID
      And the skill "test-restore" is disabled

  Rule: Move.CollisionSkips
    Moving onto an existing file does nothing and keeps both files.

    Scenario: Move onto an existing file
      Given the library file "core/collision.md" containing:
        """
        Source
        """
      And the library file "platform/collision.md" containing:
        """
        Dest
        """
      And a seeded skill "collision" at "core/collision.md" with status VALID, enabled
      When the skills "collision" are moved to the folder "platform"
      Then the operation changes 0 skills
      And the library file "core/collision.md" contains "Source"
      And the library file "platform/collision.md" contains "Dest"
