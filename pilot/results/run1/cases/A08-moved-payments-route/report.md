## test-agent-harness: Fixed

- **Test:** `FullyQualifiedName~PaymentTests.PayingInFullMarksTheInvoicePaid`
- **Triage:** TestIssue, decided by NotFoundAfterRouteChange
- **Model:** claude-sonnet-5-5 (3 call(s), 1 attempt(s))

Verified fix on attempt 1: 1 file(s) changed, about 2 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 22 neighbouring test(s) checked, none newly broken.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- PayingInFullMarksTheInvoicePaid: Failed
  Error: System.Net.Http.HttpRequestException : Response status code does not indicate success: 404 (Not Found).
  Stack: at System.Net.Http.HttpResponseMessage.EnsureSuccessStatusCode()
   at Ledgerly.ApiTests.LedgerlyClient.Read[T](HttpResponseMessage response) in /tmp/tah-ws-e25afdb500/Ledgerly.ApiTests/LedgerlyClient.cs:line 96
   at Ledgerly.ApiTests.LedgerlyClient.PayAsync(String invoiceId, Int32 amountPence) in /tmp/tah-ws-e25afdb500/Ledgerly.ApiTests/LedgerlyClient.cs:line 81
   at Ledgerly.ApiTests.PaymentTests.PayingInFullMarksTheInvoicePaid() in /tmp/tah-ws-e25afdb500/Ledgerly.ApiTests/PaymentTests.cs:line 29
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)
   at System.Threading.Executio...
```

### Attempt 1: verified

1 file(s) changed, about 2 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 22 neighbouring test(s) checked, none newly broken

### Verified patch

```diff
diff --git a/Ledgerly.ApiTests/LedgerlyClient.cs b/Ledgerly.ApiTests/LedgerlyClient.cs
index 7b85f4b..5a7ea51 100644
--- a/Ledgerly.ApiTests/LedgerlyClient.cs
+++ b/Ledgerly.ApiTests/LedgerlyClient.cs
@@ -75,7 +75,7 @@ public sealed class LedgerlyClient(HttpClient http)
     // ── Payments ─────────────────────────────────────────────────────────
 
     public Task<HttpResponseMessage> PostPaymentAsync(string invoiceId, int amountPence) =>
-        http.PostAsJsonAsync($"/invoices/{invoiceId}/payments", new { amountPence });
+        http.PostAsJsonAsync($"/invoices/{invoiceId}/settlements", new { amountPence });
 
     public async Task<InvoiceDto> PayAsync(string invoiceId, int amountPence) =>
         await Read<InvoiceDto>(await PostPaymentAsync(invoiceId, amountPence));
```
