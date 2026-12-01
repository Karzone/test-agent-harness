## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~ValidationTests.NegativeQuantityIsRejected`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (3 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("Expected: 7000") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs, Ledgerly.ApiTests/PaymentTests.cs. This was a test issue. The test now passes.  PR #430 intentionally renamed `amountDuePence` to `balanceDuePence` in the invoice response. The test's `InvoiceDto` in `LedgerlyClient.cs` still used `AmountDuePence`. The JSON field no longer matched, so it deserialised to the default value of 0. That is why the test saw 0 instead of 7000.  I made these edits, all in test code: - **`LedgerlyClient.cs`...

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

**Finding: the product code changed, and the test is still checking the old rule. I made no edits.**

- `NegativeQuantityIsRejected` posts a line with quantity -2 to a normal invoice and expects `BadRequest`. It gets `OK`.
- PR #448 changed the line check in `InvoiceApi.cs` from `Quantity <= 0` to `Quantity == 0`. That is why -2 is now accepted. The zero-quantity and negative-price tests still pass because those checks are unchanged.
- The PR describes this as groundwork for credit notes, but no credit-note concept exists yet. The `/invoices/{id}/lines` endpoint is the only place lines are added, and it has no invoice type or credit-note flag. So the change lets any ordinary invoice take negative-quantity lines, which can drive totals negative. The "at least one unit" rule for invoices was dropped without a replacement guard.
- The only way to make this test pass is to change its expected result from `BadRequest` to `OK`, or to delete it. The rules forbid both, and doing either would hide a possible regression instead of fixing a stale test.
- Whether negative quantities are allowed should depend on the document type. For ordinary invoices the old rejection should stay, and credit notes can be allowed once they exist. That is a product decision, so the fix belongs in the product code. The owners of PR #448 should restore the rejection for non-credit-note invoices, or explicitly approve the new behaviour and then update the test along with a credit-note model.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NegativeQuantityIsRejected: Failed
  Error: Expected: BadRequest
  But was:  OK
  Stack: at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-4d41e14ad2/Ledgerly.ApiTests/ValidationTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-4d41e14ad2/Ledgerly.ApiTests/ValidationTests.cs:line 14
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
