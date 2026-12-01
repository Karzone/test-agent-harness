## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~Markdig.Tests.TestNormalize.AdvancedExtensionsKeepHtml|FullyQualifiedName~Markdig.Tests.TestNormalize.AutoIdentifiersDoNotEmitGeneratedLinkReferenceDefinitionsBesideParsedOnes|FullyQualifiedName~Markdig.Tests.TestNormalize.CustomContainer|FullyQualifiedName~Markdig.Tests.TestNormalize.Footnotes`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (7 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect. I changed nothing.

The change deleted `NormalizeCustomContainerRenderer`, `NormalizeFootnoteGroupRenderer` and `NormalizeFootnoteLinkRenderer`. It also removed their registration in `CustomContainerExtension.Setup` and `FootnoteExtension.Setup`. The change does not replace them with anything else. The normalize renderer folder has no fallback for these block types.

Without those renderers, `Markdown.Normalize` loses or garbles content:
- `::: note\nHello\n:::\n\n# Foo` now normalizes to `Hello# Foo`. The fences and info are gone, and the heading is glued onto the paragraph.
- `:::\n:::` normalizes to an empty string.
- `Text[^1]\n\n[^1]: Hello\n\n# Foo` normalizes to `Text\n\n[^1]: \n# Foo\n\nHello`. The footnote reference disappears and the definition is split from its body.
- `[foo]: /url\n\nSee [foo] and[^1].\n\n[^1]: Note` normalizes to `[foo]: /url\n[^1]: \nSee [foo] and.\n\nNote`.

The tests also check that the HTML of the normalized output matches the HTML of the input. The `AdvancedExtensionsKeepHtml` failure shows this: `<p>Hello# Foo</p>` where `<div class="note">…<h1>` was expected. Normalize is meant to preserve meaning, so the old expected values are correct and the product is regressing. Nothing in the diff shows a deliberate decision to drop normalize support for these extensions.

The fix belongs in the product: restore the three renderers and their registrations, or provide equivalent ones.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 1 of 14 test(s) passed.
- Footnotes("Text[^1]\n\n[^1]: Hello\n\n# Foo","Text[^1]\n\n# Foo\n\n[^1]: Hello"): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected string length 28 but was 25. Strings differ at index 4.
  Expected: "Text[^1]\n\n# Foo\n\n[^1]: Hello"
  But was:  "Text\n\n[^1]: \n# Foo\n\nHello"
  ---------------^
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at Markdig.Tests.TestNormalize.AssertNormalizeKeepsHtml(String input, String expected, MarkdownPipeline pipeline) in /tmp/tah-ws-c1612895fa/src/Markdig.Tests/TestNormalize.cs:line 165
   at Markdig.Tests.TestNormalize.Footnotes(String input, String expected) in /tmp/tah-ws-c1612895fa/src/Markdig.Tests/TestNormalize.cs:line 148

1)    at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at Markdig.Tests.TestNormalize.AssertNormalizeKeepsHtml(String input, String expected, MarkdownPipeline pipeline) in /tmp/tah-ws-c1612895fa/src/Markdig.Tests/TestNormalize.cs:line 165
   at Markdig.Tests.TestNormalize.Footnotes(String input, String expected) in /tmp/tah-ws-c1612895fa/src/Markdig.Tests/TestNormalize.cs:line 148
- CustomContainer(":::\n:::",":::\n:::"): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected string length 7 but was 0. Strings differ at index 0.
  Expected: ":::\n:::"
  But was:  <string.Empty>
  -----------^
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, O
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
