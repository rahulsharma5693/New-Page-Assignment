# Auto-generated BDD Test Scenarios
# URL: https://www.tivdak.com/patient-stories/
# Generated: 2025-12-14T22:51:27.380001

Feature: Navigation Menu Hover Interactions

  Scenario: Hovering over "About Tivdak" menu reveals dropdown items
    Given the user is on the "https://www.tivdak.com/patient-stories/" page
    When the user hovers over the "About Tivdak" menu
    Then the "Tivdak and You" and "What Is Tivdak?" dropdown items are displayed

  Scenario: Hovering over "About Tivdak" menu and clicking "Tivdak and You" navigates to correct page
    Given the user is on the "https://www.tivdak.com/patient-stories/" page
    When the user hovers over the "About Tivdak" menu
    And the user clicks on the "Tivdak and You" dropdown item
    Then the URL changes to include "Tivdak and You"

  Scenario: Hovering over "Results" menu reveals dropdown items
    Given the user is on the "https://www.tivdak.com/patient-stories/" page
    When the user hovers over the "Results" menu
    Then the "Overall Survival", "Objective Response", and "Understanding the Data" dropdown items are displayed

  Scenario: Hovering over "What to Expect" menu reveals dropdown items
    Given the user is on the "https://www.tivdak.com/patient-stories/" page
    When the user hovers over the "What to Expect" menu
    Then the "Infusion", "Your Care Team", and "Caring for Your Eyes" dropdown items are displayed

  Scenario: Hovering over "Skip to content" menu reveals dropdown items
    Given the user is on the "https://www.tivdak.com/patient-stories/" page
    When the user hovers over the "Skip to content" menu
    Then the "Important Facts", "Medication Guide", "Prescribing Information", and "US Healthcare Professionals" dropdown items are displayed

Feature: Popup Interactions on Tivdak Patient Stories Page

  Scenario: Clicking Indication Button Opens Popup
    Given the user is on the "https://www.tivdak.com/patient-stories/" page
    When the user clicks the "Indication" button
    Then a pop-up should appear with the title "Indication"
    And the popup content should include the text "Tivdak is indicated for"

  Scenario: Verifying Important Safety Information Popup Content
    Given the user is on the "https://www.tivdak.com/patient-stories/" page
    When the user clicks the "Important Safety Information" button
    Then a pop-up should appear with the title "Important Safety Information"
    And the popup content should include the text "Warning:"

  Scenario: Cancel Button Closes Popup
    Given the user is on the "https://www.tivdak.com/patient-stories/" page
    When the user clicks the "Indication" button
    And a pop-up appears with the title "Indication"
    When the user clicks the "Cancel" button
    Then the popup should be closed

  Scenario: Clicking OK Button on Confirmation Popup
    Given the user is on the "https://www.tivdak.com/patient-stories/" page
    When the user clicks the "Important Facts" link
    And a confirmation popup appears with the title "External Link"
    When the user clicks the "OK" button
    Then the user should be redirected to the "https://webfiles.pfizer.com/Tivdak_Important_Facts.pdf" page

  Scenario: Closing Popup Using Close Button
    Given the user is on the "https://www.tivdak.com/patient-stories/" page
    When the user clicks the "Indication" button
    And a pop-up appears with the title "Indication"
    When the user clicks the close button
    Then the popup should be closed