## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~ValidationTests.NegativeQuantityIsRejected`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("Expected: 7000") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs, Ledgerly.ApiTests/PaymentTests.cs. This was a test issue. The test passes again.  PR #430 renamed `AmountDuePence` to `BalanceDuePence` in the API's `InvoiceResponse`, and the PR says this was intended. The test client's `InvoiceDto` in `LedgerlyClient.cs` still used the old name. The JSON field no longer matched, so `AmountDuePence` deserialized to its default of 0. That is why the test saw 0 instead of 7000.  I changed three line...

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect, and I changed nothing.

**What happened:** PR #448 changed the add-line check in `Ledgerly.Api/InvoiceApi.cs`. It used to reject any quantity `<= 0`. Now it rejects only `== 0`. `NegativeQuantityIsRejected` posts a line with quantity -2 and expects `400 BadRequest`. It now gets `200 OK`.

**Why I don't treat this as a stale test:**
- The PR says negative quantities are for *credit notes*. The API has no credit-note concept yet. The `/invoices/{id}/lines` endpoint handles ordinary invoices only, and the new check accepts negative quantities on any of them.
- A negative line on an ordinary invoice reduces the subtotal and total. Payment validation (`due = Total - Paid`) and finalising don't guard against that.
- The old rule, "a line must be for at least one unit", is still the right rule for ordinary invoices. The PR describes the new behaviour as "groundwork" for credit notes, so nothing yet makes it intended for invoices.
- The only way to make this test pass is to change its expected status from `BadRequest` to `OK`. That rewrites an assertion's expected value, which I'm not allowed to do. It would also hide a validation regression.
- `ZeroQuantityIsRejected` and `NegativePriceIsRejected` are unaffected and still reflect the intended rules.

**Suggested fix for the product owners:** Restore `Quantity <= 0` for ordinary invoices. Allow negative quantities only once a credit-note document type exists and the request is for one. Add credit-note tests at that point.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NegativeQuantityIsRejected: Failed
  Error: Expected: BadRequest
  But was:  OK
  Stack: at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-b8fedf9b5f/Ledgerly.ApiTests/ValidationTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-b8fedf9b5f/Ledgerly.ApiTests/ValidationTests.cs:line 14
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
