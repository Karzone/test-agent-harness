## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~Scriban.Tests.TestParser.A400_builtins|FullyQualifiedName~Scriban.Tests.TestParser.A500_liquid`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (12 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

The product code changed, and the test is correct. I changed nothing.

**What the test checks:** `430-string.txt` runs `string.slice1` with out-of-range negative starts. The cases are `(-5) 3`, `(-10) 3` and `(-6) 3`.

**What changed in the product:** The diff removes this guard from `StringFunctions.Slice1`:

```csharp
if (start + length <= 0) { return string.Empty; }
```

That guard sat inside the `if (start < 0)` branch.

**Why that breaks things:**
- Without the guard, a start far enough before the beginning of the string leaves `length = length + start` negative. For example, `"test" | string.slice1 (-10) 3` gives start = -6 and length = -3.
- That negative length then reaches `text.Substring(start, length)`, which throws.
- The rendered output starts with a `length ('-5') must be a non-negative va…` error instead of the expected `4\n0\nTest…`. That is why the actual string is 1587 characters against 2206 expected, and why the strings differ at index 0.

**Corroboration:** The sibling `Slice` method, at about line 786, still has the same `start + length <= 0` guard and returns an empty string. So the guard is intended behavior, and removing it from `Slice1` is a regression. The expected output is unchanged and describes sensible behavior: an out-of-range slice gives an empty string rather than an exception.

The fix is to restore the `if (start + length <= 0) return string.Empty;` check in `Slice1`.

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
   at Scriban.Tests.TextAssert.AreEqual(String expected, String actual, DiffStyle diffStyle, TextWriter output) in /tmp/tah-ws-57a2fc0a07/src/Scriban.Tests/TextAssert.cs:line 97
   at Scriban.Tests.TextAssert.AreEqual(String expected, String actual) in /tmp/tah-ws-57a2fc0a07/src/Scriban.Tests/TextAssert.cs:line 26
   at Scriban.Tests.TestParser.AssertTemplate(String expected, String input, ScriptLang lang, Boolean isRoundtripTest, Boolean supportExactRoundtrip, Object model, Boolean specialLiquid, Boolean expectParsingErrorForRountrip, Boolean supportRoundTrip, Boolean testASTInstead) in /tmp/tah-ws-57a2fc0a07/src/Scriban.Tests/TestParser.cs:line 1248
   at Scriban.Tests.TestParser.TestFile(String inputName, Boolean testASTInstead) in /tmp/tah-ws-57a2fc0a07/src/Scriban.Tests/TestParser.cs:line 1041
   at Scriban.Tests.TestParser.A400_builtins(String inputName) in /tmp/tah-ws-57a2fc0a07/src/Scriban.Tests/TestParser.cs:line 722
   at InvokeStub_TestParser.A400_builtins(Object, Span`1)

1)    at NUnit.Fram
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
