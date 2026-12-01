## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~Scriban.Tests.TestParser.A400_builtins|FullyQualifiedName~Scriban.Tests.TestParser.A500_liquid`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (5 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect, so I changed nothing.

The failing template, `430-string.txt`, runs `{{ "test" | string.slice1 (-10) }}` on line 39. In `Slice1`, `start` becomes -6 after adding the text length of 4. The code then sets `length = 1 + (-6) = -5` and calls `text.Substring(start, length)` with it. That throws the error `length ('-5') must be a non-negative value`, which is what the test output shows.

The diff removed this guard from `Slice1` in `StringFunctions.cs`:

```csharp
if (start + length <= 0) { return string.Empty; }
```

The `Slice` function, a few lines above, still has the same guard. Nothing in the diff suggests the new behaviour was intended. It replaces a template that rendered an empty string with an exception, and the test file still expects the empty string. The test is correct. The fix is to restore the guard in `Slice1`, which is product code.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 25 of 27 test(s) passed.
- A400_builtins("400-builtins/430-string.txt"): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected string length 2206 but was 1587. Strings differ at index 0.
  Expected: "4\n0\nTest\nTest\ntest\ntest\nthis-is-a-value\ntest\nitems\nremove:Thi..."
  But was:  "text(39,13) : error : length ('-5') must be a non-negative va..."
  -----------^
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at Scriban.Tests.TextAssert.AreEqual(String expected, String actual, DiffStyle diffStyle, TextWriter output) in /tmp/tah-ws-0cb618a259/src/Scriban.Tests/TextAssert.cs:line 97
   at Scriban.Tests.TextAssert.AreEqual(String expected, String actual) in /tmp/tah-ws-0cb618a259/src/Scriban.Tests/TextAssert.cs:line 26
   at Scriban.Tests.TestParser.AssertTemplate(String expected, String input, ScriptLang lang, Boolean isRoundtripTest, Boolean supportExactRoundtrip, Object model, Boolean specialLiquid, Boolean expectParsingErrorForRountrip, Boolean supportRoundTrip, Boolean testASTInstead) in /tmp/tah-ws-0cb618a259/src/Scriban.Tests/TestParser.cs:line 1248
   at Scriban.Tests.TestParser.TestFile(String inputName, Boolean testASTInstead) in /tmp/tah-ws-0cb618a259/src/Scriban.Tests/TestParser.cs:line 1041
   at Scriban.Tests.TestParser.A400_builtins(String inputName) in /tmp/tah-ws-0cb618a259/src/Scriban.Tests/TestParser.cs:line 722
   at InvokeStub_TestParser.A400_builtins(Object, Span`1)

1)    at NUnit.Fram
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
