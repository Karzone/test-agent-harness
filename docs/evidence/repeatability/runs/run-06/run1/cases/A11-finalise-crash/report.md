## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~IssuingTests.FinalisingGivesTheInvoiceANumber`
- **Triage:** ProductDefect, decided by ServerError
- **Model:** claude-sonnet-5-5 (0 call(s), 0 attempt(s))

Product defect, decided by ServerError without calling the model. The application returned a server error: 500 (Internal Server Error).

### Why this is a product defect

The application returned a server error: 500 (Internal Server Error).

### Failure

```
FAILED: 0 of 1 test(s) passed.
- FinalisingGivesTheInvoiceANumber: Failed
  Error: System.Net.Http.HttpRequestException : Response status code does not indicate success: 500 (Internal Server Error).
  Stack: at System.Net.Http.HttpResponseMessage.EnsureSuccessStatusCode()
   at Ledgerly.ApiTests.LedgerlyClient.Read[T](HttpResponseMessage response) in /tmp/tah-ws-0529cf4b0b/Ledgerly.ApiTests/LedgerlyClient.cs:line 96
   at Ledgerly.ApiTests.LedgerlyClient.FinaliseAsync(String invoiceId) in /tmp/tah-ws-0529cf4b0b/Ledgerly.ApiTests/LedgerlyClient.cs:line 73
   at Ledgerly.ApiTests.IssuingTests.FinalisingGivesTheInvoiceANumber() in /tmp/tah-ws-0529cf4b0b/Ledgerly.ApiTests/IssuingTests.cs:line 13
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)
   at System.Threading.ExecutionContext.RunI...
```
