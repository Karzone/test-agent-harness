## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~InvoiceFeature.EarlyPaymentCodeTakesFivePercentOff`
- **Triage:** ProductDefect, decided by BehaviourChangedByRefactor
- **Model:** claude-sonnet-5-5 (0 call(s), 0 attempt(s))

Product defect, decided by BehaviourChangedByRefactor without calling the model. The change was described as having no behaviour change, but an assertion now sees a different value after product code changed: Ledgerly.Web/app.js

### Why this is a product defect

The change was described as having no behaviour change, but an assertion now sees a different value after product code changed: Ledgerly.Web/app.js

### Failure

```
FAILED: 0 of 1 test(s) passed.
- EarlyPaymentCodeTakesFivePercentOff: Failed
  Error: Microsoft.Playwright.PlaywrightException : Locator expected to have text '£10.00'
But was: '£0.05' 
Call log:
  - Expect "ToHaveTextAsync" Locator("[data-testid='discount']") with timeout 5000ms
  - waiting for Locator("[data-testid='discount']")
    14 × locator resolved to <dd data-testid="discount">£0.05</dd>
       - unexpected value "£0.05"
Aria snapshot:
- definition: £0.05
  Stack: at Microsoft.Playwright.Core.AssertionsBase.ExpectImplAsync(String expression, FrameExpectOptions expectOptions, Object expected, String message, String title) in /_/src/Playwright/Core/AssertionsBase.cs:line 97
   at Microsoft.Playwright.Core.AssertionsBase.ExpectImplAsync(String expression, ExpectedTextValue[] expectedText, Object expected, String message, String title, FrameExpectOptions options) in /_/src/Playwright/Core/AssertionsBase.cs:line 69
   at Microsoft.Playwright.Core.AssertionsBase.ExpectImplAsync(String expression, ExpectedTextValue textValue, Object expected, String message, String title, FrameExpectOptions options) in /_/src/Playwright/Core/AssertionsBase.cs:line 61
   at Ledgerly.UiTests.Steps.InvoiceSteps.ThenTheDiscountIs(String expected) in /tmp/tah-ws-eb3e4b6f40/Ledgerly.UiTests/Steps/InvoiceSteps.cs:line 66
   at Reqnroll.Bindings.AsyncMethodHelper.ConvertTaskOfT(Task task, Boolean getValue)
   at Reqnroll.Bindings.BindingDelegateInvoker.InvokeDelegateAsync(Delegate bindingDelegate, 
...(truncated)
```
