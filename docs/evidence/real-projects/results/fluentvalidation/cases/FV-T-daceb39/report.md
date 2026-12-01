## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~FluentValidation.Tests.ScalePrecisionValidatorTests.Scale_precision_should_not_be_valid|FullyQualifiedName~FluentValidation.Tests.ScalePrecisionValidatorTests.Scale_precision_should_not_be_valid_nullable|FullyQualifiedName~FluentValidation.Tests.ScalePrecisionValidatorTests.Scale_precision_should_not_be_valid_when_ignoring_trailing_zeroes|FullyQualifiedName~FluentValidation.Tests.ScalePrecisionValidatorTests.Scale_precision_should_not_be_valid_when_they_are_equal`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (4 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect, so I changed nothing and did not run `run_test`.

**What fails:** four `ScalePrecisionValidatorTests` fail. They compare the `{Digits}` and `{ActualScale}` values in the error message, and `{Digits}` is wrong in each case. The shared English template is "…{Digits} digits and {ActualScale} decimals were found."

| Input | Test expects | Product returns |
|---|---|---|
| 123.456778 with precision 4, scale 2 | "3 digits and 6 decimals" | "9 digits and 6 decimals" |
| the trailing-zeroes case (value not visible in the output, only the error text) | "4 digits and 0 decimals" | "6 digits and 2 decimals" |

The ignore-trailing-zeroes failure shows the scale is wrong as well.

**Cause:** in `src/FluentValidation/Validators/PrecisionScaleValidator.cs`, `IsValid` has been changed to pad the reported numbers:
- `printedActualScale = Math.Max(scale, Scale)` replaces the real scale, so the message reports 2 decimals for a value with 0.
- `printedActualPrecision = Math.Max(actualIntegerDigits, 1) + printedActualScale` replaces the integer digit count, so the message reports 9 digits for 123.456778, which has 3 integer digits.

The code comment calls this "right-padding with zeros".

**Why I blame the product:**
- The tests are internally consistent. Every expected message reports the actual integer digit count and the actual scale: "0 digits and 3 decimals" for 0.003, and "1 digits and 0 decimals" for a whole number with precision 2, scale 2.
- The `Changelog.txt` entry "Fix scale precision error message when digits is calculated as negative (#1790)" only calls for clamping the digit count at 0. It does not call for padding.
- Only the padded values in the message are wrong. The validity decision (`scale > Scale || actualIntegerDigits > expectedIntegerDigits`) is correct, so the validator still rejects the right values.

Editing the expected messages to match the padded output would mean rewriting expected values, which I am not allowed to do. The right fix is in the product: report `Digits` as the actual integer digits (clamped at 0) and `ActualScale` as the real scale.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 4 test(s) passed.
- FluentValidation.Tests.ScalePrecisionValidatorTests.Scale_precision_should_not_be_valid_when_ignoring_trailing_zeroes: Failed
  Error: Assert.Equal() Failure
Expected: 'Discount' must not be more than 4 digits in total, with allowance for 2 decimals. 4 digits and 0 decimals were found.
Actual:   'Discount' must not be more than 4 digits in total, with allowance for 2 decimals. 6 digits and 2 decimals were found.
  Stack: at FluentValidation.Tests.TestExtensions.ShouldEqual(Object actual, Object expected) in /tmp/tah-ws-61c4fcb088/src/FluentValidation.Tests/TestExtensions.cs:line 27
   at FluentValidation.Tests.ScalePrecisionValidatorTests.Scale_precision_should_not_be_valid_when_ignoring_trailing_zeroes() in /tmp/tah-ws-61c4fcb088/src/FluentValidation.Tests/ScalePrecisionValidatorTests.cs:line 188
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
