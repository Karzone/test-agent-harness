## test-agent-harness: NotFixed

- **Test:** `FullyQualifiedName~CsvHelper.Tests.CsvWriterTests.WriteRecords_NonGeneric_HasHeaderRecord`
- **Triage:** Unknown, decided by none
- **Model:** claude-sonnet-5-5 (60 call(s), 3 attempt(s))

No verified fix after 3 attempt(s). Last rejection: No changes were made, so nothing can have been fixed.

### Failure

```
FAILED: 0 of 2 test(s) passed.
- CsvHelper.Tests.CsvWriterTests.WriteRecords_NonGeneric_HasHeaderRecord(hasHeaderRecord: True): Failed
  Error: Assert.Equal() Failure
          ↓ (pos 0)
Expected: Name\r\ntest\r\n4,,,,\r\n
Actual:   IntColumn,StringColumn,IgnoredColumn,Firs···
          ↑ (pos 0)
  Stack: at CsvHelper.Tests.CsvWriterTests.WriteRecords_NonGeneric_HasHeaderRecord(Boolean hasHeaderRecord) in /tmp/tah-ws-b5dec90e16/tests/CsvHelper.Tests/CsvWriterTests.cs:line 861
   at InvokeStub_CsvWriterTests.WriteRecords_NonGeneric_HasHeaderRecord(Object, Span`1)
   at System.Reflection.MethodBaseInvoker.InvokeWithOneArg(Object obj, BindingFlags invokeAttr, Binder binder, Object[] parameters, CultureInfo culture)
- CsvHelper.Tests.CsvWriterTests.WriteRecords_NonGeneric_HasHeaderRecord(hasHeaderRecord: False): Failed
  Error: Assert.Equal() Failure
          ↓ (pos 0)
Expected: test\r\n4,,,,\r\n
Actual:   IntColumn,StringColumn,IgnoredColumn,Firs···
          ↑ (pos 0)
  Stack: at CsvHelper.Tests.CsvWriterTests.WriteRecords_NonGeneric_HasHeaderRecord(Boolean hasHeaderRecord) in /tmp/tah-ws-b5dec90e16/tests/CsvHelper.Tests/CsvWriterTests.cs:line 865
   at System.RuntimeMethodHandle.InvokeMethod(Object target, Void** arguments, Signature sig, Boolean isConstructor)
   at System.Reflection.MethodBaseInvoker.InvokeDirectByRefWithFewArgs(Object obj, Span`1 copyOfArgs, BindingFlags invokeAttr)
```

### Attempt 1: rejected

No changes were made, so nothing can have been fixed.

### Attempt 2: rejected

No changes were made, so nothing can have been fixed.

### Attempt 3: rejected

No changes were made, so nothing can have been fixed.
