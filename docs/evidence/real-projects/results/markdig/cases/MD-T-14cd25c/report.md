## test-agent-harness: NotFixed

- **Test:** `FullyQualifiedName~Markdig.Tests.Specs.GFMPipeTables.TestExtensionsGfmPipeTable.ExtensionsGfmPipeTable_Example020|FullyQualifiedName~Markdig.Tests.Specs.GFMPipeTables.TestExtensionsGfmPipeTable.ExtensionsGfmPipeTable_Example021`
- **Triage:** Unknown, decided by none
- **Model:** claude-sonnet-5-5 (60 call(s), 3 attempt(s))

No verified fix after 3 attempt(s). Last rejection: No changes were made, so nothing can have been fixed.

### Failure

```
FAILED: 0 of 2 test(s) passed.
- ExtensionsGfmPipeTable_Example021: Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected string length 187 but was 172. Strings differ at index 75.
  Expected: "...r>\n</thead>\n<tbody>\n<tr>\n<td><a href="http://google.com">T..."
  But was:  "...r>\n</thead>\n<tbody>\n<tr>\n<td>[This is a link with a</td>\n<..."
  -----------------------------------------------^
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at Markdig.Tests.TextAssert.AreEqual(String expectedValue, String actualValue, DiffStyle diffStyle, TextWriter output) in /tmp/tah-ws-2b38c2c32b/src/Markdig.Tests/TextAssert.cs:line 86
   at Markdig.Tests.TextAssert.AreEqual(String expectedValue, String actualValue) in /tmp/tah-ws-2b38c2c32b/src/Markdig.Tests/TextAssert.cs:line 22
   at Markdig.Tests.TestParser.PrintAssertExpected(String source, String result, String expected, String context) in /tmp/tah-ws-2b38c2c32b/src/Markdig.Tests/TestParser.cs:line 117
   at Markdig.Tests.TestParser.TestSpec(String inputText, String expectedOutputText, MarkdownPipeline pipeline, Boolean plainText, String context) in /tmp/tah-ws-2b38c2c32b/src/Markdig.Tests/TestParser.cs:line 98
   at Markdig.Tests.TestParser.TestSpec(String inputText, String expectedOutputText, String extensions, Boolean plainText, String context) in /tmp/tah-ws-2b38c2c32b/src/Markdig.Tests/TestParser.cs:line 85
   at Markdig.Tests.Specs.GFMPipeTables.TestExtensionsGfmPipe
...(truncated)
```

### Attempt 1: rejected

No changes were made, so nothing can have been fixed.

### Attempt 2: rejected

No changes were made, so nothing can have been fixed.

### Attempt 3: rejected

No changes were made, so nothing can have been fixed.
