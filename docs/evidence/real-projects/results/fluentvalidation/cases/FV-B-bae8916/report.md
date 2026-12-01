## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~FluentValidation.Tests.ValidatorTesterTester.Does_not_throw_when_a_failure_has_a_null_property_name`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (6 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect, so I changed nothing.

- **Test:** `Does_not_throw_when_a_failure_has_a_null_property_name` (line 693) adds a model-level failure with a null property name: `new ValidationFailure(null, "Model-level failure")`. It then calls `ShouldHaveValidationErrorFor` on the result. A null property name is a legitimate input, because `ValidationFailure` accepts it.
- **Cause:** The recent change removed the null guard in `TestValidationResult.NormalizePropertyName`. The old code was `propertyName is null ? null : Regex.Replace(...)`. The new code is `Regex.Replace(propertyName, ...)`, which throws `ArgumentNullException` ("Parameter 'input'") when it gets null. The stack trace shows exactly this, through the `ShouldHaveValidationError` predicate.
- **Conclusion:** The test's expectation is correct and the product regressed. Editing the test would mean weakening it.
- **Fix needed in the product:** restore `return propertyName is null ? null : Regex.Replace(propertyName, @"\[.*\]", string.Empty);` in `src/FluentValidation/TestHelper/TestValidationResult.cs`.

I did not run `run_test`, since nothing was edited.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- FluentValidation.Tests.ValidatorTesterTester.Does_not_throw_when_a_failure_has_a_null_property_name: Failed
  Error: System.ArgumentNullException : Value cannot be null. (Parameter 'input')
  Stack: at System.Text.RegularExpressions.ThrowHelper.ThrowArgumentNullException(ExceptionArgument arg)
   at System.Text.RegularExpressions.Regex.Replace(String input, String replacement)
   at FluentValidation.TestHelper.TestValidationResult`1.NormalizePropertyName(String propertyName) in /tmp/tah-ws-6635875764/src/FluentValidation/TestHelper/TestValidationResult.cs:line 115
   at FluentValidation.TestHelper.TestValidationResult`1.<>c__DisplayClass7_0.<ShouldHaveValidationError>b__0(ValidationFailure x) in /tmp/tah-ws-6635875764/src/FluentValidation/TestHelper/TestValidationResult.cs:line 67
   at System.Linq.Enumerable.WhereListIterator`1.MoveNext()
   at System.Linq.Enumerable.<Any>g__WithEnumerator|36_0[TSource](IEnumerable`1 source)
   at System.Linq.Enumerable.Any[TSource](IEnumerable`1 source)
   at FluentValidation.TestHelper.TestValidationResult`1.ShouldHaveValidationError(String propertyName, Boolean shouldNormalizePropertyName) in /tmp/tah-ws-6635875764/src/FluentValidation/TestHelper/TestValidationResult.cs:line 71
   at FluentValidation.TestHelper.TestValidationResult`1.ShouldHaveValidationErrorFor[TProperty](Expression`1 memberAccessor) in /tmp/tah-ws-6635875764/src/Fluen...
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
