## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~ValidationTests.NegativeQuantityIsRejected`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (3 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("Expected: 7000") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs, Ledgerly.ApiTests/PaymentTests.cs. This was a test issue. The test passes again after I updated the test code for the renamed field.  PR #430 renamed `AmountDuePence` to `BalanceDuePence` in the API's `InvoiceResponse`, and the PR describes that as intended. The test client's `InvoiceDto` in `LedgerlyClient.cs` still used the old name. The JSON deserialiser found no `amountDuePence` property in the response, so it left the field at...

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

The test is right and the product change is wrong, so I made no edits.

**What changed:** PR #448 changed the validation in `POST /invoices/{id}/lines`. It used to reject `Quantity <= 0`. It now rejects only `Quantity == 0`, so a quantity of -2 returns 200 OK. `NegativeQuantityIsRejected` posts -2 and expects 400, which is why it fails with "Expected: BadRequest But was: OK".

**Why I call it a product defect:**
- The PR calls this "groundwork for credit notes", but the code has no credit-note concept. There is no credit-note type, endpoint or flag, and a search for "credit" finds only a code comment and an unrelated test.
- The relaxed check sits on the ordinary invoice line endpoint, so every normal invoice now accepts negative quantities.
- A negative line makes the invoice total smaller or negative. `/payments` and `/finalise` do nothing to guard against that, so those invoices still go through.
- `NegativeQuantityIsRejected` correctly encodes the rule for ordinary invoices. The sibling tests for zero quantity and negative price still match the product.

**Why I didn't edit the test:** the only way to make it pass would be to change the expected status from `BadRequest` to `OK` or remove the assertion. The rules forbid both, and doing so would hide the loss of validation on regular invoices.

**Suggested fix for the product side:** allow negative quantities only on an explicit credit-note path, and keep rejecting them on regular invoices. If credit-note lines really are meant to go through this endpoint, the team should decide that deliberately and then update the test alongside a credit-note-specific test.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NegativeQuantityIsRejected: Failed
  Error: Expected: BadRequest
  But was:  OK
  Stack: at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-06b792724a/Ledgerly.ApiTests/ValidationTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-06b792724a/Ledgerly.ApiTests/ValidationTests.cs:line 14
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
