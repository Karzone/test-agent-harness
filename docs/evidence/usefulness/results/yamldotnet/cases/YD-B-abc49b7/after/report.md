## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~YamlDotNet.Test.Serialization.SerializationTests.CanSerializeNullType|FullyQualifiedName~YamlDotNet.Test.Serialization.SerializationTests.NullTypeRoundTrips`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (3 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect. I changed nothing.

`SystemTypeConverter` lost its null handling in the diff:

- **`WriteYaml`:** The `if (value == null)` branch, which emitted an empty scalar, was removed. It now runs `(Type)value!` and then `systemType.AssemblyQualifiedName!`, so a null `Type` property throws a `NullReferenceException` at `SystemTypeConverter.cs:50`. That is the exception in both failing tests.
- **`ReadYaml`:** The `string.IsNullOrEmpty(value)` check that returned `null` was also removed. Even once serialization works, an empty scalar would reach `Type.GetType("", throwOnError: true)` and throw. `NullTypeRoundTrips` would hit this next.

The tests are valid:

- **`CanSerializeNullType`:** It serializes `new { MyType = (Type)null }` and expects `MyType:` in the output.
- **`NullTypeRoundTrips`:** It round-trips a null `Type` property and expects null back.
- **Passing neighbours:** The non-null variants still work because the guard only matters for null.

Nothing in the diff shows an intent to make null types unsupported. The change reads as a lost guard that happened alongside the nullable-annotation cleanup (`object?` to `object`, plus `!`). The fix belongs in the product: restore the null checks in `WriteYaml` and `ReadYaml`, with `ReadYaml` returning `object?`.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 2 test(s) passed.
- NullTypeRoundTrips: Failed
  Error: System.NullReferenceException : Object reference not set to an instance of an object.
  Stack: at YamlDotNet.Serialization.Converters.SystemTypeConverter.WriteYaml(IEmitter emitter, Object value, Type type, ObjectSerializer serializer) in /tmp/tah-ws-b15d2ec8b0/YamlDotNet/Serialization/Converters/SystemTypeConverter.cs:line 50
   at YamlDotNet.Serialization.ObjectGraphVisitors.CustomSerializationObjectGraphVisitor.Enter(IPropertyDescriptor propertyDescriptor, IObjectDescriptor value, IEmitter context, ObjectSerializer serializer) in /tmp/tah-ws-b15d2ec8b0/YamlDotNet/Serialization/ObjectGraphVisitors/CustomSerializationObjectGraphVisitor.cs:line 54
   at YamlDotNet.Serialization.ObjectGraphTraversalStrategies.FullObjectGraphTraversalStrategy.Traverse[TContext](IPropertyDescriptor propertyDescriptor, Object name, IObjectDescriptor value, IObjectGraphVisitor`1 visitor, TContext context, Stack`1 path, ObjectSerializer serializer) in /tmp/tah-ws-b15d2ec8b0/YamlDotNet/Serialization/ObjectGraphTraversalStrategies/FullObjectGraphTraversalStrategy.cs:line 108
   at YamlDotNet.Serialization.ObjectGraphTraversalStrategies.FullObjectGraphTraversalStrategy.TraverseProperties[TContext](IObjectDescriptor value, IObjectGraphVisitor`1 visitor, TContext context, Stack`1 path, ObjectSeriali...
- CanSerializeNullType: Failed
  Error: System.NullReferenceException : Object reference not set to an instance of an object.
  Stack: 
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
