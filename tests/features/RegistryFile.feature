Feature: RegistryFile - the registry file

  Rule: RegistryFile.SkillRoundTrip
    A skill entry keeps name, path, description, type, version and basename through save and load.

    Scenario: Read a skill from its dictionary
      Given the skill dictionary {"name": "test-guide", "path": "guides/test.md", "description": "Test Guide", "type": "GUIDE", "major": 2, "minor": 3, "basename": "test"}
      When the skill is read from the dictionary
      Then the skill's "name" is "test-guide"
      And the skill's "path" is "guides/test.md"
      And the skill's "description" is "Test Guide"
      And the skill's "type" is "GUIDE"
      And the skill's "major" is 2
      And the skill's "minor" is 3
      And the skill's "basename" is "test"

    Scenario: Write a skill to its dictionary
      Given the skill "python-conventions" at "platform/python/GUIDE-1-0-coding-convention-python.md" described "Python Coding Conventions & Standards" with type "GUIDE", version 1.0 and basename "coding-convention-python"
      When the skill is written to a dictionary
      Then the dictionary entry "name" is "python-conventions"
      And the dictionary entry "path" is "platform/python/GUIDE-1-0-coding-convention-python.md"
      And the dictionary entry "description" is "Python Coding Conventions & Standards"
      And the dictionary entry "type" is "GUIDE"
      And the dictionary entry "major" is 1
      And the dictionary entry "minor" is 0
      And the dictionary entry "basename" is "coding-convention-python"

    Scenario: A skill survives a dictionary round trip
      Given the skill "python-conventions" at "platform/python/GUIDE-1-0-coding-convention-python.md" described "Python Coding Conventions & Standards" with type "GUIDE", version 1.0 and basename "coding-convention-python"
      When the skill is written to a dictionary and read back
      Then the restored skill equals the original

  Rule: RegistryFile.VersionRequired
    A registry without a `version` field is rejected with "Missing 'version' field".

    Scenario: Read a registry without a version
      When the registry is read from the data {"ingredients": {}}
      Then the operation fails with ValueError mentioning "Missing 'version' field"

  Rule: RegistryFile.KeyMatchesName
    Every registry entry's key must equal its skill name, otherwise loading fails with "name mismatch".

    Scenario Outline: Load a registry file whose entry key differs from the skill name
      Given a registry file "registry.json" with the entry key "<key>" for the skill named "<name>"
      When the registry file "registry.json" is loaded
      Then the operation fails with ValueError mentioning "name mismatch"

      Examples:
        | key         | name              |
        | wrong-key   | python-conventions |
        | correct-key | wrong-name        |

    Scenario: Load a registry file whose entry key equals the skill name
      Given a registry file "registry.json" with the entry key "python-conventions" for the skill named "python-conventions"
      When the registry file "registry.json" is loaded
      Then the registry has version "1.0" and 1 skills

  Rule: RegistryFile.StoredUnderIngredients
    The registry file stores skills under the legacy key `ingredients`.

    Scenario: Write a registry to a dictionary
      Given the skill "python-conventions" at "platform/python/GUIDE-1-0-coding-convention-python.md" described "Python Coding Conventions & Standards" with type "GUIDE", version 1.0 and basename "coding-convention-python"
      And a registry of version "1.0" holding the skill
      When the registry is written to a dictionary
      Then the dictionary entry "version" is "1.0"
      And the dictionary holds the skill "python-conventions" under "ingredients"

    Scenario: Read a registry from a dictionary
      When the registry is read from the data {"version": "1.0", "ingredients": {"test": {"name": "test", "path": "test.md", "description": "Test", "type": "GUIDE", "major": 1, "minor": 0, "basename": "test"}}}
      Then the registry has version "1.0" and 1 skills
      And the registry has the skill "test"

  Rule: RegistryFile.LoadSave
    A saved registry loads back with the same version and skills; loading a missing file fails with FileNotFoundError.

    Scenario: Save a new registry file
      Given the skill "test" at "test.md" described "Test Skill" with type "GUIDE", version 1.0 and basename "test"
      And a registry of version "1.0" holding the skill
      When the registry is saved to "new_registry.json"
      Then the registry file "new_registry.json" loads with version "1.0" and the skill "test"

    Scenario: Save and load the sample registry
      Given the sample registry file "registry.json"
      When the registry file "registry.json" is saved to "round_trip.json" and loaded back
      Then the copy has the same version and skills as the original
      And the registry has version "1.0" and 2 skills

    Scenario: Load a missing registry file
      When the registry file "missing.json" is loaded
      Then the operation fails with FileNotFoundError mentioning "File not found"
