## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~NodaTime.Test.Calendars.BadiCalendarSystemTest.PlusMonths_ToLastMonthOfNextYear`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (10 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

The product has a defect, and the test is correct. I changed nothing and did not re-run the test.

**What the test does.** `PlusMonths_ToLastMonthOfNextYear` starts at Badi 180-19-1 and adds 19 months. The expected result is 181-19-1, which is the same month one year later. The first assertion is `Assert.AreEqual(181, result.Year)`.

**What the product does.** The diff changed the year and month wrap-around in `BadiYearMonthDayCalculator.AddMonths`:

- **Before:** `nextYear = thisYear + (nextMonthNum - 1) / 19` and `nextMonthNum = (nextMonthNum - 1) % 19 + 1`. This is the correct formula for 1-based months.
- **After:** `nextYear = thisYear + nextMonthNum / 19` and `nextMonthNum = nextMonthNum % 19`.

**Why the new code is wrong.** Months run from 1 to 19. With month 19 plus 19 months, `nextMonthNum` is 38.

| Formula | Year | Month |
|---|---|---|
| Old | 180 + 37/19 = 181 | 37 % 19 + 1 = 19 |
| New | 180 + 38/19 = 182 | 38 % 19 = 0 |

The new formula gives an invalid month 0. It also advances the year too far whenever the target is month 19, because 19 % 19 is 0 and 19 / 19 is 1.

The "Expected: 181 / But was: 0" in the failure output comes from a failing assertion on the resulting value. The wrong wrap-around logic produced it.

The test asserts the correct calendar behaviour, so editing it would only hide the bug. The fix belongs in the product: restore the `(nextMonthNum - 1)` form of the wrap-around.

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
   at NodaTime.Test.Calendars.BadiCalendarSystemTest.PlusMonths_ToLastMonthOfNextYear() in /tmp/tah-ws-d80af7a3fb/src/NodaTime.Test/Calendars/BadiCalendarSystemTest.cs:line 580

1)    at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at NodaTime.Test.Calendars.BadiCalendarSystemTest.PlusMonths_ToLastMonthOfNextYear() in /tmp/tah-ws-d80af7a3fb/src/NodaTime.Test/Calendars/BadiCalendarSystemTest.cs:line 580
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
