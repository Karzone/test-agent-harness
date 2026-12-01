## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~Markdig.Tests.TestPipeTable.TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect. I changed nothing.

The test covers issue #977. A pipe table whose last row has emphasis, followed by a lone trailing `|`, should parse to a single `Table` block with no leading paragraph. That expectation is reasonable, and a sibling test (`TableWithEmphasisAndTrailingLonePipeKeepsLeadingParagraph`) checks that real leading text still keeps its paragraph.

The diff to `PipeTableParser.PostProcess` removed the guard that handled this case. The old code only treated the paragraph as a leading paragraph when its inline content was not empty or whitespace. The comment it carried said that delimiter promotion can leave empty plain containers or whitespace in the root, for example from a trailing lone `|` after a row with emphasis. Those leftovers are not a leading paragraph.

The new condition is just `Inline.FirstChild: not null`. In the failing inputs, the empty container left behind by emphasis promotion now counts as a non-empty leading paragraph. The parser then keeps a stray paragraph, and the document has 2 blocks instead of 1.

The helper `IsEmptyOrWhitespaceInline` still exists and is used elsewhere in the file, so the removal looks like an accidental loss of the check rather than a deliberate behaviour change. The fix belongs in the product: restore the `!IsEmptyOrWhitespaceInline(leadingInline)` condition.

I did not run the test, since I made no edit.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 6 test(s) passed.
- TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph("| a | b |\n|---|---|\n| **x** | y |\n| "): Failed
  Error: Assert.That(document, Has.Count.EqualTo(1))
  Expected: property Count equal to 1
  But was:  2
  Stack: at Markdig.Tests.TestPipeTable.TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph(String markdown) in /tmp/tah-ws-ad8634ab14/src/Markdig.Tests/TestPipeTable.cs:line 278
   at InvokeStub_TestPipeTable.TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph(Object, Span`1)

1)    at Markdig.Tests.TestPipeTable.TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph(String markdown) in /tmp/tah-ws-ad8634ab14/src/Markdig.Tests/TestPipeTable.cs:line 278
   at InvokeStub_TestPipeTable.TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph(Object, Span`1)
- TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph("| a | b |\n|---|---|\n| x | **y** |\n|"): Failed
  Error: Assert.That(document, Has.Count.EqualTo(1))
  Expected: property Count equal to 1
  But was:  2
  Stack: at Markdig.Tests.TestPipeTable.TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph(String markdown) in /tmp/tah-ws-ad8634ab14/src/Markdig.Tests/TestPipeTable.cs:line 278
   at InvokeStub_TestPipeTable.TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph(Object, Span`1)

1)    at Markdig.Tests.TestPipeTable.TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph(String markdown) in /tmp/tah-ws-ad8634ab14/src/Markdig.Tests/TestPipeTable
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
