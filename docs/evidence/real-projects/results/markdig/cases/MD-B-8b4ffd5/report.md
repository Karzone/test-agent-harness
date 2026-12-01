## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~Markdig.Tests.TestNormalize.AdvancedExtensionsKeepHtml|FullyQualifiedName~Markdig.Tests.TestNormalize.AutoIdentifiersDoNotEmitGeneratedLinkReferenceDefinitionsBesideParsedOnes|FullyQualifiedName~Markdig.Tests.TestNormalize.CustomContainer|FullyQualifiedName~Markdig.Tests.TestNormalize.Footnotes`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (8 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

The product is at fault here, not the test, so I changed nothing.

**What the diff shows.** The change deleted Normalize support for two extensions:
- It removed `NormalizeCustomContainerRenderer` and the `NormalizeRenderer` registration in `CustomContainerExtension.Setup`.
- It removed `NormalizeFootnoteGroupRenderer` and `NormalizeFootnoteLinkRenderer`, and their registration in `FootnoteExtension.Setup`.

The rest of the diff is truncated, so I can't see whether it touched anything else.

**Evidence from the failures.**
- **Footnotes:** `Footnotes(...)` now renders `A B A again\n\n[^b]: \n[^a]: \n[^unused]: \nFirst…`. The `[^a]` references are gone, and the definitions come out as empty stubs with their content after them. The tests expect `[^a]: First\n    \n    ```…`, so the output no longer round-trips.
- **Custom containers:** `CustomContainer(":::: outer arg1 arg2\n::: inner\nText ::inline::\n:::\n::::", …)` now yields just `Text ::inline::`. The `:::` fences and their info and arguments are lost.
- **Link reference definitions:** `AutoIdentifiersDoNotEmitGeneratedLinkReferenceDefinitionsBesideParsedOnes` drops the blank line after a definition: it gives `[foo]: /url\n# Foo`, but the test expects `[foo]: /url\n\n# Foo`. The visible diff doesn't explain this one. I only read `LinkReferenceDefinitionGroupRenderer`, which calls `FinishBlock(false)`, and I can't confirm from the visible diff that this is the cause.
- **HTML test:** `AdvancedExtensionsKeepHtml` also fails, because the footnote and container output is wrong.

**Why it's not a test problem.** These expectations describe sensible, lossless Markdown normalization, and they pass or fail purely on the removed renderers. Editing the expected strings to match the broken output would just hide the regression.

The fix belongs in product code: restore the Normalize renderers and their registrations for footnotes and custom containers, and check the blank-line handling after link reference definitions.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 1 of 14 test(s) passed.
- Footnotes("A[^a] B[^b] A again[^a]\n\n[^b]: Second\n\n    with more\n\n[^a]: First\n\n    ```\n    code\n    ```\n\n[^unused]: Unused","A[^a] B[^b] A again[^a]\n\n[^a]: First\n    \n    ```\n    code\n    ```\n\n[^b]: Second\n    \n    with more"): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected string length 99 but was 77. Strings differ at index 1.
  Expected: "A[^a] B[^b] A again[^a]\n\n[^a]: First\n    \n    ```\n    code\n  ..."
  But was:  "A B A again\n\n[^b]: \n[^a]: \n[^unused]: \nFirst\n\n```\ncode\n```\n\nS..."
  ------------^
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at Markdig.Tests.TestNormalize.AssertNormalizeKeepsHtml(String input, String expected, MarkdownPipeline pipeline) in /tmp/tah-ws-bfc88cf72a/src/Markdig.Tests/TestNormalize.cs:line 165
   at Markdig.Tests.TestNormalize.Footnotes(String input, String expected) in /tmp/tah-ws-bfc88cf72a/src/Markdig.Tests/TestNormalize.cs:line 148
   at InvokeStub_TestNormalize.Footnotes(Object, Span`1)

1)    at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at Markdig.Tests.TestNormalize.AssertNormalizeKeepsHtml(String input, String expected, MarkdownPipeline pipeline) in /tmp/tah-ws-bfc88cf72a/src/Markdig.Tests/TestNormalize.cs:line 165
   at Markdig.Tests.TestNormalize.Footnotes(String input, String expected) in /tmp/tah-ws-bfc88cf72a/src/Markdig.Tests/TestNormalize.cs:line 148
  
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
