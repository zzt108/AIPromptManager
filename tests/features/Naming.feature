Feature: Naming - skill file names

  Rule: Naming.ParseVersioned
    A file name `TYPE-MAJOR-MINOR-Basename.md` yields its type, version and basename; for a path, only the file name counts.

    Scenario Outline: Parse a versioned file name
      Given the default naming conventions
      When the file name "<name>" is parsed
      Then the parsed type is "<type>"
      And the parsed version is <major>.<minor>
      And the parsed basename is "<basename>"
      And the name is not version-less

      Examples:
        | name                             | type     | major | minor | basename         |
        | GUIDE-1-2-General.md             | GUIDE    | 1     | 2     | General          |
        | GUIDE_CC-1-0-CodingConvention.md | GUIDE_CC | 1     | 0     | CodingConvention |

    Scenario: Extract the metadata of a versioned path
      Given the default naming conventions
      When the metadata of the path "prompts/GUIDE-1-2-General.md" is extracted
      Then the parsed type is "GUIDE"
      And the parsed version is 1.2
      And the parsed basename is "General"

    Scenario: Register a versioned file with a mixed-case type
      Given the standard library
      And the library file "core/GuideCC-1-0-CodingConvention.md" containing:
        """
        # Coding Convention
        """
      When the skill file "core/GuideCC-1-0-CodingConvention.md" is added
      Then the skill has type "GuideCC", version 1.0 and basename "CodingConvention"

  Rule: Naming.ParseVersionless
    A file name `TYPE--Basename.md` yields its type and basename with version 0.0 and is marked version-less.

    Scenario: Parse a version-less file name
      Given the default naming conventions
      When the file name "GUIDE--General.md" is parsed
      Then the parsed type is "GUIDE"
      And the parsed version is 0.0
      And the parsed basename is "General"
      And the name is version-less

    Scenario: Extract the metadata of a version-less path
      Given the default naming conventions
      When the metadata of the path "prompts/SPACE--WebDev.md" is extracted
      Then the parsed type is "SPACE"
      And the parsed version is 0.0
      And the parsed basename is "WebDev"

    Scenario: Register a version-less file
      Given the standard library
      And the library file "core/GUIDE--General.md" containing:
        """
        # General Guide
        """
      When the skill file "core/GUIDE--General.md" is added
      Then the skill has type "GUIDE", version 0.0 and basename "General"

  Rule: Naming.RejectUnknownPattern
    A file name that matches neither pattern is rejected with "doesn't match expected pattern".

    Scenario Outline: Reject a file name
      Given the default naming conventions
      When the file name "<name>" is parsed
      Then the operation fails with ValueError mentioning "doesn't match expected pattern"

      Examples:
        | name             |
        | invalid-file.txt |
        | GUIDE-1-0-Test   |

  Rule: Naming.ValidateFilename
    Validation answers yes for versioned and version-less names, no for anything else.

    Scenario Outline: Validate a file name
      Given the default naming conventions
      When the file name "<name>" is validated
      Then the answer is <answer>

      Examples:
        | name              | answer |
        | GUIDE-1-0-Test.md | yes    |
        | GUIDE--Test.md    | yes    |
        | invalid.txt       | no     |

  Rule: Naming.MakeVersionless
    The version-less name drops the version; a version-less or unknown name is returned unchanged.

    Scenario Outline: Make a file name version-less
      Given the default naming conventions
      When the file name "<name>" is made version-less
      Then the result is "<result>"

      Examples:
        | name                             | result                         |
        | GUIDE-1-2-General.md             | GUIDE--General.md              |
        | GUIDE_CC-1-0-CodingConvention.md | GUIDE_CC--CodingConvention.md  |
        | GUIDE--General.md                | GUIDE--General.md              |
        | random-file.txt                  | random-file.txt                |
        | README.md                        | README.md                      |

  Rule: Naming.MakeVersioned
    A type, version and basename build the versioned file name.

    Scenario Outline: Make a versioned file name
      Given the default naming conventions
      When a versioned file name is made for type "<type>", version <major>.<minor> and basename "<basename>"
      Then the result is "<result>"

      Examples:
        | type     | major | minor | basename         | result                           |
        | GUIDE    | 1     | 3     | General          | GUIDE-1-3-General.md             |
        | GUIDE_CC | 2     | 0     | CodingConvention | GUIDE_CC-2-0-CodingConvention.md |

  Rule: Naming.ParentType
    A subtype's parent type is the part before the type separator; a plain type is its own parent.

    Scenario Outline: Find the parent type
      Given naming conventions with the type separator "<separator>"
      When the parent type of "<type>" is asked
      Then the result is "<parent>"

      Examples:
        | separator | type      | parent |
        | _         | GUIDE     | GUIDE  |
        | _         | GUIDE_CC  | GUIDE  |
        | _         | SPACE_WEB | SPACE  |
        | -         | GUIDE-CC  | GUIDE  |

  Rule: Naming.KnownType
    A type is known when it or its parent type is a supported type.

    Scenario Outline: Check whether a type is known
      Given the default naming conventions
      When the type "<type>" is checked
      Then the answer is <answer>

      Examples:
        | type        | answer |
        | GUIDE       | yes    |
        | SPACE       | yes    |
        | GUIDE_CC    | yes    |
        | SPACE_WEB   | yes    |
        | UNKNOWN     | no     |
        | UNKNOWN_SUB | no     |
