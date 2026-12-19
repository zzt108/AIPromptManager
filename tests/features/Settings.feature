Feature: Settings - persistent user settings

  Rule: Settings.MergeToolDefault
    Without a settings file the merge tool is "manual", and reading settings writes no file.

    Scenario: Read the merge tool without a settings file
      Given no settings file
      When the merge tool is read
      Then the merge tool name is "manual"
      And no settings file exists

  Rule: Settings.MergeToolPersisted
    A saved merge-tool setting is written to the file and read back by a new instance.

    Scenario: Save and reload a custom merge tool
      Given no settings file
      When the merge tool "custom_tool" at "c:/tool.exe" with 2-way args "{l} {r}" and 3-way args "{b} {l} {r}" is saved
      Then a settings file exists
      And a new settings service reads the merge tool "custom_tool" at "c:/tool.exe" with 2-way args "{l} {r}" and 3-way args "{b} {l} {r}"

  Rule: Settings.KeepsOtherKeys
    A settings file without merge tool gives the default merge tool and keeps its other values.

    Scenario: Read a settings file that only holds another setting
      Given a settings file containing:
        """
        {"some_other_setting": 123}
        """
      When the merge tool is read
      Then the merge tool name is "manual"
      And the setting "some_other_setting" is 123
