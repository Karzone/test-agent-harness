## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~NodaTime.Test.Calendars.BadiCalendarSystemTest.PlusMonths_ToLastMonthOfNextYear`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect: a recent change to `AddMonths` broke month wrap-around, and the test is correct.

The test starts at year 180, month 19, day 1 and adds 19 months. It expects year 181, month 19, day 1.

In `BadiYearMonthDayCalculator.AddMonths`, `nextMonthNum` is 19 + 19 = 38. The month numbers are 1-based, so the wrap-around has to subtract 1 before the divide and modulo, then add it back.

- **Before the diff:** the year was `thisYear + 37/19 = +1`, and the month was `37 % 19 + 1 = 19`. That gives 181/19, which is what the test expects.
- **After the diff:** the year is `thisYear + 38/19 = +2`, and the month is `38 % 19 = 0`. That gives year 182 and month 0, which is an invalid date. The test reports a wrong year; the actual value shown is 0, which matches the invalid month.

The diff removed the `-1` / `+1` adjustment for 1-based months. The result is wrong for any month that lands exactly on a multiple of 19, and the month can come out as 0. Nothing in the diff suggests this was deliberate, so it is not a behaviour change. The test's expectation is valid, so I changed nothing. The fix belongs in the product: restore `(nextMonthNum - 1) / MonthsInYear` and `(nextMonthNum - 1) % MonthsInYear + 1`.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- PlusMonths_ToLastMonthOfNextYear: Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected: 181
  But was:  0
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at NodaTime.Test.Calendars.BadiCalendarSystemTest.PlusMonths_ToLastMonthOfNextYear() in /tmp/tah-ws-0ab3e0197a/src/NodaTime.Test/Calendars/BadiCalendarSystemTest.cs:line 580

1)    at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at NodaTime.Test.Calendars.BadiCalendarSystemTest.PlusMonths_ToLastMonthOfNextYear() in /tmp/tah-ws-0ab3e0197a/src/NodaTime.Test/Calendars/BadiCalendarSystemTest.cs:line 580
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
