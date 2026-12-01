## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~CsvHelper.Tests.DataTableTests.CsvDataReaderTests.DataTableLoadNoHeaderTest`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect. I changed nothing, and I did not re-run the test.

**What the test does:** `DataTableLoadNoHeaderTest` builds a `CsvReader` with `HasHeaderRecord = false` and two data rows. It wraps the reader in a `CsvDataReader` and calls `DataTable.Load(dataReader)`. It expects 2 rows and gets 0. `DataTable.Load` builds its columns from the reader's schema table, so an empty schema means no columns and nothing to load.

**What the change did:** In `CsvDataReader.GetSchemaTable()`, the old code looped over `csv.ColumnCount` and added one schema row per column. When there was no header, it used the ordinal as the column name. The new code only builds schema rows inside `if (csv.Configuration.HasHeaderRecord)`, and loops over `csv.HeaderRecord`. With `HasHeaderRecord = false`, the schema table comes back with zero rows.

**Why the test is right:** The test checks that a headerless CSV can be loaded into a `DataTable`. The rest of `CsvDataReader` still supports that case. The constructor sets `skipNextRead = true` for it, and `GetName` returns `string.Empty` when there is no header. The only intentional-looking change is the header-record loop, and it breaks a case that used to work. The `CsvReader.cs` using reorder in the diff is cosmetic and unrelated.

**Fix to make in the product:** Restore schema rows for the no-header case. Loop over `csv.ColumnCount` (or `Parser.Count`) and use the ordinal as the column name when `HasHeaderRecord` is false.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- CsvHelper.Tests.DataTableTests.CsvDataReaderTests.DataTableLoadNoHeaderTest: Failed
  Error: Assert.Equal() Failure
Expected: 2
Actual:   0
  Stack: at CsvHelper.Tests.DataTableTests.CsvDataReaderTests.DataTableLoadNoHeaderTest() in /tmp/tah-ws-a41a1c84f6/tests/CsvHelper.Tests/DataTableTests/CsvDataReaderTests.cs:line 163
   at System.RuntimeMethodHandle.InvokeMethod(Object target, Void** arguments, Signature sig, Boolean isConstructor)
   at System.Reflection.MethodBaseInvoker.InvokeWithNoArgs(Object obj, BindingFlags invokeAttr)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
