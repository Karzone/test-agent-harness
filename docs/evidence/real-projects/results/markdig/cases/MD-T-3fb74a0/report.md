## test-agent-harness: NotFixed

- **Test:** `FullyQualifiedName~Markdig.Tests.TestReferralLinks.`
- **Triage:** Unknown, decided by none
- **Model:** claude-sonnet-5-5 (10 call(s), 3 attempt(s))

No verified fix after 3 attempt(s). Last rejection: The fix broke tests that were passing before: ListUnorderedLooseTop

### Failure

```
BUILD FAILED. The tests did not run. Output:
...d to regenerate
  Generating spec Diagrams to /tmp/tah-ws-01781107b5/src/Markdig.Tests/Specs/DiagramsSpecs.generated.cs...
  Spec changed /tmp/tah-ws-01781107b5/src/Markdig.Tests/Specs/NoHtmlSpecs.md. Need to regenerate
  Generating spec No Html to /tmp/tah-ws-01781107b5/src/Markdig.Tests/Specs/NoHtmlSpecs.generated.cs...
  Spec changed /tmp/tah-ws-01781107b5/src/Markdig.Tests/Specs/YamlSpecs.md. Need to regenerate
  Generating spec Yaml to /tmp/tah-ws-01781107b5/src/Markdig.Tests/Specs/YamlSpecs.generated.cs...
  Spec changed /tmp/tah-ws-01781107b5/src/Markdig.Tests/Specs/AutoLinks.md. Need to regenerate
  Generating spec Auto Links to /tmp/tah-ws-01781107b5/src/Markdig.Tests/Specs/AutoLinks.generated.cs...
  Spec changed /tmp/tah-ws-01781107b5/src/Markdig.Tests/Specs/JiraLinks.md. Need to regenerate
  Generating spec Jira Links to /tmp/tah-ws-01781107b5/src/Markdig.Tests/Specs/JiraLinks.generated.cs...
  Spec changed /tmp/tah-ws-01781107b5/src/Markdig.Tests/Specs/GlobalizationSpecs.md. Need to regenerate
  Generating spec Globalization to /tmp/tah-ws-01781107b5/src/Markdig.Tests/Specs/GlobalizationSpecs.generated.cs...
  Spec changed /tmp/tah-ws-01781107b5/src/Markdig.Tests/Specs/FigureFooterAndCiteSpecs.md. Need to regenerate
  Generating spec Figures, Footers and Cites to /tmp/tah-ws-01781107b5/src/Markdig.Tests/Specs/FigureFooterAndCiteSpecs.generated.cs...
  Spec changed /tmp/tah-ws-01781107b5/src/Markdig.Tests/NormalizeSp
...(truncated)
```

### Attempt 1: rejected

The fix broke tests that were passing before: ListUnorderedLooseTop

### Attempt 2: rejected

The fix broke tests that were passing before: ListUnorderedLooseTop

### Attempt 3: rejected

The fix broke tests that were passing before: ListUnorderedLooseTop
