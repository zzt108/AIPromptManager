Feature: Heading - changing the title of a skill

  Rule: Heading.ReplaceH1
    Changing a skill's title replaces the H1 in the file and the entry's description.

    Scenario: Replace the H1 of a skill
      Given the standard library
      And a registered skill "core/GUIDE-1-2-General.md"
      When the title of the skill "GUIDE-1-2-General" is changed to "New General Guide"
      Then the title change succeeds
      And the library file "core/GUIDE-1-2-General.md" contains "# New General Guide"
      And the library file "core/GUIDE-1-2-General.md" does not contain "# General Coding Conventions"
      And the registered skill "GUIDE-1-2-General" has the description "New General Guide"

  Rule: Heading.InsertWhenMissing
    A file without H1 gets one at the top, or right after its frontmatter.

    Scenario: Insert an H1 at the top
      Given the standard library
      And the library file "core/GUIDE-0-0-NoH1.md" containing:
        """
        Just some content.
        """
      And a registered skill "core/GUIDE-0-0-NoH1.md"
      When the title of the skill "GUIDE-0-0-NoH1" is changed to "Added Title"
      Then the title change succeeds
      And the library file "core/GUIDE-0-0-NoH1.md" starts with the line "# Added Title"
      And the library file "core/GUIDE-0-0-NoH1.md" contains "Just some content."

    Scenario: Insert an H1 after the frontmatter
      Given the standard library
      And the library file "core/GUIDE-1-0-FrontmatterNoH1.md" containing:
        """
        ---
        type: GUIDE
        ---

        Content.
        """
      And a registered skill "core/GUIDE-1-0-FrontmatterNoH1.md"
      When the title of the skill "GUIDE-1-0-FrontmatterNoH1" is changed to "Inserted Title"
      Then the title change succeeds
      And the library file "core/GUIDE-1-0-FrontmatterNoH1.md" starts with the frontmatter "type: GUIDE"
      And the library file "core/GUIDE-1-0-FrontmatterNoH1.md" has the line "# Inserted Title" after its frontmatter

  Rule: Heading.KeepFrontmatter
    Replacing the H1 keeps the frontmatter unchanged.

    Scenario: Replace the H1 of a file with frontmatter
      Given the standard library
      And the library file "core/GUIDE-1-0-Frontmatter.md" containing:
        """
        ---
        type: GUIDE
        ---

        # Old Title

        Content.
        """
      And a registered skill "core/GUIDE-1-0-Frontmatter.md"
      When the title of the skill "GUIDE-1-0-Frontmatter" is changed to "New Title"
      Then the title change succeeds
      And the library file "core/GUIDE-1-0-Frontmatter.md" starts with the frontmatter "type: GUIDE"
      And the library file "core/GUIDE-1-0-Frontmatter.md" contains "# New Title"
      And the library file "core/GUIDE-1-0-Frontmatter.md" does not contain "# Old Title"

  Rule: Heading.UnknownSkill
    Changing the title of an unknown skill does nothing and reports failure.

    Scenario: Change the title of an unknown skill
      Given the standard library
      When the title of the skill "NonExistent" is changed to "New Title"
      Then the title change reports failure
