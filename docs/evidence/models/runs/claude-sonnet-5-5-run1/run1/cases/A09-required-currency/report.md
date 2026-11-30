## test-agent-harness: Fixed

- **Test:** `FullyQualifiedName~InvoiceTests.NewInvoiceStartsAsADraft`
- **Triage:** Unknown, decided by none
- **Model:** claude-sonnet-5-5 (5 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("System.Net.Http.HttpRequestException : Response status code does not indicate success: 404 (Not Found).") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs. The test was calling a route that PR #433 renamed on purpose, so this is a test issue.  PR #433 moved `POST /invoices/{id}/payments` to `/invoices/{id}/settlements`. The test client, `LedgerlyClient.PostPaymentAsync`, still posted to `/payments`, which is why it got the 404. The handler logic is unchanged, so I found no product defect.  I changed the route in `Ledgerly.ApiTests/LedgerlyClient.cs` ...

Verified fix on attempt 1: 1 file(s) changed, about 2 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 22 neighbouring test(s) checked, none newly broken.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NewInvoiceStartsAsADraft: Failed
  Error: System.Net.Http.HttpRequestException : Response status code does not indicate success: 400 (Bad Request).
  Stack: at System.Net.Http.HttpResponseMessage.EnsureSuccessStatusCode()
   at Ledgerly.ApiTests.LedgerlyClient.Read[T](HttpResponseMessage response) in /tmp/tah-ws-04e3a9805c/Ledgerly.ApiTests/LedgerlyClient.cs:line 96
   at Ledgerly.ApiTests.LedgerlyClient.CreateInvoiceAsync(String customerId) in /tmp/tah-ws-04e3a9805c/Ledgerly.ApiTests/LedgerlyClient.cs:line 44
   at Ledgerly.ApiTests.InvoiceTests.NewInvoiceStartsAsADraft() in /tmp/tah-ws-04e3a9805c/Ledgerly.ApiTests/InvoiceTests.cs:line 11
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)
   at System.Threading.ExecutionContext.RunInt...
```

### Attempt 1: verified

1 file(s) changed, about 2 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 22 neighbouring test(s) checked, none newly broken

### Verified patch

```diff
diff --git a/Ledgerly.ApiTests/LedgerlyClient.cs b/Ledgerly.ApiTests/LedgerlyClient.cs
index 7b85f4b..ad09f0f 100644
--- a/Ledgerly.ApiTests/LedgerlyClient.cs
+++ b/Ledgerly.ApiTests/LedgerlyClient.cs
@@ -36,7 +36,7 @@ public sealed class LedgerlyClient(HttpClient http)
     // ── Invoices ─────────────────────────────────────────────────────────
 
     public Task<HttpResponseMessage> PostInvoiceAsync(string customerId) =>
-        http.PostAsJsonAsync("/invoices", new { customerId, issueDate = IssueDate });
+        http.PostAsJsonAsync("/invoices", new { customerId, issueDate = IssueDate, currency = "GBP" });
 
     public async Task<InvoiceDto> CreateInvoiceAsync(string customerId = "acme")
     {
```
