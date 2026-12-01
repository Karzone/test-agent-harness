## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~FluentValidation.Tests.ExclusiveBetweenValidatorTests.When_the_to_is_smaller_than_the_from_then_the_validator_should_throw_for_chars|FullyQualifiedName~FluentValidation.Tests.InclusiveBetweenValidatorTests.When_the_to_is_smaller_than_the_from_then_the_validator_should_throw_for_chars`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

The product regressed: `IComparer` only guarantees the sign, so `== -1` is wrong. The test is right.

I made no edits. The change in `src/FluentValidation/Validators/RangeValidator.cs` replaced `comparer.Compare(to, from) < 0` with `comparer.Compare(to, from) == -1`. That change also deleted the comment saying that `IComparer<T>` only guarantees the sign, not the magnitude.

`char` comparison returns the difference between the two values. Comparing `'a'` with `'c'` gives -2, so the new `== -1` check misses it. No exception is thrown for the reversed char range in the inclusive and exclusive validators. The strings test still passes, presumably because string comparison returns -1 for that input.

The tests expect an `ArgumentOutOfRangeException` when `to` is smaller than `from`, which is the intended behaviour. Nothing in the diff suggests that behaviour was deliberately changed. The fix belongs in the product: restore the `< 0` check.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 2 test(s) passed.
- FluentValidation.Tests.ExclusiveBetweenValidatorTests.When_the_to_is_smaller_than_the_from_then_the_validator_should_throw_for_chars: Failed
  Error: Assert.Throws() Failure
Expected: typeof(System.ArgumentOutOfRangeException)
Actual:   (No exception was thrown)
  Stack: at FluentValidation.Tests.ExclusiveBetweenValidatorTests.When_the_to_is_smaller_than_the_from_then_the_validator_should_throw_for_chars() in /tmp/tah-ws-bf9bac1e23/src/FluentValidation.Tests/ExclusiveBetweenValidatorTests.cs:line 133
   at System.RuntimeMethodHandle.InvokeMethod(Object target, Void** arguments, Signature sig, Boolean isConstructor)
   at System.Reflection.MethodBaseInvoker.InvokeWithNoArgs(Object obj, BindingFlags invokeAttr)
- FluentValidation.Tests.InclusiveBetweenValidatorTests.When_the_to_is_smaller_than_the_from_then_the_validator_should_throw_for_chars: Failed
  Error: Assert.Throws() Failure
Expected: typeof(System.ArgumentOutOfRangeException)
Actual:   (No exception was thrown)
  Stack: at FluentValidation.Tests.InclusiveBetweenValidatorTests.When_the_to_is_smaller_than_the_from_then_the_validator_should_throw_for_chars() in /tmp/tah-ws-bf9bac1e23/src/FluentValidation.Tests/InclusiveBetweenValidatorTests.cs:line 128
   at System.RuntimeMethodHandle.InvokeMethod(Object target, Void** arguments, Signature sig, Boolean isConstructor)
   at System.Reflection.MethodBaseInvoker.InvokeWithNoArgs(Object obj, BindingFlags invokeAttr)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
