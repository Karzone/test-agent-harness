## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~YamlDotNet.Test.Serialization.NamingConventionTests.ApplyingConventionToEmptyStringReturnsEmptyString`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

The test is right; the product guard clauses were removed. I can't edit product code, so I'll leave everything unchanged.

The test `ApplyingConventionToEmptyStringReturnsEmptyString` expects every naming convention to return an empty string when given an empty string. That is reasonable behaviour. The recent change deleted the `string.IsNullOrEmpty` guards in two places in `StringExtensions.cs`:

- `ToCamelOrPascalCase` now reads `text[0]` on an empty string.
- `FromCamelCase` now reads `str[0]` on an empty string.

Both calls throw `IndexOutOfRangeException`, and the stack traces point at exactly those lines. The test itself needs no change.

This is a product defect. The fix is to restore the two guards in `StringExtensions.cs`.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 5 test(s) passed.
- ApplyingConventionToEmptyStringReturnsEmptyString(convention: PascalCaseNamingConvention { }): Failed
  Error: System.IndexOutOfRangeException : Index was outside the bounds of the array.
  Stack: at System.String.get_Chars(Int32 index)
   at YamlDotNet.Serialization.Utilities.StringExtensions.ToCamelOrPascalCase(String str, Func`2 firstLetterTransform) in /tmp/tah-ws-d4398db779/YamlDotNet/Serialization/Utilities/StringExtensions.cs:line 36
   at YamlDotNet.Serialization.Utilities.StringExtensions.ToPascalCase(String str) in /tmp/tah-ws-d4398db779/YamlDotNet/Serialization/Utilities/StringExtensions.cs:line 61
   at YamlDotNet.Serialization.NamingConventions.PascalCaseNamingConvention.Apply(String value) in /tmp/tah-ws-d4398db779/YamlDotNet/Serialization/NamingConventions/PascalCaseNamingConvention.cs:line 39
   at YamlDotNet.Test.Serialization.NamingConventionTests.ApplyingConventionToEmptyStringReturnsEmptyString(INamingConvention convention) in /tmp/tah-ws-d4398db779/YamlDotNet.Test/Serialization/NamingConventionTests.cs:line 94
   at InvokeStub_NamingConventionTests.ApplyingConventionToEmptyStringReturnsEmptyString(Object, Span`1)
   at System.Reflection.MethodBaseInvoker.InvokeWithOneArg(Object obj, BindingFlags invokeAttr, Binder binder, Object[] parameters, CultureInfo culture)
- ApplyingConventionToEmptyStringReturnsEmptyString(convention: LowerCaseNamingConvention { }): Failed
  Error: System.IndexOutOfRangeException : Index was outsid
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
