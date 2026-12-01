## test-agent-harness: environment problem (nothing changed)

- **Test:** `FullyQualifiedName~CurrencyTests.TotalCanBeShownInEuros`
- **Triage:** Environment, decided by EnvironmentUnavailable
- **Model:** claude-sonnet-5-5 (0 call(s), 0 attempt(s))

Environment problem, decided by EnvironmentUnavailable without calling the model. Nothing was changed. The system under test could not be reached: 503 (Service Unavailable).

### Why this is an environment problem

The system under test could not be reached: 503 (Service Unavailable).

Neither the test nor the product was changed. Re-run once the environment is healthy.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- TotalCanBeShownInEuros: Failed
  Error: System.Net.Http.HttpRequestException : Response status code does not indicate success: 503 (Service Unavailable).
  Stack: at System.Net.Http.HttpResponseMessage.EnsureSuccessStatusCode()
   at Ledgerly.ApiTests.LedgerlyClient.Read[T](HttpResponseMessage response) in /tmp/tah-ws-dfcd5e57f7/Ledgerly.ApiTests/LedgerlyClient.cs:line 96
   at Ledgerly.ApiTests.LedgerlyClient.TotalInAsync(String invoiceId, String currency) in /tmp/tah-ws-dfcd5e57f7/Ledgerly.ApiTests/LedgerlyClient.cs:line 92
   at Ledgerly.ApiTests.CurrencyTests.TotalCanBeShownInEuros() in /tmp/tah-ws-dfcd5e57f7/Ledgerly.ApiTests/CurrencyTests.cs:line 14
   at NUnit.Framework.Internal.TaskAwaitAdapter.GenericAdapter`1.BlockUntilCompleted()
   at NUnit.Framework.Internal.MessagePumpStrategy.NoMessagePumpStrategy.WaitForCompletion(AwaitAdapter awaiter)
   at NUnit.Framework.Internal.AsyncToSyncAdapter.Await(Func`1 invoke)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.RunTestMethod(TestExecutionContext context)
   at NUnit.Framework.Internal.Commands.TestMethodCommand.Execute(TestExecutionContext context)
   at NUnit.Framework.Internal.Execution.SimpleWorkItem.<>c__DisplayClass4_0.<PerformWork>b__0()
   at NUnit.Framework.Internal.ContextUtils.<>c__DisplayClass1_0`1.<DoIsolated>b__0(Object _)
   at System.Threading.ExecutionCont...
```
