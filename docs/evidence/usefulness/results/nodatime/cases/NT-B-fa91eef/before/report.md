## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~NodaTime.Test.PeriodTest.BetweenLocalDateTimes_NotInt64Representable_SubsecondUnits`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect, so I changed nothing and didn't re-run the test.

**Evidence:** the change in `Period.cs` made the nanoseconds calculation in `Period.Between(LocalDateTime, LocalDateTime, units)` check the wrong flag:

```csharp
nanoseconds = UnitsBetween(PeriodUnits.Ticks, TimePeriodField.Nanoseconds);
```

It was previously `UnitsBetween(PeriodUnits.Nanoseconds, TimePeriodField.Nanoseconds)`. `UnitsBetween` only computes a unit if the matching flag is in the requested `units`. After the change, the nanosecond value is gated on the `Ticks` flag instead of the `Nanoseconds` flag.

The two failing cases show this exactly:
- **`Hours | Nanoseconds`:** the nanoseconds are never computed because `Ticks` isn't requested. The result is `PT3506328H` and the test expects `PT3506328H123n`.
- **`Hours | Ticks`:** the nanoseconds are computed even though `Nanoseconds` wasn't requested. The result is `PT3506328H1t23n` and the test expects `PT3506328H1t`.

The third case (`Hours | Ticks | Nanoseconds`) passes only because both flags are set.

The test is correct. Requesting a subset of units should return only those units, and the expected values (123 ns, or 1 tick plus 23 ns) follow from the 123 ns offset in the test. The fix is to revert that line to `PeriodUnits.Nanoseconds` in `src/NodaTime/Period.cs`. That is product code, which I'm not allowed to change.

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
   at NodaTime.Test.PeriodTest.BetweenLocalDateTimes_NotInt64Representable_SubsecondUnits(PeriodUnits units, Int64 expectedTicks, Int64 expectedNanoseconds) in /tmp/tah-ws-b728db8de2/src/NodaTime.Test/PeriodTest.cs:line 135

1)    at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at NodaTime.Test.PeriodTest.BetweenLocalDateTimes_NotInt64Representable_SubsecondUnits(PeriodUnits units, Int64 expectedTicks, Int64 expectedNanoseconds) in /tmp/tah-ws-b728db8de2/src/NodaTime.Test/PeriodTest.cs:line 135
- BetweenLocalDateTimes_NotInt64Representable_SubsecondUnits(Hours, Ticks,1L,0L): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected: <PT3506328H1t>
  But was:  <PT3506328H1t23n>
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at NodaTime.Test.PeriodTest.BetweenLocalDateTimes_NotInt64Representable_SubsecondUnits(PeriodUnits units, Int64 expectedTicks, Int64 expectedNanoseconds) in /tmp/tah-ws-b728db8de2/src/NodaTime.Test/PeriodTest.cs:line 135
   at InvokeStub_PeriodTest.BetweenLocalDateTimes_NotInt64Representable_SubsecondUnits(Object, Span`1)

1)    at NUnit.Framework.L
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
