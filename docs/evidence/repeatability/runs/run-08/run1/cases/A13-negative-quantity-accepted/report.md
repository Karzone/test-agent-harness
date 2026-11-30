## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~ValidationTests.NegativeQuantityIsRejected`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (3 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("Expected: 7000") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs, Ledgerly.ApiTests/PaymentTests.cs. This was a test issue. The test's copy of the API contract was out of date.  PR #430 intentionally renamed `AmountDuePence` to `BalanceDuePence` in `InvoiceResponse`. The test client's `InvoiceDto` in `LedgerlyClient.cs` still used the old name. The JSON field no longer matched, so `AmountDuePence` deserialised to its default of 0. That is why the test saw 0 instead of 7000.  I made these changes ...

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

Verdict: product defect. I made no edits and did not run the test.

**What happened.** `NegativeQuantityIsRejected` posts a line with quantity -2 to an ordinary invoice and expects 400 BadRequest. It now gets 200 OK. PR #448 changed the check in `Ledgerly.Api/InvoiceApi.cs` from `Quantity <= 0` to `Quantity == 0`, so negative quantities are accepted.

**Why I did not change the test.**
- The PR says negative quantities are for credit notes. But the `/invoices/{id}/lines` endpoint has no notion of a credit note. A search for "credit" finds only a comment in the product and a line description in a test. Nothing in the request or the invoice distinguishes a credit note from an invoice.
- The relaxed check therefore applies to every invoice. A normal invoice can now take a negative-quantity line, which gives it a negative net and can pull the total below zero. The payment logic assumes a positive amount due.
- The test describes the current rule for invoices, and the PR does not make that rule obsolete. The only way to make the test pass would be to flip its expected status code. That is exactly the kind of edit I'm not allowed to make, and it would hide the regression.
- `ZeroQuantityIsRejected` and `NegativePriceIsRejected` still match the product, so this is not a general contract rename like the earlier `AmountDuePence` case.

**Suggested fix.** Keep rejecting `Quantity <= 0` on invoices. Allow negative quantities only once a credit-note type exists, for example through a document-type flag on the invoice. A test for credit-note lines can then be added alongside that. If the team really does want negative quantities on plain invoices, that is a product decision. This test would then need to be rewritten as part of that decision.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NegativeQuantityIsRejected: Failed
  Error: Expected: BadRequest
  But was:  OK
  Stack: at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-da4f866ed3/Ledgerly.ApiTests/ValidationTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-da4f866ed3/Ledgerly.ApiTests/ValidationTests.cs:line 14
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
