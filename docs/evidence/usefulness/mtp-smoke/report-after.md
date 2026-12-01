## test-agent-harness: NotFixed

- **Test:** `FullyQualifiedName~CalcTests.AddsUp`
- **Triage:** Unknown, decided by none
- **Model:** scripted (3 call(s), 3 attempt(s))

No verified fix after 3 attempt(s). Last rejection: No changes were made, so nothing can have been fixed.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- Calc.Tests.CalcTests.AddsUp: Failed
  Error: Assert.Equal() Failure: Values differ
Expected: 4
Actual:   5
  Stack: at Calc.Tests.CalcTests.AddsUp() in /tmp/tah-ws-66ef339313/tests/Calc.Tests/CalcTests.cs:line 6
   at System.Reflection.MethodBaseInvoker.InterpretedInvoke_Method(Object obj, IntPtr* args)
   at System.Reflection.MethodBaseInvoker.InvokeWithNoArgs(Object obj, BindingFlags invokeAttr)
```

### Attempt 1: rejected

The final diff breaks the patch policy: tests/Calc.Tests/bin/Debug/net10.0/xunit.v3.core.dll: the change skips or ignores a test. The fix touches 97 files; the limit is 3. The fix changes about 87280 lines; the limit is 40.

### Attempt 2: rejected

No changes were made, so nothing can have been fixed.

### Attempt 3: rejected

No changes were made, so nothing can have been fixed.
