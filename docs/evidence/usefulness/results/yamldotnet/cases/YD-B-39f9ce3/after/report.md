## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~YamlDotNet.Test.Serialization.NamingConventionTests.ApplyingConventionToEmptyStringReturnsEmptyString`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect, and I didn't edit anything.

The change removed the `string.IsNullOrEmpty(str)` early-return guards from two methods in `StringExtensions.cs`:
- `ToCamelOrPascalCase` now reads `text[0]` on an empty string. This is what breaks `LowerCaseNamingConvention`, and the same call is made through `ToCamelCase`.
- `FromCamelCase` now reads `str[0]` on an empty string. This is what breaks `UnderscoredNamingConvention` and `HyphenatedNamingConvention`.

The test `ApplyingConventionToEmptyStringReturnsEmptyString` expects every naming convention to return an empty string for empty input, which is reasonable. The stack traces show `IndexOutOfRangeException` at exactly those two lines.

Nothing in the diff adds a replacement behaviour for empty input, so the removal looks like a lost guard rather than a deliberate change. The fix is to restore the guards in `StringExtensions.cs`. Changing the test would only hide the crash.

I didn't run `run_test` because I made no edit.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 5 test(s) passed.
- ApplyingConventionToEmptyStringReturnsEmptyString(convention: UnderscoredNamingConvention { }): Failed
  Error: System.IndexOutOfRangeException : Index was outside the bounds of the array.
  Stack: at System.String.get_Chars(Int32 index)
   at YamlDotNet.Serialization.Utilities.StringExtensions.FromCamelCase(String str, String separator) in /tmp/tah-ws-6098ff3da5/YamlDotNet/Serialization/Utilities/StringExtensions.cs:line 74
   at YamlDotNet.Serialization.NamingConventions.UnderscoredNamingConvention.Apply(String value) in /tmp/tah-ws-6098ff3da5/YamlDotNet/Serialization/NamingConventions/UnderscoredNamingConvention.cs:line 37
   at YamlDotNet.Test.Serialization.NamingConventionTests.ApplyingConventionToEmptyStringReturnsEmptyString(INamingConvention convention) in /tmp/tah-ws-6098ff3da5/YamlDotNet.Test/Serialization/NamingConventionTests.cs:line 94
   at InvokeStub_NamingConventionTests.ApplyingConventionToEmptyStringReturnsEmptyString(Object, Span`1)
   at System.Reflection.MethodBaseInvoker.InvokeWithOneArg(Object obj, BindingFlags invokeAttr, Binder binder, Object[] parameters, CultureInfo culture)
- ApplyingConventionToEmptyStringReturnsEmptyString(convention: HyphenatedNamingConvention { }): Failed
  Error: System.IndexOutOfRangeException : Index was outside the bounds of the array.
  Stack: at System.String.get_Chars(Int32 index)
   at YamlDotNet.Serialization.Utilities.StringExtensions.FromCamelCase(String str, String separator) in /tmp
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
