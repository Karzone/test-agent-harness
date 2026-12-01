## test-agent-harness: behaviour changed, new expectation proposed (not applied)

- **Test:** `FullyQualifiedName~NodaTime.Test.Xml.XmlSchemaTest.XmlSchema`
- **Triage:** TestIssue, decided by model
- **Model:** claude-sonnet-5-5 (6 call(s), 1 attempt(s))

Change proposed on attempt 1, not applied: the fix updates an expected value, which a person must confirm. Otherwise verified: 1 file(s) changed, about 1 line(s); diff obeys the patch policy; target test passed 3 of 3 runs; 22503 neighbouring test(s) checked, none newly broken.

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

### Why the expectation changed, in the model's words

The test failed because the schema approval file was out of date. The new tz database data added a zone ID, `America/Coyhaique`, so the generated schema is one line longer than the approved file.

**Evidence**
- The diff only changes the binary `Tzdb.nzd`, which is the tz data that the `zoneIds` enumeration in the XML schema is generated from.
- Comparing `XmlSchemaTest.XmlSchema.received.xml` and `.approved.xml`, the only difference is one new line: `<xs:enumeration value="America/Coyhaique" />`, right after `America/Costa_Rica`. Everything else matches, and the closing `Zulu` entry sits at line 763 in the received file versus 762 in the approved one.
- The "Could not find a diff tool" error is just the approval reporter failing to open a diff tool. It is not a second problem.

**Fix**
I added that one line to `XmlSchemaTest.XmlSchema.approved.xml`. After that, `run_test` passed (2 of 2).

A person should confirm that the new tz data is meant to include `America/Coyhaique`. I judged the change intended because the tz database file was deliberately updated. I can't read the binary diff to see which zones changed.

VERDICT: BEHAVIOUR_CHANGE

> This patch changes what the test expects. It passed every other guardrail and the verifier (the test passes repeatedly and nothing nearby broke), but whether the product *should* now behave this way is a person's decision. If the new behaviour is a mistake, this is a product defect: do not apply the patch.

### Proposed patch (not applied)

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
