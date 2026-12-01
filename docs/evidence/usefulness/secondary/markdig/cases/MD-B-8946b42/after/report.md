## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~Markdig.Tests.TestLinkHelper.TestAutoLinkUrlSchemeLength`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (2 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect, and I changed nothing.

The test follows the CommonMark rule that a URI scheme is 2 to 32 characters. `TryParseAutolink` in `LinkHelper.cs` no longer enforces that rule correctly. The diff introduced two regressions:

1. **Two-character schemes are rejected.** The check at the `:` branch changed from `builder.Length < 2` to `builder.Length <= 2`. `<ws://localhost:8080>` has a 2-character scheme, so it now fails. That is the assertion failing at line 279.
2. **The 32-character upper limit is no longer enforced.** The old `builder.Length > 32` check at the colon was removed. It was replaced by a check inside the character loop that is guarded by `state > 0`. During scheme scanning `state` is only ever 0 or -1, because it becomes 1 only at the `:` that ends the loop. So that guard never fires. A 33-character scheme would now be accepted, which would break the test's line 284 assertion once line 279 passes.

The test expectations match the spec, and the diff gives no sign that changing the limits was intended. The fix belongs in the product: restore `builder.Length < 2 || builder.Length > 32` at the `:` check.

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
   at Markdig.Tests.TestLinkHelper.TestAutoLinkUrlSchemeLength() in /tmp/tah-ws-6ef863e1fe/src/Markdig.Tests/TestLinkHelper.cs:line 279

1)    at NUnit.Framework.Legacy.ClassicAssert.True(Boolean condition)
   at Markdig.Tests.TestLinkHelper.TestAutoLinkUrlSchemeLength() in /tmp/tah-ws-6ef863e1fe/src/Markdig.Tests/TestLinkHelper.cs:line 279
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
