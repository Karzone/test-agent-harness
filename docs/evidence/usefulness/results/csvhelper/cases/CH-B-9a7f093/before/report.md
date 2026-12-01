## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~CsvHelper.Tests.TypeConversion.TypeConverter1Tests.ConvertToString_NullableBoolean_Converts`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

The product code regressed. The test is correct, so I changed nothing.

- **The test:** It calls `ITypeConverter.ConvertToString(null, ...)` on a `TypeConverter<bool?>`. It expects an empty string, because the converter returns `value?.ToString() ?? ""`. Passing null to a nullable converter is valid.
- **The change:** The explicit interface implementation went from `ConvertToString((T)value, ...)` to `value is T v ? ... : throw new InvalidCastException()`.
- **Why it fails:** `null is T` is always false, even when `T` is `bool?` or a reference type. The new code therefore throws `InvalidCastException` for every null value. The old `(T)value` cast accepted null for nullable and reference types.
- **Impact:** Writing any null value through a generic `TypeConverter<T>` now throws. That is a real behaviour regression, not just a test problem.

A fix would let null through when `T` allows it, for example `value is null ? ConvertToString(default, ...) : value is T v ? ... : throw`. Reverting to `(T)value` would also work.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- CsvHelper.Tests.TypeConversion.TypeConverter1Tests.ConvertToString_NullableBoolean_Converts: Failed
  Error: System.InvalidCastException : Specified cast is not valid.
  Stack: at CsvHelper.TypeConversion.TypeConverter`1.CsvHelper.TypeConversion.ITypeConverter.ConvertToString(Object value, IWriterRow row, MemberMapData memberMapData) in /tmp/tah-ws-a3f4f6f43d/src/CsvHelper/TypeConversion/TypeConverter.cs:line 37
   at CsvHelper.Tests.TypeConversion.TypeConverter1Tests.ConvertToString_NullableBoolean_Converts() in /tmp/tah-ws-a3f4f6f43d/tests/CsvHelper.Tests/TypeConversion/TypeConverter`1Tests.cs:line 13
   at System.RuntimeMethodHandle.InvokeMethod(Object target, Void** arguments, Signature sig, Boolean isConstructor)
   at System.Reflection.MethodBaseInvoker.InvokeWithNoArgs(Object obj, BindingFlags invokeAttr)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
