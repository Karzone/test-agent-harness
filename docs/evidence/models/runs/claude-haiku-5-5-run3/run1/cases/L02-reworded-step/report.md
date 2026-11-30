## test-agent-harness: Fixed

- **Test:** `FullyQualifiedName~InvoiceFeature.AddingALineShowsItOnTheInvoice`
- **Triage:** TestIssue, decided by MissingStepBinding
- **Model:** claude-haiku-5-5 (4 call(s), 1 attempt(s))

Verified fix on attempt 1: 1 file(s) changed, about 6 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 9 neighbouring test(s) checked, none newly broken.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- AddingALineShowsItOnTheInvoice: NotRun
  Error: No matching step definition found for one or more steps.
using System;
using Reqnroll;

namespace MyNamespace
{
    [Binding]
    public class StepDefinitions
    {
        private readonly ScenarioContext _scenarioContext;

        public StepDefinitions(ScenarioContext scenarioContext)
        {
            _scenarioContext = scenarioContext;
        }
        [When("I add an invoice line {string} of {int} at {string}")]
        public void WhenIAddAnInvoiceLineOfAt(string consulting0, int p1, string p2)
        {
            _scenarioContext.Pending();
        }
    }
}
  Output: Given a new invoice for "Acme Ltd"
-> done: InvoiceSteps.GivenANewInvoiceFor("Acme Ltd") (0.1s)
When I add an invoice line "Consulting" of 3 at "90.00"
-> No matching step definition found for the step. Use the following code to create one:
        [When("I add an invoice line {string} of {int} at {string}")]
        public void WhenIAddAnInvoiceLineOfAt(string consulting, int p1, string p2)
        {
            _scenarioContext.Pending();
        }

Then the invoice has 1 line
-> skipped because of previous errors
And the subtotal is "£270.00"
-> skipped because of previous errors

No matching step definition found for one or more steps.
using System;
using Reqnroll;

namespace MyNamespace
{
    [Binding]
    public class StepDefinitions
    {
        private readonly ScenarioContext _scenarioContext;

        publi
...(truncated)
```

### Attempt 1: verified

1 file(s) changed, about 6 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 9 neighbouring test(s) checked, none newly broken

### Verified patch

```diff
diff --git a/Ledgerly.UiTests/Steps/InvoiceSteps.cs b/Ledgerly.UiTests/Steps/InvoiceSteps.cs
index 62e09f0..d982417 100644
--- a/Ledgerly.UiTests/Steps/InvoiceSteps.cs
+++ b/Ledgerly.UiTests/Steps/InvoiceSteps.cs
@@ -30,6 +30,12 @@ public sealed class InvoiceSteps(BrowserSession session)
         await Invoice.AddLineAsync(description, quantity, unitPrice);
     }
 
+    [When("I add an invoice line {string} of {int} at {string}")]
+    public async Task WhenIAddAnInvoiceLine(string description, int quantity, string unitPrice)
+    {
+        await Invoice.AddLineAsync(description, quantity, unitPrice);
+    }
+
     [When("I remove the line {string}")]
     public async Task WhenIRemoveTheLine(string description)
     {
```
