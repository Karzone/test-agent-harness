## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~YamlDotNet.Test.Serialization.SerializationTests.EnumSerializationUsesEnumMemberAttributeWithEmptyValue`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (6 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

The product has a regression. The test is correct and I changed nothing.

- **What the test expects:** `[EnumMember(Value = "")]` on `EmptyValue` should serialize as the member name, `"EmptyValue"`. The static-generator tests (`ObjectTests.cs:231-235`) expect the same. The deserializer test (`DeserializerTest.cs:523-525`) reads `"EmptyValue"` back as `EmptyValue`. `SerializableSyntaxReceiver.HandleEnum` agrees: it only uses the attribute value when `!string.IsNullOrWhiteSpace(...)`, otherwise it keeps the member name.
- **What actually happens:** `ReflectionTypeInspector.GetEnumValue` (`YamlDotNet/Serialization/TypeInspectors/ReflectionTypeInspector.cs:62`) only checks `attribute?.Value != null`. An empty `Value` replaces the name, so the result is `""`. The serializer then emits `--- ''`, which is the actual value in the failure.
- **Why it is not a test issue or intended change:** the visible part of the diff only removes `sealed` from several classes, and none of that touches enum handling. The reflection path now disagrees with the static-generator path and with the test.
- **Likely fix:** in `GetEnumValue`, use `!string.IsNullOrWhiteSpace(attribute?.Value)` instead of `!= null`.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 1 test(s) passed.
- EnumSerializationUsesEnumMemberAttributeWithEmptyValue: Failed
  Error: Assert.Equal() Failure: Strings differ
           ↓ (pos 0)
Expected: "EmptyValue"
Actual:   "--- ''"
           ↑ (pos 0)
  Stack: at YamlDotNet.Test.Serialization.SerializationTests.EnumSerializationUsesEnumMemberAttributeWithEmptyValue() in /tmp/tah-ws-ddaee19ea0/YamlDotNet.Test/Serialization/SerializationTests.cs:line 1504
   at System.RuntimeMethodHandle.InvokeMethod(Object target, Void** arguments, Signature sig, Boolean isConstructor)
   at System.Reflection.MethodBaseInvoker.InvokeWithNoArgs(Object obj, BindingFlags invokeAttr)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
