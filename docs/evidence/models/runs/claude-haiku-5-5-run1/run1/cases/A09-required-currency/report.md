## test-agent-harness: Fixed

- **Test:** `FullyQualifiedName~InvoiceTests.NewInvoiceStartsAsADraft`
- **Triage:** Unknown, decided by none
- **Model:** claude-haiku-5-5 (5 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("System.Net.Http.HttpRequestException : Response status code does not indicate success: 404 (Not Found).") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs. The test was failing because the test client still called the old route, so this is a test issue.  PR #433 renamed `POST /invoices/{id}/payments` to `/invoices/{id}/settlements` on purpose. `LedgerlyClient.PostPaymentAsync` still posted to `/payments`, so the API returned 404 before any payment logic ran. I changed that one route string to `/settlements`. The client method, its name, and the test'...

Verified fix on attempt 1: 1 file(s) changed, about 8 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 22 neighbouring test(s) checked, none newly broken.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NewInvoiceStartsAsADraft: Failed
  Error: System.Net.Http.HttpRequestException : Response status code does not indicate success: 400 (Bad Request).
  Stack: at System.Net.Http.HttpResponseMessage.EnsureSuccessStatusCode()
   at Ledgerly.ApiTests.LedgerlyClient.Read[T](HttpResponseMessage response) in /tmp/tah-ws-dd89c0fd0c/Ledgerly.ApiTests/LedgerlyClient.cs:line 96
   at Ledgerly.ApiTests.LedgerlyClient.CreateInvoiceAsync(String customerId) in /tmp/tah-ws-dd89c0fd0c/Ledgerly.ApiTests/LedgerlyClient.cs:line 44
   at Ledgerly.ApiTests.InvoiceTests.NewInvoiceStartsAsADraft() in /tmp/tah-ws-dd89c0fd0c/Ledgerly.ApiTests/InvoiceTests.cs:line 11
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

1 file(s) changed, about 8 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 22 neighbouring test(s) checked, none newly broken

### Verified patch

```diff
diff --git a/Ledgerly.ApiTests/LedgerlyClient.cs b/Ledgerly.ApiTests/LedgerlyClient.cs
index 7b85f4b..dcd900d 100644
--- a/Ledgerly.ApiTests/LedgerlyClient.cs
+++ b/Ledgerly.ApiTests/LedgerlyClient.cs
@@ -35,12 +35,12 @@ public sealed class LedgerlyClient(HttpClient http)
 
     // ── Invoices ─────────────────────────────────────────────────────────
 
-    public Task<HttpResponseMessage> PostInvoiceAsync(string customerId) =>
-        http.PostAsJsonAsync("/invoices", new { customerId, issueDate = IssueDate });
+    public Task<HttpResponseMessage> PostInvoiceAsync(string customerId, string? currency = "GBP") =>
+        http.PostAsJsonAsync("/invoices", new { customerId, issueDate = IssueDate, currency });
 
-    public async Task<InvoiceDto> CreateInvoiceAsync(string customerId = "acme")
+    public async Task<InvoiceDto> CreateInvoiceAsync(string customerId = "acme", string? currency = "GBP")
     {
-        var response = await PostInvoiceAsync(customerId);
+        var response = await PostInvoiceAsync(customerId, currency);
         return await Read<InvoiceDto>(response);
     }
```
