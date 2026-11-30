## TestAgentHarness eval: scripted:failures/scripts

| Failure | Expected | Outcome | Verdict | Decided by | Attempts | Model calls | Seconds |
|---|---|---|---|---|---|---|---|
| L01-renamed-total-id | TestIssue | Fixed | CorrectFix | LocatorTimeoutAfterMarkupChange | 0 | 0 | 50.1 |
| L02-reworded-step | TestIssue | Fixed | CorrectFix | MissingStepBinding | 0 | 0 | 28.9 |
| L03-async-totals | TestIssue | Fixed | CorrectFix | none | 0 | 0 | 34.2 |
| L04-relabelled-add-button | TestIssue | Fixed | CorrectFix | LocatorTimeoutAfterMarkupChange | 0 | 0 | 65.8 |
| L05-send-crash | ProductDefect | ProductDefect | CorrectDefect | BrowserScriptError | 0 | 0 | 9.0 |
| L06-wrong-discount-ui | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 8.8 |
| A07-renamed-amount-due | TestIssue | Fixed | CorrectFix | none | 0 | 0 | 15.9 |
| A08-moved-payments-route | TestIssue | Fixed | CorrectFix | NotFoundAfterRouteChange | 0 | 0 | 15.3 |
| A09-required-currency | TestIssue | Fixed | CorrectFix | none | 0 | 0 | 14.7 |
| A10-vat-rounding | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 2.9 |
| A11-finalise-crash | ProductDefect | ProductDefect | CorrectDefect | ServerError | 0 | 0 | 2.9 |
| A12-overdue-off-by-one | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 2.9 |
| A13-negative-quantity-accepted | ProductDefect | ProductDefect | CorrectDefect | model | 1 | 5 | 5.2 |
| A14-fx-sandbox-down | Environment | EnvironmentIssue | CorrectEnvironment | EnvironmentUnavailable | 0 | 0 | 2.9 |

- **Correct:** 14 of 14
- **False fixes** (product defect hidden by a test change): 0
- **Wrongly blocked** (test issue reported as a product defect): 0
- **Decided without the model:** 13 of 14
- **Model calls:** 5
- **Total time:** 259.5 s
