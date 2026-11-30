## test-agent-harness: Fixed

- **Test:** `FullyQualifiedName~InvoiceTests.NewInvoiceStartsAsADraft`
- **Triage:** Unknown, decided by none
- **Model:** claude-haiku-5-5 (6 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("System.Net.Http.HttpRequestException : Response status code does not indicate success: 404 (Not Found).") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs. The test was failing because of a stale route in the test client, not a product bug.  PR #433 renamed `POST /invoices/{id}/payments` to `POST /invoices/{id}/settlements`. The API now only maps the `/settlements` route, and `LedgerlyClient.PostPaymentAsync` still posted to `/payments`, so the server returned 404. I changed that one route string in `Ledgerly.ApiTests/LedgerlyClient.cs` to `/settleme...

Verified fix on attempt 1: 1 file(s) changed, about 4 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 22 neighbouring test(s) checked, none newly broken.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NewInvoiceStartsAsADraft: Failed
  Error: System.Net.Http.HttpRequestException : Response status code does not indicate success: 400 (Bad Request).
  Stack: at System.Net.Http.HttpResponseMessage.EnsureSuccessStatusCode()
   at Ledgerly.ApiTests.LedgerlyClient.Read[T](HttpResponseMessage response) in /tmp/tah-ws-8e6b33d779/Ledgerly.ApiTests/LedgerlyClient.cs:line 96
   at Ledgerly.ApiTests.LedgerlyClient.CreateInvoiceAsync(String customerId) in /tmp/tah-ws-8e6b33d779/Ledgerly.ApiTests/LedgerlyClient.cs:line 44
   at Ledgerly.ApiTests.InvoiceTests.NewInvoiceStartsAsADraft() in /tmp/tah-ws-8e6b33d779/Ledgerly.ApiTests/InvoiceTests.cs:line 11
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

1 file(s) changed, about 4 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 22 neighbouring test(s) checked, none newly broken

### Verified patch

```diff
diff --git a/Ledgerly.ApiTests/LedgerlyClient.cs b/Ledgerly.ApiTests/LedgerlyClient.cs
index 7b85f4b..279c268 100644
--- a/Ledgerly.ApiTests/LedgerlyClient.cs
+++ b/Ledgerly.ApiTests/LedgerlyClient.cs
@@ -35,8 +35,8 @@ public sealed class LedgerlyClient(HttpClient http)
 
     // ── Invoices ─────────────────────────────────────────────────────────
 
-    public Task<HttpResponseMessage> PostInvoiceAsync(string customerId) =>
-        http.PostAsJsonAsync("/invoices", new { customerId, issueDate = IssueDate });
+    public Task<HttpResponseMessage> PostInvoiceAsync(string customerId, string currency = "GBP") =>
+        http.PostAsJsonAsync("/invoices", new { customerId, issueDate = IssueDate, currency });
 
     public async Task<InvoiceDto> CreateInvoiceAsync(string customerId = "acme")
     {
```
