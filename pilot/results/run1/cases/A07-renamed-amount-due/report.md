## test-agent-harness: Fixed

- **Test:** `FullyQualifiedName~PaymentTests.PartPaymentReducesTheAmountDue`
- **Triage:** Unknown, decided by none
- **Model:** claude-sonnet-5-5 (5 call(s), 1 attempt(s))

Verified fix on attempt 1: 2 file(s) changed, about 6 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 22 neighbouring test(s) checked, none newly broken.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- PartPaymentReducesTheAmountDue: Failed
  Error: Expected: 7000
  But was:  0
  Stack: at Ledgerly.ApiTests.PaymentTests.PartPaymentReducesTheAmountDue() in /tmp/tah-ws-93b8a3fd6c/Ledgerly.ApiTests/PaymentTests.cs:line 22
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.PaymentTests.PartPaymentReducesTheAmountDue() in /tmp/tah-ws-93b8a3fd6c/Ledgerly.ApiTests/PaymentTests.cs:line 22
```

### Attempt 1: verified

2 file(s) changed, about 6 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 22 neighbouring test(s) checked, none newly broken

### Verified patch

```diff
diff --git a/Ledgerly.ApiTests/LedgerlyClient.cs b/Ledgerly.ApiTests/LedgerlyClient.cs
index 7b85f4b..5f175cb 100644
--- a/Ledgerly.ApiTests/LedgerlyClient.cs
+++ b/Ledgerly.ApiTests/LedgerlyClient.cs
@@ -17,7 +17,7 @@ public sealed record InvoiceDto(
     int DiscountPence,
     int VatPence,
     int TotalPence,
-    int AmountDuePence,
+    int BalanceDuePence,
     DateOnly IssueDate,
     DateOnly DueDate);
 
diff --git a/Ledgerly.ApiTests/PaymentTests.cs b/Ledgerly.ApiTests/PaymentTests.cs
index f024708..57865cb 100644
--- a/Ledgerly.ApiTests/PaymentTests.cs
+++ b/Ledgerly.ApiTests/PaymentTests.cs
@@ -19,7 +19,7 @@ public sealed class PaymentTests : ApiTestBase
         var invoice = await IssuedInvoiceAsync();
         invoice = await Ledgerly.PayAsync(invoice.Id, 5000);
 
-        Assert.That(invoice.AmountDuePence, Is.EqualTo(7000));
+        Assert.That(invoice.BalanceDuePence, Is.EqualTo(7000));
     }
 
     [Test]
@@ -28,7 +28,7 @@ public sealed class PaymentTests : ApiTestBase
         var invoice = await IssuedInvoiceAsync();
         invoice = await Ledgerly.PayAsync(invoice.Id, 12000);
 
-        Assert.That(invoice.AmountDuePence, Is.EqualTo(0));
+        Assert.That(invoice.BalanceDuePence, Is.EqualTo(0));
         Assert.That(invoice.Status, Is.EqualTo("Paid"));
     }
```
