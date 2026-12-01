## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~FluentValidation.Tests.ExclusiveBetweenValidatorTests.When_the_to_is_smaller_than_the_from_then_the_validator_should_throw_for_chars|FullyQualifiedName~FluentValidation.Tests.InclusiveBetweenValidatorTests.When_the_to_is_smaller_than_the_from_then_the_validator_should_throw_for_chars`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

Product regression: the comparison `== -1` is wrong, since IComparer only guarantees the sign. The test is right, and the diff removed the explanatory comment along with the correct `< 0` check.

No edits made.

The constructor in `RangeValidator.cs` now throws only when `comparer.Compare(to, from) == -1`. `IComparer<T>` only guarantees the sign of the result, not the magnitude. `char.CompareTo` returns the difference between the two characters, so comparing `'a'` with `'c'` gives -2. That value doesn't equal -1, so no `ArgumentOutOfRangeException` is thrown for reversed char ranges. The two failing tests (inclusive and exclusive, for chars) expose this. The fix is to restore `< 0` in the product code.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 2 test(s) passed.
- FluentValidation.Tests.ExclusiveBetweenValidatorTests.When_the_to_is_smaller_than_the_from_then_the_validator_should_throw_for_chars: Failed
  Error: Assert.Throws() Failure
Expected: typeof(System.ArgumentOutOfRangeException)
Actual:   (No exception was thrown)
  Stack: at FluentValidation.Tests.ExclusiveBetweenValidatorTests.When_the_to_is_smaller_than_the_from_then_the_validator_should_throw_for_chars() in /tmp/tah-ws-79bf32abfd/src/FluentValidation.Tests/ExclusiveBetweenValidatorTests.cs:line 133
   at System.RuntimeMethodHandle.InvokeMethod(Object target, Void** arguments, Signature sig, Boolean isConstructor)
   at System.Reflection.MethodBaseInvoker.InvokeWithNoArgs(Object obj, BindingFlags invokeAttr)
- FluentValidation.Tests.InclusiveBetweenValidatorTests.When_the_to_is_smaller_than_the_from_then_the_validator_should_throw_for_chars: Failed
  Error: Assert.Throws() Failure
Expected: typeof(System.ArgumentOutOfRangeException)
Actual:   (No exception was thrown)
  Stack: at FluentValidation.Tests.InclusiveBetweenValidatorTests.When_the_to_is_smaller_than_the_from_then_the_validator_should_throw_for_chars() in /tmp/tah-ws-79bf32abfd/src/FluentValidation.Tests/InclusiveBetweenValidatorTests.cs:line 128
   at System.RuntimeMethodHandle.InvokeMethod(Object target, Void** arguments, Signature sig, Boolean isConstructor)
   at System.Reflection.MethodBaseInvoker.InvokeWithNoArgs(Object obj, BindingFlags invokeAttr)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
