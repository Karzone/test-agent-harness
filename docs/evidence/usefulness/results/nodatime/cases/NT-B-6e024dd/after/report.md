## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~NodaTime.Test.Calendars.PersianCalendarSystemTest.ArithmeticLeapYearsRepeatEvery2820Years|FullyQualifiedName~NodaTime.Test.Calendars.PersianCalendarSystemTest.ArithmeticYearEndBefore474|FullyQualifiedName~NodaTime.Test.Calendars.PersianCalendarSystemTest.ArithmeticYearsBefore474`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

The product code regressed, and the tests are correct. I changed nothing.

The diff to `PersianYearMonthDayCalculator.Arithmetic.IsLeapYear` replaced `((offsetYear + 2820) % 2820) + 474` with `(offsetYear % 2820) + 474`. It also deleted the comment that explained why. For years 1–473, `offsetYear` is negative. C#'s `%` truncates towards zero, so `cycleYear` falls below 474 and outside the 474–3293 range that the leap-year formula is defined for. Those years therefore get the wrong leap status.

The failures match this:
- Year 24 is reported as leap when it should not be.
- Years 25 and 58 are reported as non-leap when they should be leap.
- `ArithmeticLeapYearsRepeatEvery2820Years` fails at year 24, because the 2820-year periodicity no longer holds.
- `ArithmeticYearEndBefore474` fails for the same reason, since it relies on year 24 being non-leap and year 25 leap.

The tests encode the intended behaviour: the arithmetic calendar repeats every 2820 years, including before year 474. Nothing in the diff shows a deliberate change to that behaviour. It looks like a lost guard. The fix belongs in the product: restore the floored modulo `((offsetYear + 2820) % 2820) + 474`.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 8 test(s) passed.
- ArithmeticYearsBefore474(25,True,646,21): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected: True
  But was:  False
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at NodaTime.Test.Calendars.PersianCalendarSystemTest.ArithmeticYearsBefore474(Int32 persianYear, Boolean leap, Int32 gregorianYear, Int32 gregorianDayOfMarch) in /tmp/tah-ws-ab8b7a6e85/src/NodaTime.Test/Calendars/PersianCalendarSystemTest.cs:line 98
   at InvokeStub_PersianCalendarSystemTest.ArithmeticYearsBefore474(Object, Span`1)

1)    at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at NodaTime.Test.Calendars.PersianCalendarSystemTest.ArithmeticYearsBefore474(Int32 persianYear, Boolean leap, Int32 gregorianYear, Int32 gregorianDayOfMarch) in /tmp/tah-ws-ab8b7a6e85/src/NodaTime.Test/Calendars/PersianCalendarSystemTest.cs:line 98
   at InvokeStub_PersianCalendarSystemTest.ArithmeticYearsBefore474(Object, Span`1)
- ArithmeticYearsBefore474(58,True,679,21): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected: True
  But was:  False
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at NodaTime.Test.Calendars.PersianCalendarSystemTest.ArithmeticYearsBefore474(Int32 persianYear, Boolean leap, Int32 gregorianYear, Int32 gregorianDayOfMarch) in /tmp/tah-ws-ab8b7a6e85/src/NodaTime.Test/Calendars/PersianCalendarSystemTest.cs:line 98

...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
