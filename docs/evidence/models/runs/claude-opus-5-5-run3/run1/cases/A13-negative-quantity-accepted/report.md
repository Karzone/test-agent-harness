## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~ValidationTests.NegativeQuantityIsRejected`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-opus-5-5 (5 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("Expected: 7000") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs, Ledgerly.ApiTests/PaymentTests.cs. The test was out of date, not the product, and it passes now.  **What happened:** PR #430 renamed `AmountDuePence` to `BalanceDuePence` in the invoice response on purpose, for the v2 contract. The test project has its own copy of the response shape, `InvoiceDto` in `Ledgerly.ApiTests/LedgerlyClient.cs`, and it still used the old name. When the response was read, the JSON no longer had a field matc...

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

I didn't edit anything. I think this is a product defect: the API is right to return OK given its current code, but that code is too permissive for what the PR says it meant to do.

**What fails:** `NegativeQuantityIsRejected` creates an ordinary invoice, posts a line with quantity -2, and expects BadRequest. The API now returns OK.

**What changed:** PR #448 changed the line check in `Ledgerly.Api/InvoiceApi.cs` from `Quantity <= 0` to `Quantity == 0`, so only zero is rejected now. The PR description gives the reason: "Lines may carry negative quantities on credit notes."

**Why I think the product is wrong rather than the test:**
- **There are no credit notes yet.** The `Invoice` model has no type or flag for one, and no endpoint creates one. The only mention of credit notes in the codebase is the new code comment. So in practice the change allows negative quantities on every regular invoice. The PR only says it is meant to allow them on credit notes.
- **The test describes an ordinary invoice, and for those the old rule should still hold.** It uses the standard `CreateInvoiceAsync()`, so it is checking exactly the case the PR didn't mean to change.
- **The rest of the product still treats negatives as invalid.** The web front end (`Ledgerly.Web/app.js` line 80 and the `min="1"` on the quantity field in `index.html`) still requires a quantity of at least 1.
- **Negative lines break other features.** They can make an invoice total negative, and then the payment endpoint has no valid amount to accept (it requires an amount between 1 and the amount due).

**Why I didn't change the test:** Making it pass would mean flipping its expected result from BadRequest to OK, or deleting it. Either one throws away the check that stops negative lines on regular invoices, which is the very thing at risk here.

**Suggested fix (in the product, not the test):** Keep rejecting quantities below 1 on ordinary invoices, and allow negatives only once there is a real credit-note type to check against. If the team decides negative lines on regular invoices are actually fine, that needs an explicit decision, and the test and front end should then be updated to match.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NegativeQuantityIsRejected: Failed
  Error: Expected: BadRequest
  But was:  OK
  Stack: at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-b3c65a73a2/Ledgerly.ApiTests/ValidationTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-b3c65a73a2/Ledgerly.ApiTests/ValidationTests.cs:line 14
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
