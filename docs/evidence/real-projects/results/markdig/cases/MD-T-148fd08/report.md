## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~Markdig.Tests.TestSourcePosition.TestDefinitionList|FullyQualifiedName~Markdig.Tests.TestSourcePosition.TestDefinitionList2`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (6 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

**Finding: product defect. I changed nothing.**

The two failures are `TestDefinitionList` and `TestDefinitionList2`. In both, the first `definitionitem` span now starts at 0 where the tests expect 3. The source is `a0\n:   1234`, so index 3 is the `:` that opens the definition.

**Cause.** The diff to `DefinitionListParser.TryOpen` changed the item's span start:
```
- Span = new SourceSpan(startPosition, processor.Line.End),
+ Span = new SourceSpan(paragraphBlock.Span.Start, processor.Line.End),
```
`startPosition` is the position of the `:` marker. The span now starts at the term paragraph, on the previous line.

**Why I think the product is wrong:**
- The item's own `Line` and `Column` still describe the `:` line: `( 1, 0)`. Its span now starts on line 0, so the two disagree.
- The second definition item in `TestDefinitionList2` is built with `startPosition` and reports `12-20`, which is the `:` marker. After this change, the first and second items measure their start differently.
- The term is already a separate child block spanning `0-1`. Pulling the item's start back to the term's start duplicates that coverage and no longer marks where the definition begins.
- The tests still expect `3-10`, the established behaviour. Changing those expected values to `0-10` would mean rewriting an expected value to match the new output. That isn't allowed, and nothing indicates the old expectation was wrong.

**Fix to make in the product.** Restore `startPosition` in `DefinitionListParser.TryOpen` for the item span. The list's own span can keep starting at the paragraph start, since the test expects `0-20` and `0-10` for the list and those pass.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 2 test(s) passed.
- TestDefinitionList2: Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  String lengths are both 248. Strings differ at index 53.
  Expected: "definitionlist ( 0, 0)  0-20\ndefinitionitem ( 1, 0)  3-10\ndef..."
  But was:  "definitionlist ( 0, 0)  0-20\ndefinitionitem ( 1, 0)  0-10\ndef..."
  -----------------------------------------------------------------^
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at Markdig.Tests.TextAssert.AreEqual(String expectedValue, String actualValue, DiffStyle diffStyle, TextWriter output) in /tmp/tah-ws-22c608f77c/src/Markdig.Tests/TextAssert.cs:line 86
   at Markdig.Tests.TextAssert.AreEqual(String expectedValue, String actualValue) in /tmp/tah-ws-22c608f77c/src/Markdig.Tests/TextAssert.cs:line 22
   at Markdig.Tests.TestSourcePosition.Check(String text, String expectedResult, String extensions, Boolean trackTrivia) in /tmp/tah-ws-22c608f77c/src/Markdig.Tests/TestSourcePosition.cs:line 991
   at Markdig.Tests.TestSourcePosition.TestDefinitionList2() in /tmp/tah-ws-22c608f77c/src/Markdig.Tests/TestSourcePosition.cs:line 595

1)    at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at Markdig.Tests.TextAssert.AreEqual(String expectedValue, String actualValue, DiffStyle diffStyle, TextWriter output) in /tmp/tah-ws-22c608f77c/src/Markdig.Tests/TextAssert.cs:line 86
   at Markdig.Tests.TextAssert.AreEqual(String expectedValue, St
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
