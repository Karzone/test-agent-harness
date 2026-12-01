## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~Scriban.Tests.TestParser.A400_builtins`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (7 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

**Product defect. I changed nothing.**

- **What fails:** `date.parse_to_string '%j'` at line 59 of `440-date.txt` throws "The pattern %j is not supported for the parse method". The test expects `005`.
- **Cause:** The diff changes the output side of `parse_to_string` in `DateTimeFunctions.cs`. It used to call `FormatDateTime(...)`, the strftime formatter that handles every specifier, including `%j`. It now sends `output_pattern` through `ParseCustomFormat` and then calls `DateTime.ToString`.
- **Why that breaks `%j`:** `ParseCustomFormat` is the helper for the parse direction. It converts strftime specifiers into .NET custom formats. Specifiers with no .NET equivalent, such as `%j`, `%C`, `%u` and `%U`, are registered in `Formats` with a `null` custom-format string. For those it throws the "not supported for the parse method" error. That restriction makes sense when parsing input, but not when formatting output.
- **The test is correct:** The expected output (`005`) matches the documented behaviour. The docs list `%j` as "Day of the year (001..366)", and `date.to_string '%g%j'` still yields `005`. Only the `parse_to_string` output path regressed.
- **Likely fix (product side):** Restore `FormatDateTime(datetime.Value, output_pattern ?? DefaultFormat, outputCulture)` for the output formatting.

The other 8 test cases pass, and the failure is a runtime exception in product code, not an environment or connectivity problem.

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
   at Scriban.Tests.TextAssert.AreEqual(String expected, String actual, DiffStyle diffStyle, TextWriter output) in /tmp/tah-ws-24a57f3a61/src/Scriban.Tests/TextAssert.cs:line 97
   at Scriban.Tests.TextAssert.AreEqual(String expected, String actual) in /tmp/tah-ws-24a57f3a61/src/Scriban.Tests/TextAssert.cs:line 26
   at Scriban.Tests.TestParser.AssertTemplate(String expected, String input, ScriptLang lang, Boolean isRoundtripTest, Boolean supportExactRoundtrip, Object model, Boolean specialLiquid, Boolean expectParsingErrorForRountrip, Boolean supportRoundTrip, Boolean testASTInstead) in /tmp/tah-ws-24a57f3a61/src/Scriban.Tests/TestParser.cs:line 1220
   at Scriban.Tests.TestParser.TestFile(String inputName, Boolean testASTInstead) in /tmp/tah-ws-24a57f3a61/src/Scriban.Tests/TestParser.cs:line 1013
   at Scriban.Tests.TestParser.A400_builtins(String inputName) in /tmp/tah-ws-24a57f3a61/src/Scriban.Tests/TestParser.cs:line 722
   at InvokeStub_TestParser.A400_builtins(Object, Span`1)

1)    at NUnit.Framework.
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
