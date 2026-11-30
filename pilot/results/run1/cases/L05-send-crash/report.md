## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~SendingFeature.SendingAnInvoiceShowsAConfirmation`
- **Triage:** ProductDefect, decided by BrowserScriptError
- **Model:** claude-sonnet-5-5 (0 call(s), 0 attempt(s))

Product defect, decided by BrowserScriptError without calling the model. The application threw a script error during the test: pageerror: Uncaught TypeError: Cannot read properties of undefined (reading 'name')

### Why this is a product defect

The application threw a script error during the test: pageerror: Uncaught TypeError: Cannot read properties of undefined (reading 'name')

### Failure

```
FAILED: 0 of 1 test(s) passed.
- SendingAnInvoiceShowsAConfirmation: Failed
  Error: Microsoft.Playwright.PlaywrightException : Locator expected to have text 'Invoice INV-0001 sent to Acme Ltd'
But was: '' 
Call log:
  - Expect "ToHaveTextAsync" Locator("[data-testid='confirmation']") with timeout 5000ms
  - waiting for Locator("[data-testid='confirmation']")
    14 × locator resolved to <p hidden="" data-testid="confirmation"></p>
       - unexpected value ""
Aria snapshot:
- heading "Ledgerly" [level=1]
- heading "New invoice" [level=2]
- paragraph:
  - text: Customer
  - combobox "Customer":
    - option "Acme Ltd" [selected]
    - option "Bolt & Co"
- paragraph: "Issued: 1 Dec 2026. Due: 31 Dec 2026"
- group "Add a line":
  - text: Add a line Description
  - textbox "Description"
  - text: Quantity
  - spinbutton "Quantity": "1"
  - text: Unit price (£)
  - spinbutton "Unit price (£)"
  - button "Add line"
- table:
  - rowgroup:
    - row "Description Qty Unit Net":
      - columnheader "Description"
      - columnheader "Qty"
      - columnheader "Unit"
      - columnheader "Net"
      - columnheader
  - rowgroup:
    - row "Design work 1 £150.00 £150.00 Remove Design work":
      - cell "Design work"
      - cell "1"
      - cell "£150.00"
      - cell "£150.00"
      - cell "Remove Design work":
        - button "Remove Design work"
- paragraph:
  - text: Discount code
  - textbox "Discount code"
  - button "Apply"
- term: Subtotal
- definition: £150.00
- term: Discoun
...(truncated)
```
