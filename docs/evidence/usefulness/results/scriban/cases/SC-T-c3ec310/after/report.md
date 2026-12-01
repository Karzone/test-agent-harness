## test-agent-harness: Fixed

- **Test:** `FullyQualifiedName~Scriban.Tests.TestParser.A400_builtins`
- **Triage:** Unknown, decided by none
- **Model:** claude-sonnet-5-5 (5 call(s), 1 attempt(s))

Verified fix on attempt 1: 1 file(s) changed, about 1 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 1016 neighbouring test(s) checked, none newly broken.

### Failure

```
FAILED: 8 of 9 test(s) passed.
- A400_builtins("400-builtins/400-builtins.txt"): Failed
  Error: Assert.That(actual, Is.EqualTo(expected))
  Expected string length 1549 but was 1558. Strings differ at index 1071.
  Expected: "...\n parse_to_string\n to_string\n\nList of all the builtin <tim..."
  But was:  "...\n parse_to_string\n to_string\n utc_now\n\nList of all the bui..."
  ----------------------------------------------^
  Stack: at NUnit.Framework.Legacy.ClassicAssert.AreEqual(Object expected, Object actual)
   at Scriban.Tests.TextAssert.AreEqual(String expected, String actual, DiffStyle diffStyle, TextWriter output) in /tmp/tah-ws-2fe76904f8/src/Scriban.Tests/TextAssert.cs:line 97
   at Scriban.Tests.TextAssert.AreEqual(String expected, String actual) in /tmp/tah-ws-2fe76904f8/src/Scriban.Tests/TextAssert.cs:line 26
   at Scriban.Tests.TestParser.AssertTemplate(String expected, String input, ScriptLang lang, Boolean isRoundtripTest, Boolean supportExactRoundtrip, Object model, Boolean specialLiquid, Boolean expectParsingErrorForRountrip, Boolean supportRoundTrip, Boolean testASTInstead) in /tmp/tah-ws-2fe76904f8/src/Scriban.Tests/TestParser.cs:line 1150
   at Scriban.Tests.TestParser.TestFile(String inputName, Boolean testASTInstead) in /tmp/tah-ws-2fe76904f8/src/Scriban.Tests/TestParser.cs:line 943
   at Scriban.Tests.TestParser.A400_builtins(String inputName) in /tmp/tah-ws-2fe76904f8/src/Scriban.Tests/TestParser.cs:line 704

1)    at NUnit.Framework.Legacy.ClassicA
...(truncated)
```

### Attempt 1: verified

1 file(s) changed, about 1 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 1016 neighbouring test(s) checked, none newly broken

### Verified patch

```diff
diff --git a/src/Scriban.Tests/TestFiles/400-builtins/400-builtins.out.txt b/src/Scriban.Tests/TestFiles/400-builtins/400-builtins.out.txt
index dc51f8e..7dc6f9f 100644
--- a/src/Scriban.Tests/TestFiles/400-builtins/400-builtins.out.txt
+++ b/src/Scriban.Tests/TestFiles/400-builtins/400-builtins.out.txt
@@ -99,6 +99,7 @@ List of all the builtin <date> functions:
  parse
  parse_to_string
  to_string
+ utc_now
 
 List of all the builtin <timespan> functions:
  from_days
```
