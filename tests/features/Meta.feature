Feature: Meta - the rule catalog checks itself

  Rule: Meta.FeatureStructure
    Every feature file parses, every scenario is inside a `Rule:`, and scenario titles are unique within a file.

    Scenario Outline: Structure of a feature file
      Given the feature files "<files>"
      When the structure is checked
      Then <outcome>

      Examples:
        | files                   | outcome                                          |
        | real                    | there are no problems                            |
        | OutsideRule.feature     | there is a problem mentioning "outside a Rule"   |
        | SyntaxError.feature     | there is a problem mentioning "syntax error"     |
        | DuplicateTitles.feature | there is a problem mentioning "duplicate scenario title" |

  Rule: Meta.FeatureRuleIds
    Every rule ID has the form `<Area>.<RuleName>`, matches its file's area and is unique.

    Scenario Outline: Rule IDs of a feature file
      Given the feature files "<files>"
      When the rule IDs are checked
      Then <outcome>

      Examples:
        | files                           | outcome                                         |
        | real                            | there are no problems                           |
        | BadFormat.feature               | there is a problem mentioning "not of the form" |
        | WrongArea.feature               | there is a problem mentioning "wrong area"      |
        | dup_a/Dup.feature, dup_b/Dup.feature | there is a problem mentioning "duplicate rule ID" |

  Rule: Meta.RuleStatusDerived
    `@partial` needs a scenario and a `Gaps:` line; `@deprecated` allows no scenario.

    Scenario Outline: Status of a sample rule
      Given the feature files "Status.feature"
      Then the status of rule "<rule>" is "<status>"

      Examples:
        | rule              | status     |
        | Status.Tested     | tested     |
        | Status.Untested   | untested   |
        | Status.Partial    | partial    |
        | Status.Defect     | defect     |
        | Status.Deprecated | deprecated |

    Scenario Outline: Status annotations are checked
      Given the feature files "<files>"
      When the status annotations are checked
      Then <outcome>

      Examples:
        | files                           | outcome                                       |
        | real                            | there are no problems                         |
        | Status.feature                  | there are no problems                         |
        | PartialNoGaps.feature           | there is a problem mentioning "needs a Gaps"  |
        | DeprecatedWithScenario.feature  | there is a problem mentioning "must have no scenario" |

  Rule: Meta.OverviewCurrent
    `.doc/rules-overview.md` equals the overview rendered from the feature files.

    Scenario: The committed overview is current
      Given the feature files "real"
      Then the committed overview equals the rendered overview

    Scenario: A sample set renders to the expected text
      Given the feature files "Status.feature"
      Then the rendered overview equals the sample "Status.overview.md"

    Scenario: UPDATE_RULES_OVERVIEW rewrites the overview file
      Given the feature files "Status.feature"
      When the overview is written to a temporary file
      Then the temporary file equals the sample "Status.overview.md"
