## test-agent-harness: Fixed

- **Test:** `FullyQualifiedName~InvoiceFeature.RemovingALineUpdatesTheTotal`
- **Triage:** Unknown, decided by none
- **Model:** claude-sonnet-5-5 (3 call(s), 1 attempt(s))

Verified fix on attempt 1: 1 file(s) changed, about 5 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 9 neighbouring test(s) checked, none newly broken.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- RemovingALineUpdatesTheTotal: Failed
  Error: Expected string length 7 but was 5. Strings differ at index 1.
  Expected: "£120.00"
  But was:  "£0.00"
  ------------^
  Stack: at Ledgerly.UiTests.Steps.InvoiceSteps.ThenTheTotalIs(String expected) in /tmp/tah-ws-bdef4a5dc4/Ledgerly.UiTests/Steps/InvoiceSteps.cs:line 80
   at Reqnroll.Bindings.AsyncMethodHelper.ConvertTaskOfT(Task task, Boolean getValue)
   at Reqnroll.Bindings.BindingDelegateInvoker.InvokeDelegateAsync(Delegate bindingDelegate, Object[] invokeArgs, ExecutionContextHolder executionContext)
   at Reqnroll.Bindings.BindingInvoker.InvokeBindingAsync(IBinding binding, IContextManager contextManager, Object[] arguments, ITestTracer testTracer, DurationHolder durationHolder)
   at Reqnroll.Infrastructure.TestExecutionEngine.ExecuteStepMatchAsync(BindingMatch match, Object[] arguments, DurationHolder durationHolder)
   at Reqnroll.Infrastructure.TestExecutionEngine.ExecuteStepAsync(IContextManager contextManager, StepInstance stepInstance)
   at Reqnroll.Infrastructure.TestExecutionEngine.OnAfterLastStepAsync()
   at Reqnroll.TestRunner.CollectScenarioErrorsAsync()
   at Ledgerly.UiTests.Features.InvoiceFeature.ScenarioCleanupAsync()
   at Ledgerly.UiTests.Features.InvoiceFeature.RemovingALineUpdatesTheTotal() in /tmp/tah-ws-bdef4a5dc4/Ledgerly.UiTests/Features/Invoice.feature:line 21
   at NU...
  Output: Given a new invoice for "Acme Ltd"
-> done: InvoiceSteps.GivenANewInvoiceFor("Ac
...(truncated)
```

### Attempt 1: verified

1 file(s) changed, about 5 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 9 neighbouring test(s) checked, none newly broken

### Verified patch

```diff
diff --git a/Ledgerly.UiTests/Steps/InvoiceSteps.cs b/Ledgerly.UiTests/Steps/InvoiceSteps.cs
index 62e09f0..9613910 100644
--- a/Ledgerly.UiTests/Steps/InvoiceSteps.cs
+++ b/Ledgerly.UiTests/Steps/InvoiceSteps.cs
@@ -75,9 +75,8 @@ public sealed class InvoiceSteps(BrowserSession session)
     [Then("the total is {string}")]
     public async Task ThenTheTotalIs(string expected)
     {
-        // Reads the total once, straight away. Fine while totals update synchronously.
-        var actual = await Invoice.InvoiceTotal.InnerTextAsync();
-        Assert.That(actual, Is.EqualTo(expected));
+        // Totals render asynchronously (priced by the tax service), so wait for the expected text.
+        await Expect(Invoice.InvoiceTotal).ToHaveTextAsync(expected);
     }
 
     [Then("I see the discount error {string}")]
```
