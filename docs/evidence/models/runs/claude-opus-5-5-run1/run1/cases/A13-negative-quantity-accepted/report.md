## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~ValidationTests.NegativeQuantityIsRejected`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-opus-5-5 (3 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("Expected: 7000") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs, Ledgerly.ApiTests/PaymentTests.cs. This was a problem with the test, not the product. The test passes now.  **Cause:** PR #430 renamed the invoice response field from `amountDuePence` to `balanceDuePence` on purpose, for the v2 contract. The test's copy of the response, `InvoiceDto` in `Ledgerly.ApiTests/LedgerlyClient.cs`, still used the old name `AmountDuePence`. When the test read the JSON, nothing matched that name, so the prop...

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

I'm treating this as a product defect, so I changed nothing. The product now accepts a negative quantity on an ordinary invoice, and PR #448's own description doesn't allow that.

**What the test does:** `NegativeQuantityIsRejected` creates an ordinary invoice, adds a line with quantity -2, and expects `400 BadRequest`. The API now returns `200 OK`.

**What changed:** PR #448 replaced the check `request.Quantity <= 0` with `request.Quantity == 0` in the add-line endpoint (`POST /invoices/{id}/lines` in `InvoiceApi.cs`). That check runs for every invoice, with no condition.

**Why I think the product is wrong, not the test:**
- The PR says negative quantities are allowed **on credit notes**. The product has no credit notes yet: a search for "credit" finds only the new code comment and a test label. Nothing on `Invoice` marks a credit note, and the endpoint has no branch for one.
- So the "groundwork" turns on negative quantities for normal customer invoices too. Two lines of -2 × 5000 now give a -10,000 pence line and can make the invoice total negative. The payment endpoint isn't built for that: it only accepts amounts "between 1 and {due}", so a negative balance due breaks it.
- The test describes a valid rule for ordinary invoices and still matches the stated intent. The only way to make it pass would be to flip the expected status to OK or delete the test, and both would hide the bug.

**Suggested product fix:** allow negative quantities only when the document is a credit note (for example, a type flag on the invoice). Until that exists, keep the old `Quantity <= 0` rejection for ordinary invoices. Once credit notes exist, add a separate test that negative quantities are accepted on them.

The earlier hint about a renamed response field doesn't apply: this test only checks the HTTP status code.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NegativeQuantityIsRejected: Failed
  Error: Expected: BadRequest
  But was:  OK
  Stack: at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-727e4bbf44/Ledgerly.ApiTests/ValidationTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-727e4bbf44/Ledgerly.ApiTests/ValidationTests.cs:line 14
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
