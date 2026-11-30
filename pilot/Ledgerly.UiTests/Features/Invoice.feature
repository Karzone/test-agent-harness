Feature: Invoice

  Background:
    Given a new invoice for "Acme Ltd"

  Scenario: Adding a line shows it on the invoice
    When I add a line "Consulting" of 3 at "90.00"
    Then the invoice has 1 line
    And the subtotal is "£270.00"

  Scenario: The total includes VAT
    When I add a line "Licence" of 2 at "50.00"
    Then the VAT is "£20.00"
    And the total is "£120.00"

  Scenario: Removing a line updates the total
    When I add a line "Licence" of 2 at "50.00"
    And I add a line "Travel" of 1 at "45.00"
    And I remove the line "Travel"
    Then the invoice has 1 line
    And the total is "£120.00"

  Scenario: Early payment code takes five percent off
    When I add a line "Support plan" of 1 at "200.00"
    And I apply the discount code "EARLY5"
    Then the discount is "£10.00"
    And the total is "£228.00"

  Scenario: Unknown discount code shows an error
    When I add a line "Support plan" of 1 at "200.00"
    And I apply the discount code "FREESTUFF"
    Then I see the discount error "Unknown discount code"
    And the discount is "£0.00"
