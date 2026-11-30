Feature: Sending

  Background:
    Given a new invoice for "Acme Ltd"

  Scenario: Sending an invoice shows a confirmation
    When I add a line "Design work" of 1 at "150.00"
    And I send the invoice
    Then I see the confirmation "Invoice INV-0001 sent to Acme Ltd"

  Scenario: A sent invoice cannot be changed
    When I add a line "Design work" of 1 at "150.00"
    And I send the invoice
    Then no more lines can be added

  Scenario: An empty invoice cannot be sent
    Then the invoice cannot be sent yet

  Scenario: Due date follows the customer's payment terms
    When I choose the customer "Bolt & Co"
    Then the due date is "15 Dec 2026"
