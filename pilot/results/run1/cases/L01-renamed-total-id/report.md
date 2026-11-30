## test-agent-harness: Fixed

- **Test:** `FullyQualifiedName~InvoiceFeature.TheTotalIncludesVAT`
- **Triage:** TestIssue, decided by LocatorTimeoutAfterMarkupChange
- **Model:** claude-sonnet-5-5 (3 call(s), 1 attempt(s))

Verified fix on attempt 1: 1 file(s) changed, about 2 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 9 neighbouring test(s) checked, none newly broken.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- TheTotalIncludesVAT: Failed
  Error: System.TimeoutException : Timeout 5000ms exceeded.
Call log:
  - waiting for Locator("[data-testid='invoice-total']")
Data:
  playwright.errorDetails: <null>
  playwright.log: System.String[]
  Stack: at Microsoft.Playwright.Transport.Connection.InnerSendMessageToServerAsync[T](ChannelOwner object, String method, Dictionary`2 dictionary, Boolean keepNulls, Nullable`1 timeout) in /_/src/Playwright/Transport/Connection.cs:line 230
   at Microsoft.Playwright.Transport.Connection.WrapApiCallAsync[T](Func`1 action, Boolean isInternal, String title) in /_/src/Playwright/Transport/Connection.cs:line 539
   at Microsoft.Playwright.Core.Frame.InnerTextAsync(String selector, FrameInnerTextOptions options) in /_/src/Playwright/Core/Frame.cs:line 435
   at Ledgerly.UiTests.Steps.InvoiceSteps.ThenTheTotalIs(String expected) in /tmp/tah-ws-317b66b547/Ledgerly.UiTests/Steps/InvoiceSteps.cs:line 79
   at Reqnroll.Bindings.AsyncMethodHelper.ConvertTaskOfT(Task task, Boolean getValue)
   at Reqnroll.Bindings.BindingDelegateInvoker.InvokeDelegateAsync(Delegate bindingDelegate, Object[] invokeArgs, ExecutionContextHolder executionContext)
   at Reqnroll.Bindings.BindingInvoker.InvokeBindingAsync(IBinding binding, IContextManager contextManager, Object[] arguments, ITestTracer testTracer, DurationHolder durationHolder)
   at Reqnroll.Infrastructure.TestExecutionEngine.ExecuteStepMatchAsync(Bindin...
  Output: Given a new invoic
...(truncated)
```

### Attempt 1: verified

1 file(s) changed, about 2 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 9 neighbouring test(s) checked, none newly broken

### Verified patch

```diff
diff --git a/Ledgerly.UiTests/Pages/InvoicePage.cs b/Ledgerly.UiTests/Pages/InvoicePage.cs
index 114cdab..f8db1ff 100644
--- a/Ledgerly.UiTests/Pages/InvoicePage.cs
+++ b/Ledgerly.UiTests/Pages/InvoicePage.cs
@@ -50,7 +50,7 @@ public sealed class InvoicePage(IPage page)
     public ILocator Discount => page.Locator("[data-testid='discount']");
     public ILocator Vat => page.Locator("[data-testid='vat']");
 
-    public ILocator InvoiceTotal => page.Locator("[data-testid='invoice-total']");
+    public ILocator InvoiceTotal => page.Locator("[data-testid='grand-total']");
 
     // ── Sending ──────────────────────────────────────────────────────────
```
