## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~Markdig.Tests.TestImageAltText.TestImageHtmlAltTextWithExtensions|FullyQualifiedName~Markdig.Tests.TestPlainText.TestPlainWithExtensions`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect. The tests are correct and I changed nothing.

- **What the tests expect:** `TestPlainWithExtensions` renders in plain-text mode, where `EnableHtmlForInline` and `EnableHtmlForBlock` are false. Markdown such as `::foo::` should then produce `foo`, and `foo[^1]` plus its footnote should produce `foo` and `bar`.
- **What the diff did:** it removed the `EnableHtmlForInline` and `EnableHtmlForBlock` checks from three renderers:
  - `HtmlCustomContainerInlineRenderer` now always writes `<span>…</span>`.
  - `HtmlFootnoteGroupRenderer` now always writes the `<div>`, `<hr />`, `<ol>` and `<li>` tags.
  - `HtmlFootnoteLinkRenderer` lost its early `return` when inline HTML is off, so footnote links are always emitted as `<a>…<sup>` markup.
- **Why it isn't deliberate:** the other renderers (abbreviations, math, task lists, emphasis, links, code and others) still honour these flags. The plain-text mode in `Markdown.cs` and `AutoIdentifierExtension.cs` sets `EnableHtmlForInline = false` and relies on this. Nothing in the diff adds a replacement mechanism or changes the documented flag behaviour. It reads as a lost guard.
- **Failures match the diff:** the output `<span>foo</span>` for `::foo::` and `foo<a id="fnref:1" …>` for the footnote case both come from those removed checks.

The fix belongs in the product: restore the flag checks in those three renderers. I did not run `run_test` because I made no edits.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 3 of 8 test(s) passed.
- TestPlainWithExtensions("::foo::","foo\n","customcontainers|advanced"): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected string length 3 but was 16. Strings differ at index 0.
  Expected: "foo"
  But was:  "<span>foo</span>"
  -----------^
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at Markdig.Tests.TextAssert.AreEqual(String expectedValue, String actualValue, DiffStyle diffStyle, TextWriter output) in /tmp/tah-ws-5863482740/src/Markdig.Tests/TextAssert.cs:line 86
   at Markdig.Tests.TextAssert.AreEqual(String expectedValue, String actualValue) in /tmp/tah-ws-5863482740/src/Markdig.Tests/TextAssert.cs:line 22
   at Markdig.Tests.TestParser.PrintAssertExpected(String source, String result, String expected, String context) in /tmp/tah-ws-5863482740/src/Markdig.Tests/TestParser.cs:line 117
   at Markdig.Tests.TestParser.TestSpec(String inputText, String expectedOutputText, MarkdownPipeline pipeline, Boolean plainText, String context) in /tmp/tah-ws-5863482740/src/Markdig.Tests/TestParser.cs:line 98
   at Markdig.Tests.TestParser.TestSpec(String inputText, String expectedOutputText, String extensions, Boolean plainText, String context) in /tmp/tah-ws-5863482740/src/Markdig.Tests/TestParser.cs:line 85
   at Markdig.Tests.TestPlainText.TestPlainWithExtensions(String markdownText, String expected, String extensions) in /tmp/tah-ws-5863482740/src/Markdig.Tests/TestPlainText.cs:line .
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
