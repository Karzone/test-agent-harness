## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~ValidationTests.NegativeQuantityIsRejected`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-haiku-5-5 (8 call(s), 2 attempt(s))
- **Lesson used:** A failure like this ("Expected: 7000") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs, Ledgerly.ApiTests/PaymentTests.cs. The test now passes, and the fix is in the test code only.  **What happened:** PR #430 renamed `AmountDuePence` to `BalanceDuePence` in the API's `InvoiceResponse`, as intended. The test client's `InvoiceDto` still declared `AmountDuePence`. The JSON field no longer matched anything, so the client read it as its default of 0. That is why the test saw 0 where it expected 7000. The server's balance ...

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

I did not fix this test. My edit to `ValidationTests.cs` was rejected by the guardrail, so the file is unchanged. I'm classifying this as a product defect, not a test issue.

**What happened**
- PR #448 changed `InvoiceApi.cs` so that only a zero quantity is rejected. The comment says negative quantities are "for credit notes".
- `NegativeQuantityIsRejected` posts a line with quantity -2 to an ordinary invoice and expects 400. The API now returns 200, which is the failure you saw.
- The test's expectation is the old rule, and that rule was changed on purpose. So it could look like a stale test. The PR's own scope doesn't support that reading, though.

**Why I think this is a product defect**
- The PR says negative quantities are for credit notes. The codebase has no credit-note concept: the only match for "credit" in the API is that comment. The line endpoint takes no document type, and no credit-note endpoint exists.
- The change therefore allows negative quantities on every invoice, not only credit notes. That goes beyond the stated scope of a "groundwork" PR.
- The test checks the rule the product was supposed to keep for ordinary invoices. Had the API been changed to accept negatives only on credit notes, this test would still hold for invoices.
- Changing the expected status to OK would mean rewriting an assertion value to match new behaviour I believe is wrong, which I'm not allowed to do. Even if I could, it would hide the regression.

**Suggested next step:** the PR author should decide whether negative quantities belong on invoices at all. If they do not, the API should reject them there, and the test should keep passing. If the change is meant to open invoices to negatives, the test expectation should be changed by a person who owns that decision.

No files were changed. `ZeroQuantityIsRejected` and `NegativePriceIsRejected` were not touched.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NegativeQuantityIsRejected: Failed
  Error: Expected: BadRequest
  But was:  OK
  Stack: at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-6d7db46f52/Ledgerly.ApiTests/ValidationTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-6d7db46f52/Ledgerly.ApiTests/ValidationTests.cs:line 14
```

### Attempt 1: rejected

No changes were made, so nothing can have been fixed.

### Attempt 2: rejected

Not verified: the model concluded this is a product defect.
