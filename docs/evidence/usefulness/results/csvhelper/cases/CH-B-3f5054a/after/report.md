## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~CsvHelper.Tests.CsvWriterTests.WriteRecords_NonGeneric_HasHeaderRecord`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (4 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect. I didn't edit anything.

The diff changed the non-generic `WriteHeader(IEnumerable records)` in `src/CsvHelper/CsvWriter.cs` in two ways:

1. **Lost guard:** the check `if (!hasHeaderRecord || hasHeaderBeenWritten) return false;` is gone. With `HasHeaderRecord = false`, a header is now written anyway. That is why the `hasHeaderRecord: False` case fails: the output starts with `IntColumn,StringColumn,…` instead of `test`.
2. **Wrong record picked:** the old loop returned at the first non-null record, `WriteHeader(r)`. The new loop keeps overwriting `record`, so it ends up with the last non-null one. The header is therefore built from `TestRecord` instead of `TestSinglePropertyRecord`. That is why the `hasHeaderRecord: True` case fails: the expected header is `Name`, and the actual one starts with `IntColumn,…`.

Nothing in the diff suggests the behaviour was meant to change. The rest of the diff is import reordering and removed blank lines. The test expectations are consistent with the documented `HasHeaderRecord` setting and the header coming from the first record. The fix belongs in the product: restore the guard and the early return on the first non-null record.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 2 test(s) passed.
- CsvHelper.Tests.CsvWriterTests.WriteRecords_NonGeneric_HasHeaderRecord(hasHeaderRecord: False): Failed
  Error: Assert.Equal() Failure
          ↓ (pos 0)
Expected: test\r\n4,,,,\r\n
Actual:   IntColumn,StringColumn,IgnoredColumn,Firs···
          ↑ (pos 0)
  Stack: at CsvHelper.Tests.CsvWriterTests.WriteRecords_NonGeneric_HasHeaderRecord(Boolean hasHeaderRecord) in /tmp/tah-ws-f920a29c99/tests/CsvHelper.Tests/CsvWriterTests.cs:line 865
   at System.RuntimeMethodHandle.InvokeMethod(Object target, Void** arguments, Signature sig, Boolean isConstructor)
   at System.Reflection.MethodBaseInvoker.InvokeDirectByRefWithFewArgs(Object obj, Span`1 copyOfArgs, BindingFlags invokeAttr)
- CsvHelper.Tests.CsvWriterTests.WriteRecords_NonGeneric_HasHeaderRecord(hasHeaderRecord: True): Failed
  Error: Assert.Equal() Failure
          ↓ (pos 0)
Expected: Name\r\ntest\r\n4,,,,\r\n
Actual:   IntColumn,StringColumn,IgnoredColumn,Firs···
          ↑ (pos 0)
  Stack: at CsvHelper.Tests.CsvWriterTests.WriteRecords_NonGeneric_HasHeaderRecord(Boolean hasHeaderRecord) in /tmp/tah-ws-f920a29c99/tests/CsvHelper.Tests/CsvWriterTests.cs:line 861
   at InvokeStub_CsvWriterTests.WriteRecords_NonGeneric_HasHeaderRecord(Object, Span`1)
   at System.Reflection.MethodBaseInvoker.InvokeWithOneArg(Object obj, BindingFlags invokeAttr, Binder binder, Object[] parameters, CultureInfo culture)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
