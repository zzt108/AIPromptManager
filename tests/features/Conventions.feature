Feature: Conventions - naming conventions file

  Rule: Conventions.Defaults
    Without a conventions file the defaults apply: pattern `{TYPE}-{VERSION}-{DESCRIPTION}`, version format `X-Y`, output `{TYPE}--{DESCRIPTION}`, separator `_`, GUIDE supported.

    Scenario Outline: Defaults from every source
      When the defaults are taken from "<source>"
      Then the conventions are the defaults

      Examples:
        | source                         |
        | a new FileNaming               |
        | a new ConventionsSchema        |
        | ConventionsSchema.get_default  |
        | the repository                 |

  Rule: Conventions.MissingFieldsDefault
    A conventions file with missing fields gets the default for each missing field.

    Scenario: An empty object gives the defaults
      When the conventions are read from the data {}
      Then the conventions are the defaults

    Scenario: A partly given section keeps the defaults for the rest
      When the conventions are read from the data {"file_naming": {"pattern": "custom", "type_separator": "."}}
      Then the pattern is "custom"
      And the type separator is "."
      And the version format is "X-Y"
      And the output pattern is "{TYPE}--{DESCRIPTION}"
      And GUIDE is a supported type

    Scenario: A fully given section is read as given
      When the conventions are read from the data {"file_naming": {"pattern": "{TYPE}_{VERSION}_{DESCRIPTION}", "version_format": "X.Y", "supported_types": ["CUSTOM", "TYPE"], "output_pattern": "{TYPE}_{DESCRIPTION}", "type_separator": "-"}}
      Then the pattern is "{TYPE}_{VERSION}_{DESCRIPTION}"
      And the version format is "X.Y"
      And the supported types are "CUSTOM, TYPE"
      And the output pattern is "{TYPE}_{DESCRIPTION}"
      And the type separator is "-"

  Rule: Conventions.RoundTrip
    Saved conventions load back with the same values; saving creates the file and its folder.

    Scenario: Custom conventions survive a dictionary round trip
      Given custom conventions with pattern "custom", version format "X.Y.Z", supported types "A, B", output pattern "out" and type separator "."
      When the conventions are converted to a dictionary and back
      Then the pattern is "custom"
      And the version format is "X.Y.Z"
      And the supported types are "A, B"
      And the output pattern is "out"
      And the type separator is "."

    Scenario: Saved default conventions are loaded back from a new folder
      When the default conventions are saved to ".apm/conventions.json"
      Then the file ".apm/conventions.json" exists
      And the conventions loaded from ".apm/conventions.json" are the defaults

  Rule: Conventions.LoadErrors
    Loading a missing conventions file fails with FileNotFoundError, a malformed one with ValueError.

    Scenario Outline: Load a conventions file
      Given a conventions file that is "<state>"
      When the conventions file is loaded
      Then <outcome>

      Examples:
        | state     | outcome                                                            |
        | missing   | the operation fails with FileNotFoundError mentioning "not found"  |
        | malformed | the operation fails with ValueError mentioning "Failed to load"    |
        | valid     | the conventions are those of the valid file                        |

  Rule: Conventions.LoadOrDefaultWarns
    Load-or-default never fails: it returns the defaults and a warning when the file is missing or malformed, no warning when no file is given or the file is valid.

    Scenario: No file given
      Given a conventions file that is "none"
      When the conventions file is loaded or defaulted
      Then the conventions are the defaults
      And there are 0 warnings

    Scenario: A valid file
      Given a conventions file that is "valid"
      When the conventions file is loaded or defaulted
      Then the conventions are those of the valid file
      And there are 0 warnings

    Scenario Outline: A file that cannot be used
      Given a conventions file that is "<state>"
      When the conventions file is loaded or defaulted
      Then the conventions are the defaults
      And there is 1 warning mentioning "<text>"

      Examples:
        | state     | text      |
        | missing   | not found |
        | malformed | Invalid   |
