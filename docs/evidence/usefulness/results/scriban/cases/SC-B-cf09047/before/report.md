## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~Scriban.Tests.TestDateParseCulturePatterns.ParseCombinedStandardPatterns|FullyQualifiedName~Scriban.Tests.TestParser.A400_builtins`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (10 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

The product code is wrong and the tests are right, so I changed nothing.

The recent change to `src/Scriban/Functions/DateTimeFunctions.cs` removed two behaviours from `ParseCustomFormat`:
- **Culture-dependent standard formats:** `ExpandStandardFormat` is gone. `%x` and `%X` now go into the pattern as the bare strings `"d"` and `"T"`. Those are .NET standard format specifiers, and they only work when they are the whole format string. In a combined pattern like `%x %X` they become `"d T"`. That is a custom pattern meaning day-of-month, space, and a literal `T`. The parse fails and returns `DateTime.MinValue`.
- **Position-independent `%g`:** The pre-scan that made `%g` (invariant culture) apply to the whole pattern is gone. It now only takes effect from the point where it appears, so `%x %X%g` expands `%x` and `%X` using the wrong culture.

Evidence from the failures:
- `ParseCombinedStandardPatterns("%x %X%g", "01/05/2016 21:22:23", "fr-FR")` returns `0001-01-01 00:00:00` instead of `2016-01-05 21:22:23`.
- `A400_builtins` line 54, `date.parse '01/05/2016 21:22:23' '%x %X'`, gives year `1` instead of `2016`. The next line, which parses the output of `to_string '%x %X'` back with `'%x %X'`, gives `01 Jan 0001` instead of `05 Jan 2016`.

The test expectations are reasonable. A format that was documented and worked, combining `%x` and `%X` and applying `%g` to the whole pattern, now fails to parse. The change also deleted the doc comments that described this behaviour. Nothing in the tests is out of date or badly written. The fix belongs in the product: restore `ExpandStandardFormat` and the `%g` pre-scan.

The other 8 cases in the run passed.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 8 of 14 test(s) passed.
- A400_builtins("400-builtins/440-date.txt"): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected string length 449 but was 446. Strings differ at index 368.
  Expected: "...2025-09-22 19:10.\nMar 14, 16\n2016\n 05 Jan 2016\nDay 05 of J..."
  But was:  "...2025-09-22 19:10.\nMar 14, 16\n1\n 01 Jan 0001\nDay 05 of Janu..."
  ---------------------------------------------^
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at Scriban.Tests.TextAssert.AreEqual(String expected, String actual, DiffStyle diffStyle, TextWriter output) in /tmp/tah-ws-60de487c4f/src/Scriban.Tests/TextAssert.cs:line 97
   at Scriban.Tests.TextAssert.AreEqual(String expected, String actual) in /tmp/tah-ws-60de487c4f/src/Scriban.Tests/TextAssert.cs:line 26
   at Scriban.Tests.TestParser.AssertTemplate(String expected, String input, ScriptLang lang, Boolean isRoundtripTest, Boolean supportExactRoundtrip, Object model, Boolean specialLiquid, Boolean expectParsingErrorForRountrip, Boolean supportRoundTrip, Boolean testASTInstead) in /tmp/tah-ws-60de487c4f/src/Scriban.Tests/TestParser.cs:line 1220
   at Scriban.Tests.TestParser.TestFile(String inputName, Boolean testASTInstead) in /tmp/tah-ws-60de487c4f/src/Scriban.Tests/TestParser.cs:line 1013
   at Scriban.Tests.TestParser.A400_builtins(String inputName) in /tmp/tah-ws-60de487c4f/src/Scriban.Tests/TestParser.cs:line 722
   at InvokeStub_TestParser.A400_builtins(Object
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
