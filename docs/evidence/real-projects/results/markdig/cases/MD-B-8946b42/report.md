## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~Markdig.Tests.TestLinkHelper.TestAutoLinkUrlSchemeLength`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (11 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect, and I changed nothing.

The test is correct. Line 279 asserts that `<ws://localhost:8080>` parses as an autolink. The scheme `ws` has 2 characters, and the CommonMark spec says an autolink scheme is any sequence of 2–32 characters.

The change in `LinkHelper.TryParseAutolink` broke the lower bound:
- **Before:** the check was `builder.Length < 2`, so a 2-character scheme was accepted.
- **After:** the check is `builder.Length <= 2`, so a scheme with exactly 2 characters is rejected.

That off-by-one is why `ws://…` now fails.

The new upper-bound check (`state > 0 && builder.Length >= 32`) does match the expectations at lines 283–284 for 32 and 33 characters. The one-character `m:abc` case at line 285 is still rejected. The fix is to change `builder.Length <= 2` back to `builder.Length < 2` in the `c == ':'` branch.

I didn't edit the test, because loosening it to fit the regression would hide the bug.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- TestAutoLinkUrlSchemeLength: Failed
  Error: Assert.That(condition, Is.True)
  Expected: True
  But was:  False
  Stack: at NUnit.Framework.Legacy.ClassicAssert.True(Boolean condition)
   at Markdig.Tests.TestLinkHelper.TestAutoLinkUrlSchemeLength() in /tmp/tah-ws-2b2ab6b02b/src/Markdig.Tests/TestLinkHelper.cs:line 279

1)    at NUnit.Framework.Legacy.ClassicAssert.True(Boolean condition)
   at Markdig.Tests.TestLinkHelper.TestAutoLinkUrlSchemeLength() in /tmp/tah-ws-2b2ab6b02b/src/Markdig.Tests/TestLinkHelper.cs:line 279
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
