## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~NodaTime.Test.PeriodTest.BetweenLocalDateTimes_NotInt64Representable_SubsecondUnits`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (3 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

The mask on the nanoseconds line is wrong, so the product has a defect. The test is correct, and I haven't edited anything.

The failing test is `BetweenLocalDateTimes_NotInt64Representable_SubsecondUnits`. In `Period.Between` (`Period.cs`, line 531), the non-Int64 fallback now calls `UnitsBetween(PeriodUnits.Ticks, TimePeriodField.Nanoseconds)`. The mask should be `PeriodUnits.Nanoseconds`. The helper only computes a field when `mask & units` is non-zero. With the wrong mask, nanoseconds are decided by whether `Ticks` was requested, not `Nanoseconds`. That matches both failures:

- **`Hours | Nanoseconds` case:** `Ticks` isn't requested, so nanoseconds come back as 0. The result is `PT3506328H`, but the expected result is `PT3506328H123n`.
- **`Hours | Ticks` case:** `Ticks` is requested, so a nanosecond component appears even though `Nanoseconds` wasn't requested. The result is `PT3506328H1t23n`, but the expected result is `PT3506328H1t`.

The third case, `Hours | Ticks | Nanoseconds`, still passes because both flags are set.

Nothing in the diff suggests the change was deliberate. The line looks like a copy-paste slip. The fix is to change the mask on line 531 back to `PeriodUnits.Nanoseconds` in the product code.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 1 of 3 test(s) passed.
- BetweenLocalDateTimes_NotInt64Representable_SubsecondUnits(Hours, Nanoseconds,0L,123L): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected: <PT3506328H123n>
  But was:  <PT3506328H>
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at NodaTime.Test.PeriodTest.BetweenLocalDateTimes_NotInt64Representable_SubsecondUnits(PeriodUnits units, Int64 expectedTicks, Int64 expectedNanoseconds) in /tmp/tah-ws-91170a77cb/src/NodaTime.Test/PeriodTest.cs:line 135

1)    at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at NodaTime.Test.PeriodTest.BetweenLocalDateTimes_NotInt64Representable_SubsecondUnits(PeriodUnits units, Int64 expectedTicks, Int64 expectedNanoseconds) in /tmp/tah-ws-91170a77cb/src/NodaTime.Test/PeriodTest.cs:line 135
- BetweenLocalDateTimes_NotInt64Representable_SubsecondUnits(Hours, Ticks,1L,0L): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected: <PT3506328H1t>
  But was:  <PT3506328H1t23n>
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at NodaTime.Test.PeriodTest.BetweenLocalDateTimes_NotInt64Representable_SubsecondUnits(PeriodUnits units, Int64 expectedTicks, Int64 expectedNanoseconds) in /tmp/tah-ws-91170a77cb/src/NodaTime.Test/PeriodTest.cs:line 135
   at InvokeStub_PeriodTest.BetweenLocalDateTimes_NotInt64Representable_SubsecondUnits(Object, Span`1)

1)    at NUnit.Framework.L
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
