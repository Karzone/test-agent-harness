## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~Scriban.Tests.TestDateParseCulturePatterns.ParseCombinedStandardPatterns|FullyQualifiedName~Scriban.Tests.TestParser.A400_builtins`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (10 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

The product change broke date parsing, and the tests are correct, so I changed nothing.

**What the diff did.** The diff to `DateTimeFunctions.ParseCustomFormat` removed two things:
- The up-front scan that finds `%g` anywhere in the pattern and switches to invariant culture for the whole pattern.
- `ExpandStandardFormat`, which turned `%x` and `%X` into the culture's `ShortDatePattern` and `LongTimePattern`.

**Why that breaks parsing.** `%x` and `%X` now put the bare standard specifiers `"d"` and `"T"` into the combined pattern. Inside a larger pattern like `"d T"`, `d` means day-of-month and `T` is a literal. `TryParseExact` therefore fails, and `ParseDateTime` returns `default(DateTime)`. That is the `0001-01-01 00:00:00` in the failures.

**Why the tests are right.**
- `TestDateParseCulturePatterns` covers `%x %X` with fr-FR and de-DE input. It also covers `%g` in any position, which now has to come before the pattern is expanded.
- `440-date.txt` line 57 parses `'01/05/2016 21:22:23' '%x %X'`, and its expected output line is unchanged.
- The `date.parse` documentation in `site/docs/builtins/date.md` still says `%x` and `%X` can be combined and that `%g` applies to the whole pattern.

Nothing in the change updates the tests or the docs to match, so the behaviour was not changed on purpose. This is a regression in the product.

The fix belongs in `DateTimeFunctions.cs`: restore the `%g` pre-scan and `ExpandStandardFormat`.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 8 of 14 test(s) passed.
- ParseCombinedStandardPatterns("%x %X","05/01/2016 21:22:23","fr-FR"): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  String lengths are both 19. Strings differ at index 0.
  Expected: "2016-01-05 21:22:23"
  But was:  "0001-01-01 00:00:00"
  -----------^
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at Scriban.Tests.TextAssert.AreEqual(String expected, String actual, DiffStyle diffStyle, TextWriter output) in /tmp/tah-ws-6c33d562a4/src/Scriban.Tests/TextAssert.cs:line 97
   at Scriban.Tests.TextAssert.AreEqual(String expected, String actual) in /tmp/tah-ws-6c33d562a4/src/Scriban.Tests/TextAssert.cs:line 26
   at Scriban.Tests.TestParser.AssertTemplate(String expected, String input, ScriptLang lang, Boolean isRoundtripTest, Boolean supportExactRoundtrip, Object model, Boolean specialLiquid, Boolean expectParsingErrorForRountrip, Boolean supportRoundTrip, Boolean testASTInstead) in /tmp/tah-ws-6c33d562a4/src/Scriban.Tests/TestParser.cs:line 1220
   at Scriban.Tests.TestDateParseCulturePatterns.ParseCombinedStandardPatterns(String pattern, String text, String culture) in /tmp/tah-ws-6c33d562a4/src/Scriban.Tests/TestDateParseCulturePatterns.cs:line 26
   at InvokeStub_TestDateParseCulturePatterns.ParseCombinedStandardPatterns(Object, Span`1)

1)    at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at Scriban.Tests.TextAssert.AreEqual(String expected, Str
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
