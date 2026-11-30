## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~ValidationTests.NegativeQuantityIsRejected`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-opus-5-5 (4 call(s), 1 attempt(s))
- **Lesson used:** A failure like this ("Expected: 7000") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs, Ledgerly.ApiTests/PaymentTests.cs. The problem was in the test code, not the product. The test passes now.  **Cause:** PR #430 renamed `AmountDuePence` to `BalanceDuePence` in the invoice response, and the PR says this was intended for the v2 contract. The test project describes that response with its own copy, `InvoiceDto` in `Ledgerly.ApiTests/LedgerlyClient.cs`, which still used the old name. The API now sends `balanceDuePence`,...

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

I made no edits. The test is right and the product is wrong: PR #448 allows negative quantities on every invoice, not just on credit notes.

**What the test does:** it creates an ordinary invoice, posts a line with quantity −2 at 5000 pence (`"Refund?"`), and expects 400 Bad Request.

**What changed:** in `Ledgerly.Api/InvoiceApi.cs`, `POST /invoices/{id}/lines` used to reject any quantity of 0 or less. It now rejects only exactly 0, so the API returns 200 OK and saves a line worth −10000 pence on a normal invoice.

**Why the product is at fault:**
- The PR says lines "may carry negative quantities **on credit notes**", and the new code comment says the same. So negatives are meant to be limited to credit notes.
- No credit note exists anywhere in the product. There is no document type, flag or separate endpoint, and searching the repository for "credit" finds nothing beyond that comment and a test label. The line endpoint can't tell a credit note from an invoice, so dropping the check lets negatives onto every invoice, and a normal invoice can now total below zero.
- The rest of the product still treats negatives as invalid. The web UI (`Ledgerly.Web/app.js` line 80 and `index.html`) still requires quantity ≥ 1, and the companion test `ZeroQuantityIsRejected` still holds. On an ordinary invoice, rejecting a negative quantity is still the right behaviour.

**What the fix should look like:** keep rejecting quantities of 0 or less on ordinary invoices. Allow negatives only once there is a real credit-note path, such as a document type or a dedicated endpoint, where that rule can be checked. That path would need its own test.

**The other reading:** if the team actually wants negatives accepted on all invoices, then this test is out of date. It would need rewriting to expect 200 OK, which changes the expected value and is not allowed under my rules. That decision belongs to the PR author and product owner.

The earlier hint about the field rename (`AmountDuePence` to `BalanceDuePence`) doesn't apply here: this failure is a change in validation logic, not a renamed field.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NegativeQuantityIsRejected: Failed
  Error: Expected: BadRequest
  But was:  OK
  Stack: at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-306af9d4e0/Ledgerly.ApiTests/ValidationTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-306af9d4e0/Ledgerly.ApiTests/ValidationTests.cs:line 14
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
