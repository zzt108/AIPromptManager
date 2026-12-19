Feature: Rename - renaming skills and suggesting names

  Rule: Rename.RenamesFileAndEntry
    Renaming changes the file name on disk and replaces the registry entry; other skills stay.

    Scenario: Rename a skill in the same folder
      Given the standard library
      And a registered skill "core/GUIDE-1-2-General.md"
      When the skill "GUIDE-1-2-General" is renamed to type "GUIDE", version 1.3 and basename "RenamedGeneral"
      Then the library file "core/GUIDE-1-2-General.md" does not exist
      And the library file "core/GUIDE-1-3-RenamedGeneral.md" exists
      And the skill "GUIDE-1-2-General" is not registered
      And the skill "GUIDE-1-3-RenamedGeneral" has the basename "RenamedGeneral"

    Scenario: Rename a skill in a subfolder and keep the others
      Given the standard library
      And a registered skill "core/GUIDE-1-2-General.md"
      And a registered skill "platform/python/GUIDE-1-0-coding-convention-python.md"
      When the skill "GUIDE-1-0-coding-convention-python" is renamed to type "GUIDE", version 1.1 and basename "PythonConventions"
      Then the skill "GUIDE-1-1-PythonConventions" is registered
      And the skill "GUIDE-1-2-General" is registered
      And the registry lists 2 skills

  Rule: Rename.Rejects
    Renaming an unknown skill fails, and renaming onto an existing file fails with "already exists".

    Scenario: Rename an unknown skill
      Given the standard library
      When the skill "nonexistent" is renamed to type "GUIDE", version 1.0 and basename "New"
      Then the operation fails with KeyError mentioning "not found"

    Scenario: Rename onto an existing file
      Given the standard library
      And the library file "core/GUIDE-1-3-Target.md" containing:
        """
        Target
        """
      And a registered skill "core/GUIDE-1-2-General.md"
      And a registered skill "core/GUIDE-1-3-Target.md"
      When the skill "GUIDE-1-2-General" is renamed to type "GUIDE", version 1.3 and basename "Target"
      Then the operation fails with ValueError mentioning "already exists"

  Rule: Rename.SameNameNoop
    Renaming to the current name leaves the file and the entry as they are.

    Scenario: Rename a skill to its own name
      Given the standard library
      And a registered skill "core/GUIDE-1-2-General.md"
      When the skill "GUIDE-1-2-General" is renamed to type "GUIDE", version 1.2 and basename "General"
      Then the library file "core/GUIDE-1-2-General.md" exists
      And the skill "GUIDE-1-2-General" is registered

  Rule: Rename.SuggestFromH1
    For a badly named file, the H1 is suggested as a PascalCase basename.

    Scenario: Suggest a name from the H1
      Given the unregistered skill file "random_file.md" of type "Uncategorized" containing:
        """
        # Setup Guide

        Some content
        """
      When rename suggestions are asked for the skill file
      Then the suggestion from "H1 Heading" has the basename "SetupGuide"

  Rule: Rename.SuggestFromFrontmatter
    YAML frontmatter `type`, `version` and `name` become a suggestion.

    Scenario: Suggest a name from the frontmatter
      Given the unregistered skill file "bad-name.md" of type "Uncategorized" containing:
        """
        ---
        type: PROMPT
        version: 2.1
        name: "Awesome Generator"
        ---
        # Ignored H1
        """
      When rename suggestions are asked for the skill file
      Then the suggestion from "YAML Frontmatter" has the type "PROMPT"
      And the suggestion from "YAML Frontmatter" has the version 2.1
      And the suggestion from "YAML Frontmatter" has the basename "AwesomeGenerator"

  Rule: Rename.SuggestFromFileName
    The cleaned file stem is always offered as a PascalCase suggestion.

    Scenario: Suggest a name from the file name
      Given the unregistered skill file "my-cool_script.md" of type "Uncategorized" containing:
        """
        No metadata
        """
      When rename suggestions are asked for the skill file
      Then the suggestion from "Cleaned Filename" has the basename "MyCoolScript"

  Rule: Rename.SuggestedTypeDefaultsToGuide
    A suggestion whose type would be Uncategorized gets type GUIDE.

    Scenario: The H1 suggestion of an Uncategorized skill
      Given the unregistered skill file "random_file.md" of type "Uncategorized" containing:
        """
        # Setup Guide
        """
      When rename suggestions are asked for the skill file
      Then the suggestion from "H1 Heading" has the type "GUIDE"

    Scenario: A frontmatter suggestion of type Uncategorized
      Given the unregistered skill file "test.md" of type "Uncategorized" containing:
        """
        ---
        type: Uncategorized
        name: Foo
        ---
        """
      When rename suggestions are asked for the skill file
      Then the suggestion from "YAML Frontmatter" has the type "GUIDE"

  Rule: Rename.SkipSuggestionEqualToName
    An H1 suggestion that equals the current stem is not offered.

    Scenario: The H1 equals the file stem
      Given the unregistered skill file "SetupGuide.md" of type "GUIDE" containing:
        """
        # SetupGuide
        """
      When rename suggestions are asked for the skill file
      Then there is no suggestion from "H1 Heading"
      And the suggestion from "Cleaned Filename" is offered
