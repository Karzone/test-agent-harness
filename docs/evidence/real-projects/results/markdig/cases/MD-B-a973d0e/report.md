## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~Markdig.Tests.TestImageAltText.TestImageHtmlAltTextWithExtensions|FullyQualifiedName~Markdig.Tests.TestPlainText.TestPlainWithExtensions`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect, so I changed nothing.

The change removed the `EnableHtmlForInline` and `EnableHtmlForBlock` guards from three renderers:
- `HtmlFootnoteLinkRenderer`
- `HtmlFootnoteGroupRenderer`
- `HtmlCustomContainerInlineRenderer`

Those guards are what keep HTML tags out of plain-text output and out of image alt text.
- **Plain text:** `Markdown.ToPlainText` sets `EnableHtmlForInline = false` (`Markdown.cs:252`).
- **Image alt text:** `LinkInlineRenderer` turns `EnableHtmlForInline` off while it renders the alt text (lines 38–41).

With the guards gone, the footnote renderers write tags regardless of those settings. That matches both failures:
- `TestPlainWithExtensions` expected `foo\nbar` but got `foo<a id="fnref:1" ... class="footnote-ref"><sup>1</sup></a><div class="footnotes">...`.
- `TestImageHtmlAltTextWithExtensions` expected `foo` but got `foo<a id=...`.

The test expectations are correct. The fix belongs in the product: restore the `EnableHtmlForInline` and `EnableHtmlForBlock` checks in those three renderers. Editing the tests would only hide the regression.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 3 of 8 test(s) passed.
- TestPlainWithExtensions("foo[^1]\n\n[^1]: bar","foo\nbar\n","footnotes|advanced"): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected string length 7 but was 198. Strings differ at index 3.
  Expected: "foo\nbar"
  But was:  "foo<a id="fnref:1" href="#fn:1" class="footnote-ref"><sup>1</..."
  --------------^
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at Markdig.Tests.TextAssert.AreEqual(String expectedValue, String actualValue, DiffStyle diffStyle, TextWriter output) in /tmp/tah-ws-34cd0613eb/src/Markdig.Tests/TextAssert.cs:line 86
   at Markdig.Tests.TextAssert.AreEqual(String expectedValue, String actualValue) in /tmp/tah-ws-34cd0613eb/src/Markdig.Tests/TextAssert.cs:line 22
   at Markdig.Tests.TestParser.PrintAssertExpected(String source, String result, String expected, String context) in /tmp/tah-ws-34cd0613eb/src/Markdig.Tests/TestParser.cs:line 117
   at Markdig.Tests.TestParser.TestSpec(String inputText, String expectedOutputText, MarkdownPipeline pipeline, Boolean plainText, String context) in /tmp/tah-ws-34cd0613eb/src/Markdig.Tests/TestParser.cs:line 98
   at Markdig.Tests.TestParser.TestSpec(String inputText, String expectedOutputText, String extensions, Boolean plainText, String context) in /tmp/tah-ws-34cd0613eb/src/Markdig.Tests/TestParser.cs:line 85
   at Markdig.Tests.TestPlainText.TestPlainWithExtensions(String markdownText, String expected, String extensions)
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
