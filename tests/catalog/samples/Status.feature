Feature: Status samples

  Rule: Status.Tested
    Has a scenario.

    Scenario: One
      Given a step

  Rule: Status.Untested
    Has no scenario.

  @partial
  Rule: Status.Partial
    Has a scenario but not everything.
    Gaps: the error path

    Scenario: One part
      Given a step

  @defect
  Rule: Status.Defect
    Fails on purpose | with a pipe.

    Scenario: Known defect
      Given a step

  @deprecated
  Rule: Status.Deprecated
    Kept for history.
