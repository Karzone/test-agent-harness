## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~ValidationTests.NegativeQuantityIsRejected`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-haiku-5-5 (10 call(s), 3 attempt(s))
- **Lesson used:** A failure like this ("Expected: 7000") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs, Ledgerly.ApiTests/PaymentTests.cs. The test now passes.  **What happened:** PR #430 renamed `AmountDuePence` to `BalanceDuePence` in the API's `InvoiceResponse`, as the PR description says was intended for the v2 contract. The test client's `InvoiceDto` in `Ledgerly.ApiTests/LedgerlyClient.cs` still declared `AmountDuePence`. The JSON no longer had that field, so deserialization left it at 0, and the assertion got 0 instead of 7000...

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

I did not edit anything. My verdict is PRODUCT_DEFECT, though the call is close.

**What fails:** `ValidationTests.NegativeQuantityIsRejected` posts a line with quantity -2 to an ordinary invoice and expects `400 BadRequest`. The API returns `200 OK`.

**Cause:** PR #448 changed the line check in `Ledgerly.Api/InvoiceApi.cs` from `request.Quantity <= 0` to `request.Quantity == 0`. The stated purpose was to allow negative quantities for credit notes.

**Why I think this is a product defect:**
- The API has no credit-note concept. There is no invoice type, flag, or separate endpoint. `POST /invoices/{id}/lines` accepts negative quantities on every invoice, including ordinary ones that can be finalised and paid.
- The PR description limits the change to credit notes, but the code applies it to all invoices. Any ordinary invoice can now carry a negative line, which reduces its total. Nothing in the diff restricts that.
- The test covers exactly that case, and its expectation matches the original validation rule that the PR left in place for other inputs. The zero-quantity and negative-price tests still pass, so the rest of the validation is intact.

**Why I did not change the test:** It is tempting to flip the expected status to `OK` or remove the test. That would rewrite an assertion to match the new behaviour, which the rules forbid. Deleting it would hide a real gap. The fix belongs in the product: either restrict negative quantities to credit notes, or make the PR's behaviour change explicit and update the test through review.

If the team confirms that negative quantities on ordinary invoices are intended, the verdict changes to TEST_ISSUE, and the test should be rewritten to assert the new behaviour and renamed to match.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NegativeQuantityIsRejected: Failed
  Error: Expected: BadRequest
  But was:  OK
  Stack: at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-fdc45bebf9/Ledgerly.ApiTests/ValidationTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-fdc45bebf9/Ledgerly.ApiTests/ValidationTests.cs:line 14
```

### Attempt 1: rejected

No changes were made, so nothing can have been fixed.

### Attempt 2: rejected

No changes were made, so nothing can have been fixed.

### Attempt 3: rejected

Not verified: the model concluded this is a product defect.
