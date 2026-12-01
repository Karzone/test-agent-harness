## test-agent-harness: Fixed

- **Test:** `FullyQualifiedName~InvoiceFeature.AddingALineShowsItOnTheInvoice`
- **Triage:** TestIssue, decided by LocatorTimeoutAfterMarkupChange
- **Model:** claude-sonnet-5-5 (3 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("System.TimeoutException : Timeout 5000ms exceeded.") was fixed and verified by changing Ledgerly.UiTests/Pages/InvoicePage.cs. This was a test issue. The test passes now.  PR #412 renamed the `data-testid` on the total element from `invoice-total` to `grand-total`, in both `index.html` and `app.js`. The rename was intended. The page object `Ledgerly.UiTests/Pages/InvoicePage.cs` still used the old selector `[data-testid='invoice-total']`. Playwright waited 5 seconds for an element that no longer exists and timed out.  I c...

Verified fix on attempt 1: 1 file(s) changed, about 2 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 9 neighbouring test(s) checked, none newly broken.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- AddingALineShowsItOnTheInvoice: Failed
  Error: System.TimeoutException : Timeout 5000ms exceeded.
Call log:
  - waiting for GetByRole(AriaRole.Button, new() { Name = "Add line" })
Data:
  playwright.errorDetails: <null>
  playwright.log: System.String[]
  Stack: at Microsoft.Playwright.Transport.Connection.InnerSendMessageToServerAsync[T](ChannelOwner object, String method, Dictionary`2 dictionary, Boolean keepNulls, Nullable`1 timeout) in /_/src/Playwright/Transport/Connection.cs:line 230
   at Microsoft.Playwright.Transport.Connection.WrapApiCallAsync[T](Func`1 action, Boolean isInternal, String title) in /_/src/Playwright/Transport/Connection.cs:line 539
   at Ledgerly.UiTests.Pages.InvoicePage.AddLineAsync(String description, Int32 quantity, String unitPrice) in /tmp/tah-ws-b00cf3d036/Ledgerly.UiTests/Pages/InvoicePage.cs:line 29
   at Ledgerly.UiTests.Steps.InvoiceSteps.WhenIAddALine(String description, Int32 quantity, String unitPrice) in /tmp/tah-ws-b00cf3d036/Ledgerly.UiTests/Steps/InvoiceSteps.cs:line 30
   at Reqnroll.Bindings.AsyncMethodHelper.ConvertTaskOfT(Task task, Boolean getValue)
   at Reqnroll.Bindings.BindingDelegateInvoker.InvokeDelegateAsync(Delegate bindingDelegate, Object[] invokeArgs, ExecutionContextHolder executionContext)
   at Reqnroll.Bindings.BindingInvoker.InvokeBindingAsync(IBinding binding, IContextManager contextManager, Object[] arguments, ITestTracer testTracer, DurationHolder durationHolder)
   at R...
  
...(truncated)
```

### Attempt 1: verified

1 file(s) changed, about 2 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 9 neighbouring test(s) checked, none newly broken

### Verified patch

```diff
diff --git a/Ledgerly.UiTests/Pages/InvoicePage.cs b/Ledgerly.UiTests/Pages/InvoicePage.cs
index 114cdab..e412c1c 100644
--- a/Ledgerly.UiTests/Pages/InvoicePage.cs
+++ b/Ledgerly.UiTests/Pages/InvoicePage.cs
@@ -18,7 +18,7 @@ public sealed class InvoicePage(IPage page)
     public ILocator LineDescription => page.Locator("[data-testid='line-description']");
     public ILocator LineQuantity => page.Locator("[data-testid='line-quantity']");
     public ILocator LinePrice => page.Locator("[data-testid='line-price']");
-    public ILocator AddLineButton => page.GetByRole(AriaRole.Button, new() { Name = "Add line" });
+    public ILocator AddLineButton => page.GetByRole(AriaRole.Button, new() { Name = "Add to invoice" });
     public ILocator LineRows => page.Locator("[data-testid='lines'] tr");
 
     public async Task AddLineAsync(string description, int quantity, string unitPrice)
```
