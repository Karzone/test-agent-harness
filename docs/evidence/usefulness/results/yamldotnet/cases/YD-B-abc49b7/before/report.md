## test-agent-harness: product defect (test not changed)

- **Test:** `FullyQualifiedName~YamlDotNet.Test.Serialization.SerializationTests.CanSerializeNullType|FullyQualifiedName~YamlDotNet.Test.Serialization.SerializationTests.NullTypeRoundTrips`
- **Triage:** ProductDefect, decided by model
- **Model:** claude-sonnet-5-5 (7 call(s), 1 attempt(s))

Product defect, in the model's judgement (no rule matched, so a person should confirm).

### Why this is a product defect

This is a product defect. The tests are correct, and the recent change broke the product.

- **What the tests check:** `CanSerializeNullType` serializes an object with `MyType = (Type)null` and expects the output to contain `MyType:`. `NullTypeRoundTrips` serializes a `ClassWithTypeProperty` with a null `MyType` and expects it to come back as null. Both are reasonable expectations for a nullable `Type` property.
- **What the change did:** The diff to `SystemTypeConverter.cs` removed the null handling.
  - `WriteYaml` used to emit an empty plain scalar when `value == null`. It now runs `(Type)value!` and then `systemType.AssemblyQualifiedName`, so a null value throws.
  - `ReadYaml` used to return null for an empty scalar. It now passes the empty string to `Type.GetType(..., throwOnError: true)`, so reading an empty scalar would also fail.
- **Why the failure matches:** Both tests fail with a `NullReferenceException` at `SystemTypeConverter.WriteYaml`, line 50. The failure is in the product code, not in the test setup.

Fixing this means restoring the null branches in `SystemTypeConverter`. That is a product change, so I edited nothing.

VERDICT: PRODUCT_DEFECT

> This verdict is a model's judgement, not a rule. Confirm it before raising the defect. If it is wrong, record that with `tah feedback --label test-issue` so the same failure is handled correctly next time.

### Failure

```
FAILED: 0 of 2 test(s) passed.
- CanSerializeNullType: Failed
  Error: System.NullReferenceException : Object reference not set to an instance of an object.
  Stack: at YamlDotNet.Serialization.Converters.SystemTypeConverter.WriteYaml(IEmitter emitter, Object value, Type type, ObjectSerializer serializer) in /tmp/tah-ws-007802b7ee/YamlDotNet/Serialization/Converters/SystemTypeConverter.cs:line 50
   at YamlDotNet.Serialization.ObjectGraphVisitors.CustomSerializationObjectGraphVisitor.Enter(IPropertyDescriptor propertyDescriptor, IObjectDescriptor value, IEmitter context, ObjectSerializer serializer) in /tmp/tah-ws-007802b7ee/YamlDotNet/Serialization/ObjectGraphVisitors/CustomSerializationObjectGraphVisitor.cs:line 54
   at YamlDotNet.Serialization.ObjectGraphTraversalStrategies.FullObjectGraphTraversalStrategy.Traverse[TContext](IPropertyDescriptor propertyDescriptor, Object name, IObjectDescriptor value, IObjectGraphVisitor`1 visitor, TContext context, Stack`1 path, ObjectSerializer serializer) in /tmp/tah-ws-007802b7ee/YamlDotNet/Serialization/ObjectGraphTraversalStrategies/FullObjectGraphTraversalStrategy.cs:line 108
   at YamlDotNet.Serialization.ObjectGraphTraversalStrategies.FullObjectGraphTraversalStrategy.TraverseProperties[TContext](IObjectDescriptor value, IObjectGraphVisitor`1 visitor, TContext context, Stack`1 path, ObjectSeriali...
- NullTypeRoundTrips: Failed
  Error: System.NullReferenceException : Object reference not set to an instance of an object.
  Stack: 
...(truncated)
```

### Attempt 1: rejected

Not verified: the model concluded this is a product defect.
