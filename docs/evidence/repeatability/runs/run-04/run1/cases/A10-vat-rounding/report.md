## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~InvoiceTests.VatRoundsHalfPenniesUp`
- **Triage:** ProductDefect, decided by BehaviourChangedByRefactor
- **Model:** claude-sonnet-5-5 (0 call(s), 0 attempt(s))

Product defect, decided by BehaviourChangedByRefactor without calling the model. The change was described as having no behaviour change, but an assertion now sees a different value after product code changed: Ledgerly.Api/Money.cs

### Why this is a product defect

The change was described as having no behaviour change, but an assertion now sees a different value after product code changed: Ledgerly.Api/Money.cs

### Failure

```
FAILED: 0 of 1 test(s) passed.
- VatRoundsHalfPenniesUp: Failed
  Error: Expected: 200
  But was:  199
  Stack: at Ledgerly.ApiTests.InvoiceTests.VatRoundsHalfPenniesUp() in /tmp/tah-ws-9def938a4e/Ledgerly.ApiTests/InvoiceTests.cs:line 54
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)

1)    at Ledgerly.ApiTests.InvoiceTests.VatRoundsHalfPenniesUp() in /tmp/tah-ws-9def938a4e/Ledgerly.ApiTests/InvoiceTests.cs:line 54
```
