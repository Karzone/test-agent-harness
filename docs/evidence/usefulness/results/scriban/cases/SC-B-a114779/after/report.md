## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~Scriban.Tests.TestParser.A400_builtins`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (5 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect. The test is right and the product regressed.

- **What changed:** `DateTimeFunctions.ParseToString` used to format its output with the shared `FormatDateTime` helper. That helper handles Scriban's `%`-style patterns, the same way `date.to_string` does. The diff removed `FormatDateTime`. `ParseToString` now calls `ParseCustomFormat` and then `DateTime.ToString(...)`.
- **Why that breaks:** `ParseCustomFormat` is meant for parsing input. It turns `%` specifiers into .NET custom format strings, and it throws `The pattern %j is not supported for the parse method` for specifiers with no .NET equivalent. That is the exact error in the failing output, at line 59 of `440-date.txt` (`date.parse_to_string '%j'`).
- **Other broken cases:** Literal text in the pattern is now treated as .NET format characters. For example, `'Day %d of %B'` would turn the `D`, `a` and `y` of "Day" into .NET specifiers, where `y` is the year. `440-date.out.txt` expects `Day 05 of January` and `005`.
- **Why it isn't intended:**
  - Neither the test nor its expected output was changed.
  - The documented `date.parse_to_string` behaviour (`%b %d, %y` and so on) is the same Scriban formatting used by `to_string`.
  - The diff has no sign of a deliberate change to output semantics. It looks like an accidental refactor, and it leaves a stray blank line before the closing brace.

I made no edits. The fix belongs in the product: `ParseToString` should go back to the `FormatDateTime` path for output formatting.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 8 of 9 test(s) passed.
- A400_builtins("400-builtins/440-date.txt"): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected string length 431 but was 1594. Strings differ at index 0.
  Expected: " 05 Jan 2016\n 06 Jan 2016\n 05 Feb 2016\n 05 Jan 2017\n\n\n2016\n1\n..."
  But was:  "text(59,19) : error : The pattern %j is not supported for the..."
  -----------^
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at Scriban.Tests.TextAssert.AreEqual(String expected, String actual, DiffStyle diffStyle, TextWriter output) in /tmp/tah-ws-55601f9c44/src/Scriban.Tests/TextAssert.cs:line 97
   at Scriban.Tests.TextAssert.AreEqual(String expected, String actual) in /tmp/tah-ws-55601f9c44/src/Scriban.Tests/TextAssert.cs:line 26
   at Scriban.Tests.TestParser.AssertTemplate(String expected, String input, ScriptLang lang, Boolean isRoundtripTest, Boolean supportExactRoundtrip, Object model, Boolean specialLiquid, Boolean expectParsingErrorForRountrip, Boolean supportRoundTrip, Boolean testASTInstead) in /tmp/tah-ws-55601f9c44/src/Scriban.Tests/TestParser.cs:line 1220
   at Scriban.Tests.TestParser.TestFile(String inputName, Boolean testASTInstead) in /tmp/tah-ws-55601f9c44/src/Scriban.Tests/TestParser.cs:line 1013
   at Scriban.Tests.TestParser.A400_builtins(String inputName) in /tmp/tah-ws-55601f9c44/src/Scriban.Tests/TestParser.cs:line 722
   at InvokeStub_TestParser.A400_builtins(Object, Span`1)

1)    at NUnit.Framework.
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
