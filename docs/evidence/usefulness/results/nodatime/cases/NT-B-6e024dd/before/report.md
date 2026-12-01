## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~NodaTime.Test.Calendars.PersianCalendarSystemTest.ArithmeticLeapYearsRepeatEvery2820Years|FullyQualifiedName~NodaTime.Test.Calendars.PersianCalendarSystemTest.ArithmeticYearEndBefore474|FullyQualifiedName~NodaTime.Test.Calendars.PersianCalendarSystemTest.ArithmeticYearsBefore474`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

The product code is wrong, so I changed nothing.

**Evidence**
- The diff removes the floored modulo in `PersianYearMonthDayCalculator.Arithmetic.IsLeapYear`. It goes from `((offsetYear + 2820) % 2820) + 474` back to `(offsetYear % 2820) + 474`.
- For years 1–473, `offsetYear` is negative. C#'s `%` truncates toward zero, so `cycleYear` comes out below 474. That is outside the 474–3293 cycle the formula `((cycleYear + 38) * 31) % 128 < 31` is defined for.
- I worked year 24 by hand:
  - **Current code:** `offsetYear = -450`, so `cycleYear = 24`. Then `(62 * 31) % 128 = 2`, which is below 31, so it reports a leap year. The test expects non-leap, which matches the failure ("Expected: False, But was: True").
  - **Floored modulo:** `cycleYear = 2844`. Then `(2882 * 31) % 128 = 126`, so it is not a leap year. This agrees with the test and with the 2820-year repetition.
- The wrong leap years shift the new-year dates for years before 474. That explains `ArithmeticYearEndBefore474` getting 30 December 0024 instead of 1 January 0025.
- `ArithmeticLeapYearsRepeatEvery2820Years` also fails, because year 24 and year 2844 now disagree.
- The tests assert the documented property that the arithmetic calendar repeats every 2820 years. They are consistent with each other and with the removed comment, so the test code is not stale.

The fix is to restore the floored modulo in `IsLeapYear`. I did not edit anything.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 8 test(s) passed.
- ArithmeticYearsBefore474(57,False,678,21): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected: False
  But was:  True
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at NodaTime.Test.Calendars.PersianCalendarSystemTest.ArithmeticYearsBefore474(Int32 persianYear, Boolean leap, Int32 gregorianYear, Int32 gregorianDayOfMarch) in /tmp/tah-ws-2aa3218489/src/NodaTime.Test/Calendars/PersianCalendarSystemTest.cs:line 98
   at InvokeStub_PersianCalendarSystemTest.ArithmeticYearsBefore474(Object, Span`1)

1)    at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at NodaTime.Test.Calendars.PersianCalendarSystemTest.ArithmeticYearsBefore474(Int32 persianYear, Boolean leap, Int32 gregorianYear, Int32 gregorianDayOfMarch) in /tmp/tah-ws-2aa3218489/src/NodaTime.Test/Calendars/PersianCalendarSystemTest.cs:line 98
   at InvokeStub_PersianCalendarSystemTest.ArithmeticYearsBefore474(Object, Span`1)
- ArithmeticYearsBefore474(24,False,645,21): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected: False
  But was:  True
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at NodaTime.Test.Calendars.PersianCalendarSystemTest.ArithmeticYearsBefore474(Int32 persianYear, Boolean leap, Int32 gregorianYear, Int32 gregorianDayOfMarch) in /tmp/tah-ws-2aa3218489/src/NodaTime.Test/Calendars/PersianCalendarSystemTest.cs:line 9
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
