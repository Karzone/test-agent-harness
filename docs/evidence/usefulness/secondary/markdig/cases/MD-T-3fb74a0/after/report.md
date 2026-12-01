## test-agent-harness: Fixed

- **Test:** `FullyQualifiedName~Markdig.Tests.TestReferralLinks.`
- **Triage:** Unknown, decided by none
- **Model:** claude-sonnet-5-5 (3 call(s), 1 attempt(s))

Verified fix on attempt 1: 1 file(s) changed, about 4 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 3647 neighbouring test(s) checked, none newly broken.

### Failure

```
BUILD FAILED. The tests did not run. Output:
...d to regenerate
  Generating spec Diagrams to /tmp/tah-ws-9b3dfeb013/src/Markdig.Tests/Specs/DiagramsSpecs.generated.cs...
  Spec changed /tmp/tah-ws-9b3dfeb013/src/Markdig.Tests/Specs/NoHtmlSpecs.md. Need to regenerate
  Generating spec No Html to /tmp/tah-ws-9b3dfeb013/src/Markdig.Tests/Specs/NoHtmlSpecs.generated.cs...
  Spec changed /tmp/tah-ws-9b3dfeb013/src/Markdig.Tests/Specs/YamlSpecs.md. Need to regenerate
  Generating spec Yaml to /tmp/tah-ws-9b3dfeb013/src/Markdig.Tests/Specs/YamlSpecs.generated.cs...
  Spec changed /tmp/tah-ws-9b3dfeb013/src/Markdig.Tests/Specs/AutoLinks.md. Need to regenerate
  Generating spec Auto Links to /tmp/tah-ws-9b3dfeb013/src/Markdig.Tests/Specs/AutoLinks.generated.cs...
  Spec changed /tmp/tah-ws-9b3dfeb013/src/Markdig.Tests/Specs/JiraLinks.md. Need to regenerate
  Generating spec Jira Links to /tmp/tah-ws-9b3dfeb013/src/Markdig.Tests/Specs/JiraLinks.generated.cs...
  Spec changed /tmp/tah-ws-9b3dfeb013/src/Markdig.Tests/Specs/GlobalizationSpecs.md. Need to regenerate
  Generating spec Globalization to /tmp/tah-ws-9b3dfeb013/src/Markdig.Tests/Specs/GlobalizationSpecs.generated.cs...
  Spec changed /tmp/tah-ws-9b3dfeb013/src/Markdig.Tests/Specs/FigureFooterAndCiteSpecs.md. Need to regenerate
  Generating spec Figures, Footers and Cites to /tmp/tah-ws-9b3dfeb013/src/Markdig.Tests/Specs/FigureFooterAndCiteSpecs.generated.cs...
  Spec changed /tmp/tah-ws-9b3dfeb013/src/Markdig.Tests/NormalizeSp
...(truncated)
```

### Attempt 1: verified

1 file(s) changed, about 4 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 3647 neighbouring test(s) checked, none newly broken

### Verified patch

```diff
diff --git a/src/Markdig.Tests/TestReferralLinks.cs b/src/Markdig.Tests/TestReferralLinks.cs
index 855cf1f..6345781 100644
--- a/src/Markdig.Tests/TestReferralLinks.cs
+++ b/src/Markdig.Tests/TestReferralLinks.cs
@@ -9,10 +9,8 @@ public void TestLinksWithNoFollowRel()
         var markdown = "[world](http://example.com)";
         var expected = "nofollow";
 
-#pragma warning disable 0618
         var pipeline = new MarkdownPipelineBuilder()
-            .UseNoFollowLinks()
-#pragma warning restore 0618
+            .UseReferralLinks("nofollow")
             .Build();
         var html = Markdown.ToHtml(markdown, pipeline);
```
