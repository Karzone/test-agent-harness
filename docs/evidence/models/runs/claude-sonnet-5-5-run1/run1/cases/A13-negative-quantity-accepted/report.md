## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~ValidationTests.NegativeQuantityIsRejected`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (3 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("Expected: 7000") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs, Ledgerly.ApiTests/PaymentTests.cs. This was a test issue, and the test now passes.  PR #430 renamed `AmountDuePence` to `BalanceDuePence` in the API's `InvoiceResponse`, and the PR describes that as intended. The test client's `InvoiceDto` in `LedgerlyClient.cs` still had `AmountDuePence`. The JSON field no longer matched, so the value deserialised to the default of 0. That is why the assertion saw 0 instead of 7000.  I made two ed...

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

**Finding: the product now accepts negative quantities on ordinary invoices, and the test is right to reject them. I made no edits.**

- **The change:** PR #448 changed the `POST /invoices/{id}/lines` check from `Quantity <= 0` to `Quantity == 0`. A line with quantity -2 now returns 200 instead of 400, which is exactly what the failure shows.
- **No credit notes yet:** The PR says it is groundwork for credit notes, but nothing in the codebase models them. There is no credit-note type, endpoint or flag. This endpoint only handles regular invoices, and the change opens it to negative quantities for everyone.
- **Effect on invoices:** A negative-quantity line produces a negative `NetPence`. That reduces the subtotal and total, and it can make the invoice total negative. The payment logic computes `due = Total - Paid` and requires `AmountPence` between 1 and `due`, so a negative total would break payments.
- **Why I can't fix the test:** The test posts quantity -2 and expects `BadRequest`. Making it pass would mean changing that expected value to `OK`, which the rules forbid. It would also remove a guard that is still valid for invoices. The other validation tests, `ZeroQuantityIsRejected` and `NegativePriceIsRejected`, are unaffected.
- **What should happen:** Either restore the `<= 0` check until credit notes exist, or add a credit-note type and allow negative quantities only there. In the second case the invoice-level test would then be correct as it stands, and a new credit-note test would cover the new behaviour.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NegativeQuantityIsRejected: Failed
  Error: Expected: BadRequest
  But was:  OK
  Stack: at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-07c0b5e9d8/Ledgerly.ApiTests/ValidationTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-07c0b5e9d8/Ledgerly.ApiTests/ValidationTests.cs:line 14
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
