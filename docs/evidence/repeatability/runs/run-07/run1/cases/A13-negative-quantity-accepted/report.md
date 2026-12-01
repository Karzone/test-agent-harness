## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~ValidationTests.NegativeQuantityIsRejected`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("Expected: 7000") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs, Ledgerly.ApiTests/PaymentTests.cs. This was a test issue. The test passes again after I updated it for the renamed field.  PR #430 intentionally renamed `AmountDuePence` to `BalanceDuePence` in the API's `InvoiceResponse`. The test project's `InvoiceDto` in `LedgerlyClient.cs` still used the old name. The JSON field `amountDuePence` therefore no longer matched anything, and the property deserialized to its default of 0. That is why...

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

I made no edits. The failure comes from PR #448, and I think it is a product defect, though it's a judgement call.

**What happened**
- `NegativeQuantityIsRejected` posts a line with quantity -2 to an ordinary invoice and expects `400 BadRequest`. It got `200 OK`.
- PR #448 changed the check in `InvoiceApi.cs` from `Quantity <= 0` to `Quantity == 0`. Negative quantities are now accepted.

**Why I read it as a product defect**
- The PR says negative quantities are for credit notes, but the code has no credit-note concept. The `POST /invoices/{id}/lines` endpoint can't tell a credit note from an invoice, so every invoice now accepts negative lines.
- Other invoice rules still assume positive amounts, and the PR doesn't touch them:
  - Payments are rejected unless they fall between 1 and the amount due.
  - Finalising only checks that the invoice has at least one line.
- A negative line can therefore produce an invoice with a negative or understated total, which can be issued and then can't be paid. That is a behaviour regression for normal invoices, which the test correctly guards against.

**Why I didn't edit the test**
- The only way to make the test pass is to change its expected status from `BadRequest` to `OK`, or to delete it. Both are disallowed, and either would hide a regression.
- If the team really wants negative quantities on regular invoices, that is a product decision. The test should then be replaced as part of a proper credit-note change, with a credit-note flag and matching rules for totals and payments.
- The better fix is on the product side: allow negative quantities only for a credit-note document type, and keep rejecting them on invoices.

The system was reachable, so this is not an environment problem.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NegativeQuantityIsRejected: Failed
  Error: Expected: BadRequest
  But was:  OK
  Stack: at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-9781d9b3f0/Ledgerly.ApiTests/ValidationTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-9781d9b3f0/Ledgerly.ApiTests/ValidationTests.cs:line 14
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
