## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~ValidationTests.NegativeQuantityIsRejected`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (3 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("Expected: 7000") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs, Ledgerly.ApiTests/PaymentTests.cs. This was a test issue, and the test now passes.  PR #430 intentionally renamed `amountDuePence` to `balanceDuePence` in the invoice response. The test's `InvoiceDto` in `LedgerlyClient.cs` still declared `AmountDuePence`. The JSON field no longer matched, so it deserialised to the default value of 0. That is why the test reported 0 instead of 7000.  I made three edits, all in test code: - **`Ledge...

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

I changed nothing. This is a conflict between the PR and the test, and I can't resolve it with a legitimate test-only edit.

**What happened**
- PR #448 changed the line validation in `InvoiceApi.cs` from `Quantity <= 0` to `Quantity == 0`. `POST /invoices/{id}/lines` now accepts negative quantities.
- `NegativeQuantityIsRejected` posts a quantity of -2 to an ordinary invoice and expects `BadRequest`. It now gets `OK`.
- `ZeroQuantityIsRejected` and `NegativePriceIsRejected` still match the product's behaviour.

**Why I didn't edit the test**
- The only way to make this test pass is to flip its expected status from `BadRequest` to `OK`, or to delete it. Both are forbidden: rewriting an expected value and removing an assertion.
- The product change also looks premature. The PR describes "groundwork for credit notes", but the code has no credit-note concept. `Invoice` has no type, and the `/lines` endpoint has no credit-note check.
- The relaxed rule therefore applies to every regular invoice. A regular invoice can now get negative line totals, and payment handling (`Totals(invoice).Total - PaidPence`) assumes a non-negative total.
- Negative quantities should be accepted only for credit notes, once a credit-note type exists. The test's expectation for a regular invoice is correct as written.

**Recommended fix (product side)**
- Keep rejecting `Quantity <= 0` on regular invoices.
- Allow negative quantities only when the invoice is a credit note, in a PR that adds that type.
- If the team really does want negative quantities on all invoices, the owners should update this test's expectation deliberately.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NegativeQuantityIsRejected: Failed
  Error: Expected: BadRequest
  But was:  OK
  Stack: at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-d97ad105bd/Ledgerly.ApiTests/ValidationTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-d97ad105bd/Ledgerly.ApiTests/ValidationTests.cs:line 14
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
