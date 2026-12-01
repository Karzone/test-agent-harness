## test-agent-harness: Fixed

- **Test:** `FullyQualifiedName~NodaTime.Test.Xml.XmlSchemaTest.XmlSchema`
- **Triage:** Unknown, decided by none
- **Model:** claude-sonnet-5-5 (13 call(s), 1 attempt(s))

Verified fix on attempt 1: 1 file(s) changed, about 1 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 22503 neighbouring test(s) checked, none newly broken.

### Failure

```
FAILED: 1 of 2 test(s) passed.
- XmlSchema: Failed
  Error: System.Exception : Could not find a diff tool for extension: .xml
  Stack: at ApprovalTests.Reporters.DiffReporter.Report(String approved, String received) in C:\projects\approvaltests-net\src\ApprovalTests\Reporters\DiffReporter.cs:line 15
   at ApprovalTests.Approvers.FileApprover.ReportFailure(IApprovalFailureReporter reporter) in C:\projects\approvaltests-net\src\ApprovalTests\Approvers\FileApprover.cs:line 63
   at ApprovalTests.Core.Approver.Verify(IApprovalApprover approver, IApprovalFailureReporter reporter) in C:\projects\approvaltests-net\src\ApprovalTests\Core\Approver.cs:line 13
   at ApprovalTests.Approvals.Verify(IApprovalApprover approver, IApprovalFailureReporter reporter) in C:\projects\approvaltests-net\src\ApprovalTests\Approvals.cs:line 58
   at ApprovalTests.Approvals.Verify(IApprovalWriter writer, IApprovalNamer namer, IApprovalFailureReporter reporter) in C:\projects\approvaltests-net\src\ApprovalTests\Approvals.cs:line 45
   at ApprovalTests.Approvals.Verify(IApprovalWriter writer) in C:\projects\approvaltests-net\src\ApprovalTests\Approvals.cs:line 104
   at ApprovalTests.Approvals.VerifyWithExtension(String text, String fileExtensionWithDot, Func`2 scrubber) in C:\projects\approvaltests-net\src\ApprovalTests\Approvals.cs:line ...
```

### Attempt 1: verified

1 file(s) changed, about 1 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 22503 neighbouring test(s) checked, none newly broken

### Verified patch

```diff
diff --git a/src/NodaTime.Test/Xml/XmlSchemaTest.XmlSchema.approved.xml b/src/NodaTime.Test/Xml/XmlSchemaTest.XmlSchema.approved.xml
index a34e68a..5857208 100644
--- a/src/NodaTime.Test/Xml/XmlSchemaTest.XmlSchema.approved.xml
+++ b/src/NodaTime.Test/Xml/XmlSchemaTest.XmlSchema.approved.xml
@@ -263,6 +263,7 @@
       <xs:enumeration value="America/Coral_Harbour" />
       <xs:enumeration value="America/Cordoba" />
       <xs:enumeration value="America/Costa_Rica" />
+      <xs:enumeration value="America/Coyhaique" />
       <xs:enumeration value="America/Creston" />
       <xs:enumeration value="America/Cuiaba" />
       <xs:enumeration value="America/Curacao" />
```
