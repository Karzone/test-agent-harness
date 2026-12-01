## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~ValidationTests.NegativeQuantityIsRejected`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (3 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("Expected: 7000") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs, Ledgerly.ApiTests/PaymentTests.cs. This was a test issue. The test passes now.  PR #430 renamed `AmountDuePence` to `BalanceDuePence` in the API's `InvoiceResponse`, and the PR says the rename was intended. The tests' copy of the response shape, `InvoiceDto` in `LedgerlyClient.cs`, still used the old name. The JSON field `amountDuePence` therefore never matched anything, and the property kept its default value of 0. That is why the...

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

**Finding: product defect. I changed nothing.**

- **Cause:** PR #448 changed the line check in `POST /invoices/{id}/lines`. It used to reject `Quantity <= 0`. It now rejects only `Quantity == 0`. The test posts a quantity of -2 and now gets 200 OK instead of 400 BadRequest.
- **Credit notes don't exist yet:** The PR says negative quantities are for credit notes, but the code has no credit-note type, flag or endpoint. The only route that takes lines is the ordinary invoice route, so every invoice now accepts negative lines.
- **Knock-on effects:**
  - A negative line can drive an invoice's subtotal and total below zero.
  - The payment check (`due = total - paid`, then `amount <= 0 || amount > due`) is not written for negative totals.
  - No requirement in the repository says ordinary invoices should accept negative lines.
- **Other tests:** `ZeroQuantityIsRejected` and `NegativePriceIsRejected` still match the product's behaviour. Only the negative-quantity test fails.
- **Why I left the test alone:** Making it pass would mean changing its expected status or deleting it, and I'm not allowed to do either. That would also hide the loosened validation rather than fix it.

The fix belongs in the product. The relaxed check should apply only to a real credit-note context. Until then, ordinary invoices should keep rejecting `Quantity <= 0`. If the team really does want negative quantities on plain invoices, the test needs rewriting as a deliberate decision by the people who own that requirement.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NegativeQuantityIsRejected: Failed
  Error: Expected: BadRequest
  But was:  OK
  Stack: at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-dd4b7d8348/Ledgerly.ApiTests/ValidationTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-dd4b7d8348/Ledgerly.ApiTests/ValidationTests.cs:line 14
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
