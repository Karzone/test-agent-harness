## test-agent-harness: NotFixed

- **Test:** `FullyQualifiedName~ValidationTests.NegativeQuantityIsRejected`
- **Triage:** Unknown, decided by none
- **Model:** claude-haiku-5-5 (12 call(s), 3 attempt(s))
- **Lesson used:** A failure like this ("Expected: 7000") was fixed and verified by changing Ledgerly.ApiTests/LedgerlyClient.cs, Ledgerly.ApiTests/PaymentTests.cs. The test was stale, not the product. PR #430 renamed the invoice response field from `AmountDuePence` to `BalanceDuePence` on purpose, and the API now sends `BalanceDuePence`. The test's DTO in `Ledgerly.ApiTests/LedgerlyClient.cs` still declared `AmountDuePence`. The JSON deserializer found no matching property, so the value defaulted to 0, and the assertion expecting 7000 failed.  Changes (test ...

No verified fix after 3 attempt(s). Last rejection: No changes were made, so nothing can have been fixed.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- NegativeQuantityIsRejected: Failed
  Error: Expected: BadRequest
  But was:  OK
  Stack: at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-7b98e17786/Ledgerly.ApiTests/ValidationTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.ValidationTests.NegativeQuantityIsRejected() in /tmp/tah-ws-7b98e17786/Ledgerly.ApiTests/ValidationTests.cs:line 14
```

### Attempt 1: rejected

No changes were made, so nothing can have been fixed.

### Attempt 2: rejected

No changes were made, so nothing can have been fixed.

### Attempt 3: rejected

No changes were made, so nothing can have been fixed.
