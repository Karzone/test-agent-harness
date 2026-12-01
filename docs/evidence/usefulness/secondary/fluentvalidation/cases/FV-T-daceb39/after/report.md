## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~FluentValidation.Tests.ScalePrecisionValidatorTests.Scale_precision_should_not_be_valid|FullyQualifiedName~FluentValidation.Tests.ScalePrecisionValidatorTests.Scale_precision_should_not_be_valid_nullable|FullyQualifiedName~FluentValidation.Tests.ScalePrecisionValidatorTests.Scale_precision_should_not_be_valid_when_ignoring_trailing_zeroes|FullyQualifiedName~FluentValidation.Tests.ScalePrecisionValidatorTests.Scale_precision_should_not_be_valid_when_they_are_equal`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (7 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect, so I changed nothing and did not run the tests again.

**What fails.** All four tests check the `{Digits}` and `{ActualScale}` values in the `PrecisionScaleValidator` error message. The validator now reports different numbers from what the tests expect.

| Case | Test expects | Validator reports |
|---|---|---|
| `1565.0M` with `PrecisionScale(4, 2, true)` | "4 digits and 0 decimals" | "6 digits and 2 decimals" |
| `123.456778m` with `PrecisionScale(2, 2, false)` | "3 digits and 6 decimals" | "9 digits and 6 decimals" |
| `123.456778m` with `PrecisionScale(4, 2, false)` | "3 digits and 6 decimals" | "9 digits and 6 decimals" |

**Cause.** `src/FluentValidation/Validators/PrecisionScaleValidator.cs` (lines 79–86) now pads the reported numbers. It sets `printedActualScale = Math.Max(scale, Scale)` and `printedActualPrecision = Math.Max(actualIntegerDigits, 1) + printedActualScale`. It then reports those as `ActualScale` and `Digits`.

**Why I think the new output is wrong.**
- `1565.0M` has no decimals once trailing zeros are ignored, but the message says "2 decimals were found".
- The value `1M` has 0 decimals, but the message would report 2.
- The old values in the tests, which count only the integer-part digits and the real scale, are the ones that match the value being validated. The padded values describe a number that was never supplied.

**Diff.** The visible part of the diff only adds `WhereAsync` and `AsyncFilter` for collection rules, plus Latvian language registration. None of that touches the precision/scale message, so nothing there shows this change was intended. I did not see the rest of the diff, since it was truncated. The docs and `Changelog.txt` don't announce any change to this message either.

The tests are correct, and weakening them would hide a regression. The validator should report the real integer-digit count and the real scale.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 4 test(s) passed.
- FluentValidation.Tests.ScalePrecisionValidatorTests.Scale_precision_should_not_be_valid_when_ignoring_trailing_zeroes: Failed
  Error: Assert.Equal() Failure
Expected: 'Discount' must not be more than 4 digits in total, with allowance for 2 decimals. 4 digits and 0 decimals were found.
Actual:   'Discount' must not be more than 4 digits in total, with allowance for 2 decimals. 6 digits and 2 decimals were found.
  Stack: at FluentValidation.Tests.TestExtensions.ShouldEqual(Object actual, Object expected) in /tmp/tah-ws-0241b5cf98/src/FluentValidation.Tests/TestExtensions.cs:line 27
   at FluentValidation.Tests.ScalePrecisionValidatorTests.Scale_precision_should_not_be_valid_when_ignoring_trailing_zeroes() in /tmp/tah-ws-0241b5cf98/src/FluentValidation.Tests/ScalePrecisionValidatorTests.cs:line 188
   at System.RuntimeMethodHandle.InvokeMethod(Object target, Void** arguments, Signature sig, Boolean isConstructor)
   at System.Reflection.MethodBaseInvoker.InvokeWithNoArgs(Object obj, BindingFlags invokeAttr)
- FluentValidation.Tests.ScalePrecisionValidatorTests.Scale_precision_should_not_be_valid_when_they_are_equal: Failed
  Error: Assert.Equal() Failure
Expected: 'Discount' must not be more than 2 digits in total, with allowance for 2 decimals. 3 digits and 6 decimals were found.
Actual:   'Discount' must not be more than 2 digits in total, with allowance for 2 decimals. 9 digits and 6 decimals were found.
  Stack: at FluentValidation.Tests.Te
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
