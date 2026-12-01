## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~Markdig.Tests.TestPipeTable.TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (9 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

The product code is wrong, not the test, so I changed nothing.

- **What the test checks:** For a table whose last row has emphasis (`**Alias**`, `**x**`, `**y**`) and then a trailing lone `|`, the test expects the document to contain exactly one block, the `Table`. It also has a sibling test, `TableWithEmphasisAndTrailingLonePipeKeepsLeadingParagraph`, which expects a real preceding paragraph to still be kept.
- **What changed:** In `PipeTableParser.PostProcess`, the diff removed the guard that ignored an empty or whitespace-only leading inline. Its comment said: "Delimiter promotion can leave empty plain containers or whitespace in the root (e.g. a trailing lone `|` after a row with emphasis). They are not a leading paragraph." The condition went from `Inline: { FirstChild: not null } leadingInline && !IsEmptyOrWhitespaceInline(leadingInline)` to just `Inline.FirstChild: not null`.
- **Why that causes the failure:** With the guard gone, the empty container left behind by emphasis plus a trailing `|` is treated as a non-empty paragraph before the table. The parser then keeps that paragraph and inserts the table after it, so the document has two blocks. That matches the failure output: `Has.Count.EqualTo(1)` but was 2.
- **Why it isn't a test issue:** The expectation is sound. A paragraph with no visible content isn't a leading paragraph. The helper `IsEmptyOrWhitespaceInline` is still in the file and used elsewhere, so the removed check was deliberate behaviour.

The fix is to restore the `!IsEmptyOrWhitespaceInline(leadingInline)` condition in `PostProcess`. I couldn't make that edit because I'm limited to test code. I didn't run `run_test` after any edit, since I made none. The only run was the original failure.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 6 test(s) passed.
- TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph("| Type | `float` | `double` |\r\n|---|---|---|\r\n| **Alias** | `single` | `double` |\r\n|"): Failed
  Error: Assert.That(document, Has.Count.EqualTo(1))
  Expected: property Count equal to 1
  But was:  2
  Stack: at Markdig.Tests.TestPipeTable.TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph(String markdown) in /tmp/tah-ws-5e44a3ec5f/src/Markdig.Tests/TestPipeTable.cs:line 278
   at InvokeStub_TestPipeTable.TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph(Object, Span`1)

1)    at Markdig.Tests.TestPipeTable.TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph(String markdown) in /tmp/tah-ws-5e44a3ec5f/src/Markdig.Tests/TestPipeTable.cs:line 278
   at InvokeStub_TestPipeTable.TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph(Object, Span`1)
- TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph("| Type | `float` | `double` |\n|---|---|---|\n| **Alias** | `single` | `double` |\n|"): Failed
  Error: Assert.That(document, Has.Count.EqualTo(1))
  Expected: property Count equal to 1
  But was:  2
  Stack: at Markdig.Tests.TestPipeTable.TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph(String markdown) in /tmp/tah-ws-5e44a3ec5f/src/Markdig.Tests/TestPipeTable.cs:line 278

1)    at Markdig.Tests.TestPipeTable.TableWithEmphasisAndTrailingLonePipeHasNoLeadingParagraph(String markdown) in /tmp/tah-ws-5e44a3ec5f/src/Markdig.Tests/TestPipeTable.cs:line
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
