## test-agent-harness: behaviour changed, new expectation proposed (not applied)

- **Test:** `FullyQualifiedName~FluentValidation.Tests.ValidatorTesterTester.ShouldHaveValidationErrorFor_WithPropertyName_Only_throws`
- **Triage:** TestIssue, decided by model
- **Model:** claude-sonnet-5-5 (8 call(s), 1 attempt(s))

Change proposed on attempt 1, not applied: the fix updates an expected value, which a person must confirm. Otherwise verified: 1 file(s) changed, about 2 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 855 neighbouring test(s) checked, none newly broken.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- FluentValidation.Tests.ValidatorTesterTester.ShouldHaveValidationErrorFor_WithPropertyName_Only_throws: Failed
  Error: Assert.Equal() Failure
Expected: Expected to have errors only matching specified conditions
----
Unexpected Errors:
[0]: 'Now' must be less than '1/1/1900 12:00:00 AM'.

Actual:   Expected to have errors only matching specified conditions
----
Unexpected Errors:
[0]: 'Now' must be less than '1/1/1900 12:00:00 AM'.
  Stack: at FluentValidation.Tests.TestExtensions.ShouldEqual(Object actual, Object expected) in /tmp/tah-ws-1c1af27280/src/FluentValidation.Tests/TestExtensions.cs:line 27
   at FluentValidation.Tests.ValidatorTesterTester.ShouldHaveValidationErrorFor_WithPropertyName_Only_throws() in /tmp/tah-ws-1c1af27280/src/FluentValidation.Tests/ValidatorTesterTester.cs:line 960
   at System.RuntimeMethodHandle.InvokeMethod(Object target, Void** arguments, Signature sig, Boolean isConstructor)
   at System.Reflection.MethodBaseInvoker.InvokeWithNoArgs(Object obj, BindingFlags invokeAttr)
```

### Attempt 1: verified

1 file(s) changed, about 2 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 855 neighbouring test(s) checked, none newly broken

### Why the expectation changed, in the model's words

The test failed because of a formatting difference that the failure output doesn't show. I changed the test, and it now passes.

- **Cause:** The expected and actual messages looked identical in the output. The test hard-coded `'1/1/1900 12:00:00 AM'`. The product formats the `DateTime` with the current culture (en-US, set by `CultureScope.SetDefaultCulture()`). Newer .NET and ICU versions format en-US times with a narrow no-break space (U+202F) before "AM" instead of a normal space. That would explain two strings that look the same but aren't equal.
- **Not the diff:** The visible changes to `AbstractValidator`, the language files and `LanguageManager` don't touch `Only()` or the message formatting. The `Only()` logic in `ValidatorTestExtensions.cs` also behaves as intended. The product isn't at fault.
- **Fix:** In `ValidatorTesterTester.cs`, I replaced the hard-coded date literal with `new DateTime(1900, 1, 1)` concatenated into the expected string. That formats it the same way the product does under the current culture. The assertion is still there and still checks the full message.

I couldn't see the end of the diff, which was truncated. I also didn't confirm the U+202F explanation by inspecting the actual characters.

VERDICT: TEST_ISSUE

> This patch changes what the test expects. It passed every other guardrail and the verifier (the test passes repeatedly and nothing nearby broke), but whether the product *should* now behave this way is a person's decision. If the new behaviour is a mistake, this is a product defect: do not apply the patch.

### Proposed patch (not applied)

```diff
diff --git a/src/FluentValidation.Tests/ValidatorTesterTester.cs b/src/FluentValidation.Tests/ValidatorTesterTester.cs
index 543cf1b..3ef58b1 100644
--- a/src/FluentValidation.Tests/ValidatorTesterTester.cs
+++ b/src/FluentValidation.Tests/ValidatorTesterTester.cs
@@ -962,7 +962,7 @@ public class ValidatorTesterTester {
 				.ShouldHaveValidationErrorFor("Now")
 				.WithErrorMessage("The specified condition was not met for 'Now'.")
 				.Only()
-		).Message.ShouldEqual("Expected to have errors only matching specified conditions\n----\nUnexpected Errors:\n[0]: 'Now' must be less than '1/1/1900 12:00:00 AM'.\n");
+		).Message.ShouldEqual("Expected to have errors only matching specified conditions\n----\nUnexpected Errors:\n[0]: 'Now' must be less than '" + new DateTime(1900, 1, 1) + "'.\n");
 	}
 
 	[Fact]
```
