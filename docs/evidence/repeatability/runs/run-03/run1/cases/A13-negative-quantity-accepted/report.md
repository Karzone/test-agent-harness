## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~ValidationTests.NegativeQuantityIsRejected`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (3 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("Expected: 7000") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs, Ledgerly.ApiTests/PaymentTests.cs. This was a test issue. The test's copy of the API contract was out of date.  PR #430 renamed `AmountDuePence` to `BalanceDuePence` in the API's `InvoiceResponse`, and the rename was intended. The test client's `InvoiceDto` in `LedgerlyClient.cs` still used `AmountDuePence`. The JSON deserializer therefore found no matching field and left it at its default of 0. That is why the assertion saw 0 inst...

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect, and I changed nothing.

- **What changed:** PR #448 relaxed the check in `POST /invoices/{id}/lines`. It was `Quantity <= 0` and is now `Quantity == 0`. A line with quantity -2 on an ordinary invoice now gets 200 OK, where it used to get 400. That is why the test sees `OK` instead of `BadRequest`.
- **Why it doesn't justify changing the test:** The PR says negative quantities are for credit notes. But the code has no credit-note concept. The search for "credit" finds only a code comment and a test string. The only endpoint that takes lines is the ordinary invoice one. So the relaxation applies to every invoice, not just credit notes.
- **Why it matters:** An ordinary invoice can now take negative lines and end up with a negative net or total. The payment logic (`Payment must be between 1 and {due}`) doesn't expect that.
- **The test:** `NegativeQuantityIsRejected` still describes the right rule for invoices. Making it pass would mean flipping its expected `BadRequest`. That is not allowed, and it would hide the regression.
- **Suggested fix for the product owners:** Allow negative quantities only on an actual credit-note document or endpoint. Keep rejecting them on ordinary invoices. If the team decides invoices should accept negatives, they should then update the test on purpose.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NegativeQuantityIsRejected: Failed
  Error: Expected: BadRequest
  But was:  OK
  Stack: at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-d2a63a7f0c/Ledgerly.ApiTests/ValidationTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-d2a63a7f0c/Ledgerly.ApiTests/ValidationTests.cs:line 14
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
