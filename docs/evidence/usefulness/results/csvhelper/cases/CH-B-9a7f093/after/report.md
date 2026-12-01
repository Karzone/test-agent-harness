## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~CsvHelper.Tests.TypeConversion.TypeConverter1Tests.ConvertToString_NullableBoolean_Converts`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

The product has a regression, so I changed nothing.

The test calls `ITypeConverter.ConvertToString(null, ...)` on a `TypeConverter<bool?>`. It expects an empty string, because the converter's own `ConvertToString` returns `""` for a null `bool?`.

The diff changed the explicit interface implementation from `ConvertToString((T)value, ...)` to `value is T v ? ... : throw new InvalidCastException()`. The pattern `null is T` is always false, even when `T` is `bool?` or a reference type. A null value now throws instead of reaching the converter. The old cast `(T)null` was valid for nullable and reference types.

Null values are routine when writing, for example a null nullable member, so this breaks real behaviour. Nothing in the diff suggests it was intended: it adds no new feature and no documented change. The check was just written too strictly. The test expectation is correct.

A fix in the product would be to accept null when `default(T) == null`, for example `value is T v ? ... : value == null && default(T) == null ? ConvertToString(default, ...) : throw ...`. Or restore the plain `(T)value` cast.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- CsvHelper.Tests.TypeConversion.TypeConverter1Tests.ConvertToString_NullableBoolean_Converts: Failed
  Error: System.InvalidCastException : Specified cast is not valid.
  Stack: at CsvHelper.TypeConversion.TypeConverter`1.CsvHelper.TypeConversion.ITypeConverter.ConvertToString(Object value, IWriterRow row, MemberMapData memberMapData) in /tmp/tah-ws-bdd633fd43/src/CsvHelper/TypeConversion/TypeConverter.cs:line 37
   at CsvHelper.Tests.TypeConversion.TypeConverter1Tests.ConvertToString_NullableBoolean_Converts() in /tmp/tah-ws-bdd633fd43/tests/CsvHelper.Tests/TypeConversion/TypeConverter`1Tests.cs:line 13
   at System.RuntimeMethodHandle.InvokeMethod(Object target, Void** arguments, Signature sig, Boolean isConstructor)
   at System.Reflection.MethodBaseInvoker.InvokeWithNoArgs(Object obj, BindingFlags invokeAttr)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
