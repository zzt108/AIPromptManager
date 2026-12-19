Feature: Persistence - JSON files

  Rule: Persistence.JsonLoad
    Loading JSON returns its content; a missing file fails with "File not found", invalid JSON with "Invalid JSON".

    Scenario: Load a valid JSON file
      Given the JSON file "test.json" with the content {"key": "value", "number": 42}
      When the JSON file "test.json" is loaded
      Then the loaded data is {"key": "value", "number": 42}

    Scenario: Load a missing JSON file
      When the JSON file "nonexistent.json" is loaded
      Then the operation fails with FileNotFoundError mentioning "File not found"

    Scenario: Load an invalid JSON file
      Given the JSON file "invalid.json" with the content {invalid json content}
      When the JSON file "invalid.json" is loaded
      Then the operation fails with ValueError mentioning "Invalid JSON"

  Rule: Persistence.JsonSave
    Saving JSON creates the file and missing parent folders, replaces existing content and writes indented JSON.

    Scenario: Save to a new file
      When the data {"created": true, "count": 123} is saved to "new.json"
      Then the JSON file "new.json" contains {"created": true, "count": 123}

    Scenario: Save over an existing file
      Given the JSON file "existing.json" with the content {"old": "data"}
      When the data {"new": "content"} is saved to "existing.json"
      Then the JSON file "existing.json" contains {"new": "content"}

    Scenario: Save into missing folders
      When the data {"nested": true} is saved to "nested/dir/file.json"
      Then the JSON file "nested/dir/file.json" contains {"nested": true}

    Scenario: Save writes indented JSON
      When the data {"key": "value", "nested": {"inner": "data"}} is saved to "formatted.json"
      Then the text of "formatted.json" is
        """
        {
          "key": "value",
          "nested": {
            "inner": "data"
          }
        }
        """
