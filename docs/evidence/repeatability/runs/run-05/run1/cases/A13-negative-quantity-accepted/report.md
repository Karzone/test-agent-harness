## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~ValidationTests.NegativeQuantityIsRejected`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (3 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("Expected: 7000") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs, Ledgerly.ApiTests/PaymentTests.cs. This was a test issue, and the test passes now.  PR #430 renamed `AmountDuePence` to `BalanceDuePence` in the API's `InvoiceResponse`, and the PR description says the rename is intended. The test client's `InvoiceDto` in `LedgerlyClient.cs` still had the old name `AmountDuePence`. The JSON field no longer matched, so it deserialised to the default value of 0. That is why the test saw 0 instead of ...

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

**Finding:** I made no edits. The product change looks wrong to me, so I'm treating this as a product defect.

**Evidence**
- `NegativeQuantityIsRejected` posts a line with quantity -2 to a normal invoice and expects 400. It now gets 200.
- PR #448 changed the line validation in `InvoiceApi.cs` from `Quantity <= 0` to `Quantity == 0`. Any invoice now accepts negative quantities.
- The PR says this is "groundwork for credit notes", but the code has no credit-note concept. A search for "credit" finds only the new comment. Nothing separates a credit note from an ordinary invoice, such as a document type, a flag or a separate endpoint.
- So the rule "an invoice line must be for at least one unit" is dropped for every invoice, not only for credit notes. A negative line on an ordinary invoice can now reduce its totals, and the invoice can still be finalised and paid.
- The sibling tests `ZeroQuantityIsRejected` and `NegativePriceIsRejected` still pass. Only the negative-quantity rule was removed.

**Why I didn't change the test**
Making the test pass would mean changing its expected result from BadRequest to OK. That is rewriting an expected value, which I'm not allowed to do. It would also hide a validation gap that is live today. The test is not badly written. It correctly describes the current invoice rules.

**Suggested fix (product side)**
- Keep rejecting `Quantity <= 0` on ordinary invoices.
- Allow negative quantities only when the document is explicitly a credit note.
- Once credit notes exist, add a separate test that covers them.
- If the team really wants negative quantities on all invoices, the product owner should confirm that. A person should then update this test deliberately.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NegativeQuantityIsRejected: Failed
  Error: Expected: BadRequest
  But was:  OK
  Stack: at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-e3e0435cd9/Ledgerly.ApiTests/ValidationTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-e3e0435cd9/Ledgerly.ApiTests/ValidationTests.cs:line 14
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
