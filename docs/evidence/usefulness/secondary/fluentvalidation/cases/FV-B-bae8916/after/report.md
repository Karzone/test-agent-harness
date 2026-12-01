## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~FluentValidation.Tests.ValidatorTesterTester.Does_not_throw_when_a_failure_has_a_null_property_name`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

The null guard in `NormalizePropertyName` was removed, and that is what breaks this test. This is a product defect, so I changed nothing.

- **Before the diff:** `NormalizePropertyName` was `propertyName is null ? null : Regex.Replace(...)`.
- **After the diff:** it calls `Regex.Replace(propertyName, ...)` directly.
- **What fails:** `ShouldHaveValidationErrorFor` normalizes `x.PropertyName` for every failure. A failure with a null `PropertyName` now makes `Regex.Replace` throw `ArgumentNullException (Parameter 'input')`.
- **Why the test is right:** the test `Does_not_throw_when_a_failure_has_a_null_property_name` expects this case to be handled. The code around line 68 also treats a null or empty property name as valid input (`string.IsNullOrEmpty(x.PropertyName)`).

The fix is to restore the null check in `src/FluentValidation/TestHelper/TestValidationResult.cs`. I didn't make that edit because only test code may be changed here. I also didn't run `run_test`, since there was no change to verify.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- FluentValidation.Tests.ValidatorTesterTester.Does_not_throw_when_a_failure_has_a_null_property_name: Failed
  Error: System.ArgumentNullException : Value cannot be null. (Parameter 'input')
  Stack: at System.Text.RegularExpressions.ThrowHelper.ThrowArgumentNullException(ExceptionArgument arg)
   at System.Text.RegularExpressions.Regex.Replace(String input, String replacement)
   at FluentValidation.TestHelper.TestValidationResult`1.NormalizePropertyName(String propertyName) in /tmp/tah-ws-847ab1d9a3/src/FluentValidation/TestHelper/TestValidationResult.cs:line 115
   at FluentValidation.TestHelper.TestValidationResult`1.<>c__DisplayClass7_0.<ShouldHaveValidationError>b__0(ValidationFailure x) in /tmp/tah-ws-847ab1d9a3/src/FluentValidation/TestHelper/TestValidationResult.cs:line 67
   at System.Linq.Enumerable.WhereListIterator`1.MoveNext()
   at System.Linq.Enumerable.<Any>g__WithEnumerator|36_0[TSource](IEnumerable`1 source)
   at System.Linq.Enumerable.Any[TSource](IEnumerable`1 source)
   at FluentValidation.TestHelper.TestValidationResult`1.ShouldHaveValidationError(String propertyName, Boolean shouldNormalizePropertyName) in /tmp/tah-ws-847ab1d9a3/src/FluentValidation/TestHelper/TestValidationResult.cs:line 71
   at FluentValidation.TestHelper.TestValidationResult`1.ShouldHaveValidationErrorFor[TProperty](Expression`1 memberAccessor) in /tmp/tah-ws-847ab1d9a3/src/Fluen...
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
